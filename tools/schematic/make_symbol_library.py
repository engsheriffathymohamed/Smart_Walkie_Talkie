"""Smart Walkie-Talkie V1.0 - writes the project symbol library and its table.

Symbols drawn here because KiCad's libraries have none for them:
  SA818S          NiceRF FM transceiver module (pin table as reported from the maker's datasheet)
  MAX17048        fuel gauge, TDFN-8
  MAX4466         microphone preamp, SC70-5 (KiCad's LMV321 symbol, which has the same pin numbers)
  FS8205A         dual N-MOSFET, TSSOP-8, common drain
  RK097_Pot_Switch volume potentiometer with switch, two units
  USB_5V, BAT_RAW, SYS_POWER, MCU_3V3, RF_POWER, AUDIO_POWER   supply symbols named as the rails

Every pin number here must be compared with the datasheet PDF before the board is made.
Run inside Vector's kicad_script after builder.py.

Designer: SHERIF FATHY
"""
import re

SIZE = "(effects (font (size 1.27 1.27)))"


def prop(name, value, x=0, y=0, hide=False):
    hidden = "(hide yes) " if hide else ""
    return f'(property "{name}" "{value}" (at {x} {y} 0) (show_name no) (do_not_autoplace no) {hidden}{SIZE})'


def pin(kind, x, y, angle, name, number, length=2.54):
    return (f'(pin {kind} line (at {x} {y} {angle}) (length {length}) '
            f'(name "{name}" {SIZE}) (number "{number}" {SIZE}))')


def rectangle(x1, y1, x2, y2):
    return (f'(rectangle (start {x1} {y1}) (end {x2} {y2}) '
            '(stroke (width 0.254) (type default)) (fill (type background)))')


def polyline(*points):
    path = " ".join(f"(xy {x} {y})" for x, y in points)
    return f'(polyline (pts {path}) (stroke (width 0.254) (type default)) (fill (type none)))'


def circle(x, y, radius):
    return f'(circle (center {x} {y}) (radius {radius}) (stroke (width 0.254) (type default)) (fill (type none)))'


def symbol(name, reference, footprint, datasheet, description, units, ref_at, value_at):
    parts = [
        f'(symbol "{name}" (exclude_from_sim no) (in_bom yes) (on_board yes) (in_pos_files yes) '
        '(duplicate_pin_numbers_are_jumpers no)',
        prop("Reference", reference, *ref_at), prop("Value", name, *value_at),
        prop("Footprint", footprint, hide=True), prop("Datasheet", datasheet, hide=True),
        prop("Description", description, hide=True),
    ]
    for suffix, items in units:
        parts.append(f'(symbol "{name}_{suffix}" ' + " ".join(items) + ")")
    parts.append("(embedded_fonts no))")
    return "\n".join(parts)


def installed_block(library, symbol_name):
    source = (SYMBOLS / f"{library}.kicad_sym").read_text(encoding="utf-8")
    start = source.index(f'\n\t(symbol "{symbol_name}"\n') + 1
    end = source.find('\n\t(symbol "', start + 5)
    return source[start:end if end > 0 else source.rindex(")")]


sa818s = symbol(
    "SA818S", "U", "", "https://www.nicerf.com/pdf/sa818s-1w-embedded-walkie-talkie-module-v1.8.pdf",
    "NiceRF SA818S 1 W FM voice transceiver module, VHF or UHF variant, UART configured",
    [("0_1", [rectangle(-12.7, 17.78, 12.7, -17.78)]),
     ("1_1", [
         pin("input", -15.24, 10.16, 0, "~{PTT}", "5"),
         pin("input", -15.24, 5.08, 0, "RXD", "16"),
         pin("output", -15.24, 0, 0, "TXD", "17"),
         pin("output", -15.24, -5.08, 0, "~{SQ}", "1"),
         pin("input", -15.24, -10.16, 0, "PD", "6"),
         pin("input", -7.62, -20.32, 90, "H/L", "7"),
         pin("passive", 15.24, 15.24, 180, "ANT", "12"),
         pin("output", 15.24, 10.16, 180, "AF_OUT", "3"),
         pin("input", 15.24, 5.08, 180, "MIC_IN", "18"),
         pin("no_connect", 15.24, 0, 180, "NC", "2"),
         pin("no_connect", 15.24, -2.54, 180, "NC", "4"),
         pin("no_connect", 15.24, -5.08, 180, "NC", "11"),
         pin("no_connect", 15.24, -7.62, 180, "NC", "13"),
         pin("no_connect", 15.24, -10.16, 180, "NC", "14"),
         pin("no_connect", 15.24, -12.7, 180, "NC", "15"),
         pin("power_in", 0, 20.32, 270, "VBAT", "8"),
         pin("power_in", 2.54, -20.32, 90, "GND", "9"),
         pin("power_in", 5.08, -20.32, 90, "GND", "10"),
     ])],
    ref_at=(-12.7, 19.05), value_at=(7.62, 19.05))

max17048 = symbol(
    "MAX17048", "U", "Package_DFN_QFN:TDFN-8-1EP_2x2mm_P0.5mm_EP0.8x1.2mm",
    "https://www.analog.com/media/en/technical-documentation/data-sheets/MAX17048-MAX17049.pdf",
    "1-cell Li+ ModelGauge fuel gauge, I2C address 0x36, TDFN-8",
    [("0_1", [rectangle(-10.16, 7.62, 10.16, -7.62)]),
     ("1_1", [
         pin("power_in", 0, 10.16, 270, "VDD", "3"),
         pin("input", -12.7, 2.54, 0, "CELL", "2"),
         pin("input", -12.7, -2.54, 0, "CTG", "1"),
         pin("input", -12.7, -5.08, 0, "QSTRT", "6"),
         pin("bidirectional", 12.7, 5.08, 180, "SDA", "8"),
         pin("input", 12.7, 2.54, 180, "SCL", "7"),
         pin("open_collector", 12.7, -2.54, 180, "~{ALRT}", "5"),
         pin("power_in", -2.54, -10.16, 90, "GND", "4"),
         pin("passive", 2.54, -10.16, 90, "EP", "9"),
     ])],
    ref_at=(-10.16, 8.89), value_at=(6.35, 8.89))

fs8205a = symbol(
    "FS8205A", "Q", "Package_SO:TSSOP-8_4.4x3mm_P0.65mm",
    "http://www.ic-fortune.com/upload/Download/FS8205A-DS-12_EN.pdf",
    "Dual N-channel MOSFET, common drain, 20 V, for Li-ion protection, TSSOP-8",
    [("0_1", [rectangle(-7.62, 7.62, 7.62, -7.62)]),
     ("1_1", [
         pin("input", -2.54, 10.16, 270, "G1", "4"),
         pin("input", 2.54, 10.16, 270, "G2", "5"),
         pin("passive", -10.16, 0, 0, "S1", "2"),
         pin("passive", -10.16, -2.54, 0, "S1", "3"),
         pin("passive", 10.16, 0, 180, "S2", "6"),
         pin("passive", 10.16, -2.54, 180, "S2", "7"),
         pin("passive", -2.54, -10.16, 90, "D12", "1"),
         pin("passive", 2.54, -10.16, 90, "D12", "8"),
     ])],
    ref_at=(-7.62, 8.89), value_at=(8.89, 8.89))

pot_switch = symbol(
    "RK097_Pot_Switch", "RV", "Potentiometer_THT:Potentiometer_Alps_RK097_Single_Horizontal_Switch",
    "https://tech.alpsalpine.com/e/products/category/potentiometer/sub/01/series/rk097/",
    "Alps RK097 9 mm potentiometer with rotary switch: unit 1 the track, unit 2 the switch",
    [("1_1", [
        rectangle(-1.016, 2.54, 1.016, -2.54),
        polyline((2.54, 0), (1.27, 0)), polyline((1.27, 0), (1.905, 0.508)), polyline((1.27, 0), (1.905, -0.508)),
        pin("passive", 0, 5.08, 270, "CW", "3"),
        pin("passive", 5.08, 0, 180, "W", "2"),
        pin("passive", 0, -5.08, 90, "CCW", "1"),
     ]),
     ("2_1", [
        circle(-2.032, 0, 0.508), circle(2.032, 0, 0.508), polyline((-1.524, 0.254), (1.524, 1.778)),
        pin("passive", -5.08, 0, 0, "A", "4"),
        pin("passive", 5.08, 0, 180, "B", "5"),
     ])],
    ref_at=(-3.81, 0), value_at=(-6.35, -3.81))

max4466 = installed_block("Amplifier_Operational", "LMV321").replace('"LMV321', '"MAX4466')
max4466 = re.sub(r'\(property "Footprint" "[^"]*"', '(property "Footprint" "Package_TO_SOT_SMD:SOT-353_SC-70-5"', max4466)
max4466 = re.sub(r'\(property "Datasheet" "[^"]*"',
                 '(property "Datasheet" "https://www.analog.com/media/en/technical-documentation/data-sheets/max4465-max4469.pdf"',
                 max4466)
max4466 = re.sub(r'\(property "Description" "[^"]*"',
                 '(property "Description" "Micropower rail-to-rail microphone preamplifier, GBW 600 kHz, minimum gain 5, SC70-5"',
                 max4466)

rail_template = installed_block("power", "VCC")
rails = [rail_template.replace("VCC", rail)
         for rail in ("USB_5V", "BAT_RAW", "SYS_POWER", "MCU_3V3", "RF_POWER", "AUDIO_POWER")]

header = '(kicad_symbol_lib\n\t(version 20251024)\n\t(generator "kicad_symbol_editor")\n\t(generator_version "10.0")\n'
CUSTOM_LIB.write_text(
    header + "\n".join([sa818s, max17048, fs8205a, pot_switch, max4466] + rails) + "\n)\n", encoding="utf-8")
(FOLDER / "sym-lib-table").write_text(
    '(sym_lib_table\n  (version 7)\n'
    f'  (lib (name "{PROJECT}")(type "KiCad")(uri "${{KIPRJMOD}}/{PROJECT}.kicad_sym")(options "")'
    '(descr "Symbols drawn for the Smart Walkie-Talkie"))\n)\n', encoding="utf-8")

library_check = kicad.SymbolLibrary.load(str(CUSTOM_LIB)).symbols(limit=30)
