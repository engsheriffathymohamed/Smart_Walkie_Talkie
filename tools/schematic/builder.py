"""Smart Walkie-Talkie V1.0 - schematic builder helpers (run inside Vector's kicad_script).

Each sheet script draws one child sheet with these helpers, saves it as a
draft beside the project and checks it. `kicad` and `workspace` are provided
by kicad_script. Lengths are millimetres, Y runs down the sheet.

Designer: SHERIF FATHY
"""
from pathlib import Path
from uuid import uuid4
import json
import re
import shutil
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw

PROJECT = "Smart_Walkie_Talkie"
FOLDER = Path.cwd()
SYMBOLS = Path(workspace.libraries("symbols", "Device.kicad_sym")[0]).parent
CUSTOM_LIB = FOLDER / f"{PROJECT}.kicad_sym"
ROOT_FILE = FOLDER / f"{PROJECT}.kicad_sch"
UP, DOWN, LEFT, RIGHT = (0, -1), (0, 1), (-1, 0), (1, 0)
GRID = 2.54
keyword, node = kicad.Symbol, kicad.node

# Every net that crosses a sheet boundary: sheet number -> {net: direction seen from inside the sheet}
SHEET_PINS = {
    2: {"ESP_EN": "input", "ESP_BOOT": "input", "BAT_ADC": "input", "BAT_TEMP_ADC": "input",
        "USB_CC_SENSE": "input", "CHG_STAT_N": "input", "RF_SQ": "input", "RF_PD": "output",
        "I2C_SDA": "bidirectional", "I2C_SCL": "output", "BTN_PTT_N": "input", "BTN_UP_N": "input",
        "BTN_DOWN_N": "input", "BTN_MENU_N": "input", "PWR_SW_SENSE": "input", "RF_PTT_REQ": "output",
        "RF_HL_OD": "output", "RF_UART_TX": "output", "RF_UART_RX": "input", "USB_D_N": "bidirectional",
        "USB_D_P": "bidirectional", "PWR_HOLD": "output", "AMP_EN": "output", "CHG_PGOOD_N": "input",
        "FG_ALRT_N": "input", "CHG_EN1_LOW": "output", "CHG_EN2": "output", "DBG_UART_TX": "output",
        "DBG_UART_RX": "input", "LED_TX": "output", "LED_RX": "output"},
    3: {"RF_UART_TX": "input", "RF_UART_RX": "output", "RF_PTT_REQ": "input", "BTN_PTT_N": "passive",
        "RF_PD": "input", "RF_HL_OD": "input", "RF_SQ": "output", "RF_AF_OUT": "output",
        "RF_MIC_IN": "input", "RF_ANT": "passive", "RF_PTT_N": "output"},
    4: {"RF_ANT": "passive"},
    5: {"RF_MIC_IN": "output", "MIC_PRE_OUT": "output"},
    6: {"RF_AF_OUT": "input", "AMP_EN": "input"},
    7: {"BTN_PTT_N": "output", "BTN_UP_N": "output", "BTN_DOWN_N": "output", "BTN_MENU_N": "output",
        "PWR_SW": "output", "PWR_SW_SENSE": "output"},
    8: {"I2C_SDA": "bidirectional", "I2C_SCL": "input"},
    9: {"USB_D_P": "bidirectional", "USB_D_N": "bidirectional", "USB_CC_SENSE": "output"},
    10: {"CHG_STAT_N": "output", "CHG_PGOOD_N": "output", "CHG_LED_K": "output", "PG_LED_K": "output",
         "CHG_EN1_LOW": "input", "CHG_EN2": "input", "BAT_TEMP_ADC": "output"},
    11: {"PWR_SW": "input", "PWR_HOLD": "input"},
    12: {"I2C_SDA": "bidirectional", "I2C_SCL": "input", "FG_ALRT_N": "output", "BAT_ADC": "output"},
    13: {"LED_TX": "input", "LED_RX": "input", "FG_ALRT_N": "input", "CHG_LED_K": "input", "PG_LED_K": "input"},
    14: {"ESP_EN": "output", "ESP_BOOT": "output", "DBG_UART_TX": "input", "DBG_UART_RX": "output",
         "RF_PTT_N": "input", "RF_PD": "input", "MIC_PRE_OUT": "input", "RF_AF_OUT": "input",
         "I2C_SDA": "bidirectional", "I2C_SCL": "input"},
}

# kind: (library, symbol, default footprint)
KINDS = {
    "R": ("Device", "R", "Resistor_SMD:R_0402_1005Metric"),
    "C": ("Device", "C", "Capacitor_SMD:C_0402_1005Metric"),
    "CP": ("Device", "C_Polarized", "Capacitor_Tantalum_SMD:CP_EIA-3528-21_Kemet-B"),
    "L": ("Device", "L", "Inductor_SMD:L_0603_1608Metric"),
    "FB": ("Device", "FerriteBead", "Inductor_SMD:L_0603_1608Metric"),
    "LED": ("Device", "LED", "LED_SMD:LED_0603_1608Metric"),
    "DS": ("Device", "D_Schottky", "Diode_SMD:D_SOD-323"),
    "TVS": ("Device", "D_TVS", "Diode_SMD:D_SOD-323"),
    "F": ("Device", "Polyfuse", "Fuse:Fuse_1206_3216Metric"),
    "NTC": ("Device", "Thermistor_NTC", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical"),
}
C0603 = "Capacitor_SMD:C_0603_1608Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
# The volume control is one part drawn as two units on two pages: both must carry the same fields.
RV1 = dict(value="10k log + switch", fp="Potentiometer_THT:Potentiometer_Alps_RK097_Single_Horizontal_Switch",
           Manufacturer="Alps Alpine", MPN="RK097 series, 10k audio taper, with switch (ordering code open)")


def read_root():
    root = kicad.Schematic.load(ROOT_FILE)
    sheets = {}
    for sheet in kicad.children(root.tree, "sheet"):
        fields = {prop[1]: prop[2] for prop in kicad.children(sheet, "property")}
        sheets[int(fields["Sheetfile"][:2])] = kicad.child(sheet, "uuid")[1]
    return kicad.child(root.tree, "uuid")[1], sheets


ROOT_UUID, SHEET_UUID = read_root()
_probe_cache = {}


def library_file(library):
    return str(CUSTOM_LIB if library == "project" else SYMBOLS / f"{library}.kicad_sym")


def pin_offsets(library, symbol, unit=1, rot=0, mirror=None):
    """Where each pin of a symbol lands, relative to its origin, for one orientation."""
    key = (library, symbol, unit, rot, mirror)
    if key not in _probe_cache:
        scratch = workspace.schematic()
        scratch.add_symbol(library_file(library), symbol, "X1", at=(0, 0), rotation=rot, mirror=mirror, unit=unit)
        _probe_cache[key] = {
            entry["number"]: (tuple(entry["at"]), (round(entry["out"][0]), round(entry["out"][1])))
            for entry in scratch.pins("X1", unit=unit)
        }
    return _probe_cache[key]


def font(size=1.27):
    return node("font", node("size", size, size))


def title_block(sheet_title):
    return node(
        "title_block",
        node("title", f"Smart Walkie-Talkie V1.0 - {sheet_title}"),
        node("date", "2026-12-14"),
        node("rev", "1.0"),
        node("company", "Designed by SHERIF FATHY"),
        node("comment", 1, "Portable radio communication system - Hardware V1.0"),
        node("comment", 2, "Analog FM, half-duplex PTT. Transmit only on licensed channels."),
    )


def set_field(symbol_node, name, value):
    from copy import deepcopy
    fields = {prop[1]: prop for prop in kicad.children(symbol_node, "property")}
    if name not in fields:
        fields[name] = deepcopy(fields["Footprint"])
        fields[name][1] = name
        symbol_node.insert(symbol_node.index(fields["Footprint"]) + 1, fields[name])
    fields[name][2] = value


def set_text(symbol_node, ref_at=None, val_at=None, side=None, hide_ref=False):
    """Put the reference and value texts at absolute sheet positions, drawn level.

    side "R": the text starts at the position and runs right; "L": it ends there; None: centred.
    KiCad turns and mirrors a field with its symbol, so the stored angle and justification are
    chosen here to cancel that (checked against KiCad's own plot of a trial sheet).
    """
    rotation = kicad.child(symbol_node, "at")[3]
    mirror = kicad.child(symbol_node, "mirror")
    flipped = (rotation in (90, 180)) != bool(mirror and str(mirror[1]) == "y")
    for prop in kicad.children(symbol_node, "property"):
        if prop[1] == "Reference" and hide_ref and not kicad.child(prop, "hide"):
            prop.append(node("hide", keyword("yes")))
        target = {"Reference": ref_at, "Value": val_at}.get(prop[1])
        if target is None:
            continue
        kicad.child(prop, "at")[1:4] = [round(target[0], 4), round(target[1], 4), 90 if rotation in (90, 270) else 0]
        effects = kicad.child(prop, "effects")
        for old in kicad.children(effects, "justify"):
            effects.remove(old)
        if side:
            starts_left = (side == "R") != flipped
            effects.append(node("justify", keyword("left" if starts_left else "right")))


class Sheet:
    def __init__(self, number, stem, title, paper="A4"):
        self.number, self.stem, self.title = number, stem, title
        self.sch = workspace.schematic()
        paper_node = kicad.child(self.sch.tree, "paper")
        paper_node[1] = paper
        self.sch.tree.insert(self.sch.tree.index(paper_node) + 1, title_block(title))
        self.power_count = 0
        self.flag_count = 0
        self.symbols = {}
        self.hier_used = set()
        self.taps = []
        self.note(f"{number}. {title}", 15.24, 17.78, size=2.54)

    # ---------------------------------------------------------------- symbols
    def place(self, library, symbol, ref, at, value=None, fp=None, rot=0, mirror=None, unit=1, dnp=False,
              ref_at=None, val_at=None, side=None, **fields):
        """Add a symbol. ref_at and val_at are offsets of the two texts from the symbol's origin."""
        at = (round(at[0], 4), round(at[1], 4))
        added = self.sch.add_symbol(
            library_file(library), symbol, ref, at=at, rotation=rot,
            mirror=mirror, value=value, footprint=fp, unit=unit,
            library_nickname=PROJECT if library == "project" else None,
        )
        if dnp:
            kicad.child(added, "dnp")[1] = keyword("yes")
        for name, value_text in fields.items():
            set_field(added, name, value_text)
        if ref_at or val_at:
            set_text(added, ref_at and (at[0] + ref_at[0], at[1] + ref_at[1]),
                     val_at and (at[0] + val_at[0], at[1] + val_at[1]), side)
        self.symbols.setdefault(ref, []).append(added)
        return added

    def put(self, library, symbol, ref, pin, point, facing, also=None, unit=1, **options):
        """Place a symbol so that `pin` sits exactly on `point` with its free end pointing along `facing`.

        `also` names other pins and the way each must point, e.g. {"1": DOWN}; mirroring is tried when needed.
        """
        for mirror in (None, "x", "y"):
            for rot in (0, 90, 180, 270):
                offsets = pin_offsets(library, symbol, unit, rot, mirror)
                at, out = offsets[str(pin)]
                if out == tuple(facing) and all(offsets[str(other)][1] == tuple(way) for other, way in (also or {}).items()):
                    origin = (point[0] - at[0], point[1] - at[1])
                    return self.place(library, symbol, ref, origin, rot=rot, mirror=mirror, unit=unit, **options)
        raise ValueError(f"{symbol} pin {pin} cannot face {facing} with {also}")

    def text(self, ref, ref_at=None, val_at=None, side=None, unit_index=-1, absolute=False):
        """Move a placed symbol's reference and value texts: offsets from its origin, or sheet positions."""
        placed = self.symbols[ref][unit_index]
        x, y = (0, 0) if absolute else kicad.child(placed, "at")[1:3]
        set_text(placed, ref_at and (x + ref_at[0], y + ref_at[1]), val_at and (x + val_at[0], y + val_at[1]), side)

    def two(self, kind, ref, value, start, direction, first="1", fp=None, dnp=False, **fields):
        """A two-pin part with pin `first` on `start`, its body extending along `direction`. Returns the other end."""
        library, symbol, default_fp = KINDS[kind]
        added = self.put(library, symbol, ref, first, start, (-direction[0], -direction[1]),
                         value=value, fp=fp or default_fp, dnp=dnp, **fields)
        x, y = kicad.child(added, "at")[1:3]
        if direction[0] == 0:
            set_text(added, (x + 2.032, y - 1.27), (x + 2.032, y + 1.27), "R")
        else:
            set_text(added, (x, y - 3.302), (x, y + 3.302))
        return self.P(ref, "2" if str(first) == "1" else "1")

    def pin(self, ref, number, unit=1):
        return next(entry for entry in self.sch.pins(ref, unit=unit) if entry["number"] == str(number))

    def P(self, ref, number, unit=1):
        return tuple(self.pin(ref, number, unit)["at"])

    def stub(self, ref, number, steps=1, unit=1):
        entry = self.pin(ref, number, unit)
        end = (round(entry["at"][0] + entry["out"][0] * GRID * steps, 4),
               round(entry["at"][1] + entry["out"][1] * GRID * steps, 4))
        self.sch.wire(tuple(entry["at"]), end)
        return end

    # ---------------------------------------------------------------- wiring
    def wire(self, *points):
        for start, end in zip(points, points[1:]):
            if abs(start[0] - end[0]) > 1e-6 and abs(start[1] - end[1]) > 1e-6:
                raise ValueError(f"wire {start} to {end} is not horizontal or vertical")
            if start != end:
                self.sch.wire((round(start[0], 4), round(start[1], 4)), (round(end[0], 4), round(end[1], 4)))
        return points[-1]

    def hang(self, ref, value, x, y, kind="C", fp=None, dnp=False, **fields):
        """A two-pin part from the wire at (x, y) down to ground, with the junction on the wire."""
        top = self.wire((x, y), (x, y + GRID))
        self.gnd(self.two(kind, ref, value, top, DOWN, fp=fp, dnp=dnp, **fields))
        self.junction((x, y))

    def junction(self, point):
        self.taps.append(tuple(point))
        self.sch.junction(point)
        return point

    def pwr(self, net, point, flip=False):
        """A supply symbol with its pin on `point`: rails draw upward and GND downward unless flipped."""
        self.power_count += 1
        ref = f"#PWR{self.number:02d}{self.power_count:03d}"
        library, symbol = ("power", "GND") if net == "GND" else ("project", net)
        added = self.sch.add_symbol(library_file(library), symbol, ref, at=point, rotation=180 if flip else 0,
                                    value=net, library_nickname=PROJECT if library == "project" else None)
        self.taps.append(tuple(point))
        below = (net == "GND") != flip
        set_text(added, val_at=(point[0], point[1] + (3.81 if below else -3.81)), hide_ref=True)
        return point

    def gnd(self, point, flip=False):
        return self.pwr("GND", point, flip)

    def flag(self, point, flip=False):
        self.flag_count += 1
        added = self.sch.add_symbol(library_file("power"), "PWR_FLAG", f"#FLG{self.number:02d}{self.flag_count:02d}",
                                    at=point, rotation=180 if flip else 0, value="PWR_FLAG")
        self.taps.append(tuple(point))
        set_text(added, val_at=(point[0], point[1] + (5.08 if flip else -5.08)), hide_ref=True)
        return point

    def _label(self, kind, net, point, side, extra=()):
        rotation = {"R": 0, "U": 90, "L": 180, "D": 270}[side]
        justify = [keyword("left" if side in "RU" else "right")]
        if kind == "label":
            justify.append(keyword("bottom"))
        self.sch.tree.append(node(kind, net, *extra, node("at", round(point[0], 4), round(point[1], 4), rotation),
                                  node("effects", font(), node("justify", *justify)), node("uuid", str(uuid4()))))
        return point

    def lbl(self, net, point, side="R"):
        return self._label("label", net, point, side)

    def hier(self, net, point, side="R"):
        shape = SHEET_PINS[self.number][net]
        self.hier_used.add(net)
        return self._label("hierarchical_label", net, point, side, extra=(node("shape", keyword(shape)),))

    def nc(self, point):
        self.sch.tree.append(node("no_connect", node("at", point[0], point[1]), node("uuid", str(uuid4()))))

    def nc_pins(self, ref, *numbers):
        for number in numbers:
            self.nc(self.P(ref, number))

    def note(self, content, x, y, size=1.27):
        self.sch.tree.append(node(
            "text", content, node("exclude_from_sim", keyword("no")), node("at", x, y, 0),
            node("effects", font(size), node("justify", keyword("left"), keyword("bottom"))),
            node("uuid", str(uuid4()))))

    # ---------------------------------------------------------------- output
    def split_wires_at_taps(self):
        """End every wire on each supply symbol, flag and junction that sits along it."""
        for tap in self.taps:
            for wire in list(kicad.children(self.sch.tree, "wire")):
                start, end = [tuple(xy[1:3]) for xy in kicad.children(kicad.child(wire, "pts"), "xy")]
                along_x = start[1] == end[1] == tap[1] and min(start[0], end[0]) < tap[0] < max(start[0], end[0])
                along_y = start[0] == end[0] == tap[0] and min(start[1], end[1]) < tap[1] < max(start[1], end[1])
                if along_x or along_y:
                    kicad.children(kicad.child(wire, "pts"), "xy")[1][1:3] = list(tap)
                    self.sch.wire(tap, end)

    def finalize(self):
        self.split_wires_at_taps()
        missing = set(SHEET_PINS[self.number]) - self.hier_used
        if missing:
            raise ValueError(f"sheet {self.number} lacks hierarchical labels: {sorted(missing)}")
        path = f"/{ROOT_UUID}/{SHEET_UUID[self.number]}"
        for placed in kicad.children(self.sch.tree, "symbol"):
            project = kicad.child(kicad.child(placed, "instances"), "project")
            project[1] = PROJECT
            kicad.child(project, "path")[1] = path
        draft = FOLDER / f"draft_{self.stem}.kicad_sch"
        if draft.exists():
            draft.unlink()
        self.sch.save(draft)
        drawn = self.sch.connectivity()
        return {"draft": str(draft), "loose": drawn["loose"], "labelOnly": drawn["labelOnly"],
                "parts": len([ref for ref in self.symbols if not ref.startswith("#")])}


def check_hierarchy(replacements=None):
    """Copy the saved project into a scratch folder, swap in drafts, and run KiCad's rules check on all of it."""
    scratch = FOLDER / "vector-drafts" / "check"
    if scratch.exists():
        shutil.rmtree(scratch)
    scratch.mkdir(parents=True)
    for source in list(FOLDER.glob("*.kicad_sch")) + list(FOLDER.glob("*.kicad_sym")) + [
            FOLDER / f"{PROJECT}.kicad_pro", FOLDER / "sym-lib-table"]:
        if source.exists() and not source.name.startswith("draft_"):
            shutil.copy2(source, scratch / source.name)
    for stem, draft in (replacements or {}).items():
        shutil.copy2(draft, scratch / f"{stem}.kicad_sch")
    report = scratch / "erc.json"
    workspace.cli("sch", "erc", "--format", "json", "--severity-all", "--output", str(report),
                  str(scratch / f"{PROJECT}.kicad_sch"), check=False, timeout=540)
    found = []
    for sheet in json.loads(report.read_text(encoding="utf-8")).get("sheets", []):
        for violation in sheet.get("violations", []):
            found.append({"sheet": sheet.get("path"), "severity": violation["severity"], "type": violation["type"],
                          "what": violation["description"],
                          "items": [item["description"] for item in violation.get("items", [])]})
    return found


def source_sha(stem):
    return kicad.Schematic.load(FOLDER / f"{stem}.kicad_sch").source_sha256


def render_svg(svg_file, scale=8, crop=None):
    """Draw a KiCad SVG plot with Pillow (path segments, circles, rectangles) to look at a sheet."""
    root = ET.parse(svg_file).getroot()
    _, _, width, height = [float(value) for value in root.get("viewBox").split()]
    picture = Image.new("RGB", (int(width * scale), int(height * scale)), "white")
    draw = ImageDraw.Draw(picture)

    def walk(element, colour):
        match = re.search(r"stroke:\s*(#[0-9A-Fa-f]{6})", element.get("style") or "")
        colour = match.group(1) if match else colour
        tag = element.tag.split("}")[-1]
        if tag == "path":
            points = []
            for command, arguments in re.findall(r"([A-Za-z])([^A-Za-z]*)", element.get("d", "")):
                values = [float(value) for value in re.findall(r"-?\d+\.?\d*(?:e-?\d+)?", arguments)]
                if command == "M":
                    if len(points) > 1:
                        draw.line(points, fill=colour, width=1)
                    points = []
                if command in "Zz" and points:
                    points.append(points[0])
                elif command in "ML":
                    points += [(values[i] * scale, values[i + 1] * scale) for i in range(0, len(values) - 1, 2)]
                elif len(values) >= 2:
                    points.append((values[-2] * scale, values[-1] * scale))  # arcs and curves: straight to their end
            if len(points) > 1:
                draw.line(points, fill=colour, width=1)
        elif tag == "circle":
            cx, cy, radius = (float(element.get(key)) * scale for key in ("cx", "cy", "r"))
            draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), outline=colour)
        elif tag == "rect":
            x, y, w, h = (float(element.get(key, 0)) * scale for key in ("x", "y", "width", "height"))
            draw.rectangle((x, y, x + w, y + h), outline=colour)
        for child in element:
            walk(child, colour)

    walk(root, "#000000")
    return picture.crop(tuple(int(value * scale) for value in crop)) if crop else picture


def picture_of(draft, scale=8, crop=None):
    """KiCad's own plot of one sheet file, as a picture."""
    scratch = FOLDER / "vector-drafts" / "plot"
    if scratch.exists():
        shutil.rmtree(scratch)
    scratch.mkdir(parents=True)
    copy = scratch / "sheet.kicad_sch"
    shutil.copy2(draft, copy)
    workspace.cli("sch", "export", "svg", "--output", str(scratch), str(copy), check=False)
    return render_svg(scratch / "sheet.svg", scale=scale, crop=crop)
