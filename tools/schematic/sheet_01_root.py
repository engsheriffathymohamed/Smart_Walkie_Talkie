"""Page 1, System Overview: one box per child sheet, its pins, and a net label on every pin.

Sheets are joined on this page by net name: two sheet pins with the same label are one net.
Supplies (GND, USB_5V, BAT_RAW, SYS_POWER, MCU_3V3, RF_POWER, AUDIO_POWER) are global power symbols.
Run after builder.py.
"""
root = kicad.Schematic.load(ROOT_FILE)
root_sha = root.source_sha256
tree = root.tree
kicad.child(tree, "paper")[1] = "A3"
for old in kicad.children(tree, "text") + kicad.children(tree, "wire") + kicad.children(tree, "label"):
    tree.remove(old)

BOX_WIDTH = 45.72
COLUMNS = {45.72: [2, 13, 14], 147.32: [3, 4, 5, 6], 248.92: [7, 8, 9, 10], 340.36: [11, 12]}
FIRST_Y, GAP = 50.8, 15.24
sheet_nodes = {}
for sheet in kicad.children(tree, "sheet"):
    names = {prop[1]: prop for prop in kicad.children(sheet, "property")}
    sheet_nodes[int(names["Sheetfile"][2][:2])] = (sheet, names)


def text_note(content, x, y, size=1.27):
    tree.append(node("text", content, node("exclude_from_sim", keyword("no")), node("at", x, y, 0),
                     node("effects", font(size), node("justify", keyword("left"), keyword("bottom"))),
                     node("uuid", str(uuid4()))))


def net_label(net, x, y, side):
    tree.append(node("label", net, node("at", x, y, 0 if side == "R" else 180),
                     node("effects", font(), node("justify", keyword("left" if side == "R" else "right"), keyword("bottom"))),
                     node("uuid", str(uuid4()))))


pin_count = 0
for x, numbers in COLUMNS.items():
    y = FIRST_Y
    for number in numbers:
        sheet, names = sheet_nodes[number]
        for old_pin in kicad.children(sheet, "pin"):
            sheet.remove(old_pin)
        left = [net for net, shape in SHEET_PINS[number].items() if shape in ("input", "passive")]
        right = [net for net, shape in SHEET_PINS[number].items() if shape not in ("input", "passive")]
        height = max(10.16, GRID * (max(len(left), len(right)) + 1))
        kicad.child(sheet, "at")[1:3] = [x, y]
        kicad.child(sheet, "size")[1:3] = [BOX_WIDTH, height]
        kicad.child(names["Sheetname"], "at")[1:3] = [x, round(y - 0.7116, 4)]
        kicad.child(names["Sheetfile"], "at")[1:3] = [x, round(y + height + 0.5846, 4)]
        instances = kicad.child(sheet, "instances")
        for side, nets in (("L", left), ("R", right)):
            for index, net in enumerate(nets):
                pin_y = round(y + GRID * (index + 1), 4)
                edge_x = x if side == "L" else round(x + BOX_WIDTH, 4)
                outer_x = round(edge_x + (-GRID if side == "L" else GRID), 4)
                sheet.insert(sheet.index(instances), node(
                    "pin", net, keyword(SHEET_PINS[number][net]),
                    node("at", edge_x, pin_y, 180 if side == "L" else 0),
                    node("uuid", str(uuid4())),
                    node("effects", font(), node("justify", keyword("left" if side == "L" else "right")))))
                root.wire((edge_x, pin_y), (outer_x, pin_y))
                net_label(net, outer_x, pin_y, side)
                pin_count += 1
        y = round(y + height + GAP, 4)

text_note("SMART WALKIE-TALKIE V1.0", 25.4, 25.4, size=3.81)
text_note("Designed by SHERIF FATHY   -   1. System Overview", 25.4, 31.75, size=1.905)
text_note("Sheets are joined by net name on this page: sheet pins that carry the same label are one net.\n"
          "Supplies are global power symbols: GND, USB_5V, BAT_RAW, SYS_POWER, MCU_3V3, RF_POWER, AUDIO_POWER.",
          25.4, 190.5)
text_note("Rails: USB_5V > BQ24074 > SYS_POWER (3.3-4.4 V) > MCU_3V3 (TPS63001).\n"
          "RF_POWER and AUDIO_POWER are SYS_POWER through ferrite filters.", 25.4, 203.2)
text_note("Fail-safe: SA818S asleep, PTT released and amplifier muted by pull resistors until firmware acts.\n"
          "Transmit also needs the PTT button physically pressed (the button is in series with the transmit FET).",
          25.4, 215.9)
text_note("Transmission needs an NTRA licence. Firmware default is receive-only; bench tests use a 50 ohm dummy load.\n"
          "RF module variant (SA818S-U or SA818S-V), antenna and low-pass filter values are left open until the band is authorised.",
          25.4, 228.6)

root_draft = FOLDER / "draft_root.kicad_sch"
if root_draft.exists():
    root_draft.unlink()
root.save(root_draft)
root_result = {"draft": str(root_draft), "expectedSha256": root_sha, "sheetPins": pin_count,
               "loose": root.connectivity()["loose"]}
