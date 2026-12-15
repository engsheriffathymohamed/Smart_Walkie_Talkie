"""Page 10, Battery Charger and Protection: cell holder, reverse-polarity switch, DW01A protection, BQ24074 charger."""
S = Sheet(10, "10_charger_protection", "Battery Charger and Protection", paper="A3")
FET = dict(value="2N7002", ref_at=(6.35, -1.27), val_at=(6.35, 1.27), side="R", Manufacturer="Nexperia", MPN="2N7002,215")
DIODE = dict(Manufacturer="Diodes Incorporated", MPN="BAT54WS")

# =============================================================== charger
OX, OY = 287.02, 127.0
S.place("Battery_Management", "BQ24074RGT", "U3", (OX, OY), value="BQ24074RGTR",
        fp="Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm", ref_at=(-11.43, -13.97), val_at=(1.27, -13.97),
        side="R", Manufacturer="Texas Instruments", MPN="BQ24074RGTR")
iterm, charge_enable, timer, en1, en2, ilim, iset = (S.P("U3", number) for number in (15, 4, 14, 6, 5, 12, 16))
out, bat, ts, pgood, chg, vin = (S.P("U3", number) for number in (10, 2, 1, 7, 9, 13))

# ---- left side, upper pins fanned upward
S.wire(iterm, (269.24, iterm[1]), (269.24, 86.36), (261.62, 86.36))
S.gnd(S.wire(S.two("R", "R1003", "3.01k", (261.62, 86.36), LEFT), (248.92, 86.36)))
S.gnd(S.wire(charge_enable, (264.16, charge_enable[1]), (264.16, 93.98), (256.54, 93.98)))
S.wire(timer, (259.08, timer[1]), (259.08, 101.6), (254.0, 101.6))
S.gnd(S.wire(S.two("R", "R1004", "68.1k", (254.0, 101.6), LEFT), (241.3, 101.6)))

# EN1: pulled up to SYS_POWER (500 mA mode with the radio off); the MCU pulls it low through Q5
en1_node = (241.3, 109.22)
S.wire(en1, (254.0, en1[1]), (254.0, 109.22), en1_node, (233.68, 109.22))
S.pwr("SYS_POWER", S.wire(S.two("R", "R1005", "100k", (233.68, 109.22), LEFT), (220.98, 109.22)))
S.put("Transistor_FET", "2N7002", "Q5", 3, (241.3, 111.76), UP, also={"1": LEFT}, **FET)
S.wire(en1_node, S.P("Q5", 3))
S.junction(en1_node)
S.gnd(S.stub("Q5", 2))
gate = S.P("Q5", 1)
S.hier("CHG_EN1_LOW", S.wire(gate, (215.9, gate[1])), "L")
S.hang("R1006", "100k", 226.06, gate[1], kind="R")

# ---- left side, lower pins fanned downward
S.wire(iset, (269.24, iset[1]), (269.24, 170.18), (261.62, 170.18))
S.gnd(S.wire(S.two("R", "R1001", "1.13k", (261.62, 170.18), LEFT), (248.92, 170.18)))
S.wire(ilim, (264.16, ilim[1]), (264.16, 162.56), (254.0, 162.56))
S.gnd(S.wire(S.two("R", "R1002", "1.62k", (254.0, 162.56), LEFT), (241.3, 162.56)))
S.wire(en2, (259.08, en2[1]), (259.08, 154.94), (246.38, 154.94))
S.hier("CHG_EN2", S.wire(S.two("R", "R1007", "1k", (246.38, 154.94), LEFT), (223.52, 154.94)), "L")
S.hang("R1008", "100k", 231.14, 154.94, kind="R")

# ---- input, output and battery pins
S.wire(vin, (OX, 83.82), (OX, 78.74))
S.pwr("USB_5V", (OX, 78.74))
S.gnd(S.two("C", "C1001", "1uF", S.wire((OX, 83.82), (294.64, 83.82), (294.64, 86.36)), DOWN, fp=C0603,
            Voltage="25 V"))
S.junction((OX, 83.82))
S.wire(out, (304.8, out[1]), (304.8, 91.44), (330.2, 91.44))
S.pwr("SYS_POWER", (330.2, 91.44))
S.hang("C1002", "4.7uF", 320.04, 91.44, fp=C0603)
S.wire(bat, (309.88, bat[1]), (309.88, 111.76), (350.52, 111.76))
S.pwr("BAT_RAW", (350.52, 111.76))
S.hang("C1003", "4.7uF", 340.36, 111.76, fp=C0603)
S.gnd(S.stub("U3", 8))

# ---- battery temperature: 10 k NTC on TS, also read by the MCU
S.wire(ts, (314.96, ts[1]), (314.96, 147.32), (335.28, 147.32))
S.hang("RT1", "10k NTC", 327.66, 147.32, kind="NTC", Manufacturer="Semitec", MPN="103AT-2")
S.hier("BAT_TEMP_ADC", S.wire(S.two("R", "R1009", "10k", (335.28, 147.32), RIGHT), (360.68, 147.32)), "R")
S.hang("C1004", "100nF", 350.52, 147.32)

# ---- status outputs: raw open-drain nodes to the LEDs, diode-isolated copies to the MCU
for pin_point, lane_x, lane_y, raw_net, mcu_net, diode, pull, label_y in (
        (pgood, 309.88, 172.72, "PG_LED_K", "CHG_PGOOD_N", "D1001", "R1010", 165.1),
        (chg, 304.8, 195.58, "CHG_LED_K", "CHG_STAT_N", "D1002", "R1011", 187.96)):
    S.wire(pin_point, (lane_x, pin_point[1]), (lane_x, lane_y), (325.12, lane_y))
    S.hier(raw_net, S.wire((320.04, lane_y), (320.04, label_y)), "R")
    S.junction((320.04, lane_y))
    anode = S.two("DS", diode, "BAT54WS", (325.12, lane_y), RIGHT, **DIODE)
    S.hier(mcu_net, S.wire(anode, (350.52, lane_y)), "R")
    S.pwr("MCU_3V3", S.two("R", pull, "100k", S.wire((340.36, lane_y), (340.36, lane_y - GRID)), UP))
    S.junction((340.36, lane_y))

# =============================================================== cell, reverse-polarity switch
S.place("Device", "Battery_Cell", "BT1", (60.96, 139.7), value="18650 Li-ion",
        fp="Battery:BatteryHolder_MPD_BK-18650-PC2", ref_at=(3.81, -1.27), val_at=(3.81, 1.27), side="R",
        Manufacturer="Memory Protection Devices", MPN="BK-18650-PC2")
cell_plus, cell_minus = S.P("BT1", 1), S.P("BT1", 2)
S.put("Transistor_FET", "AO3401A", "Q2", 3, (101.6, 96.52), LEFT, also={"1": DOWN}, value="AO3401A",
      Manufacturer="Alpha & Omega", MPN="AO3401A")
drain, source, gate = S.P("Q2", 3), S.P("Q2", 2), S.P("Q2", 1)
S.text("Q2", ref_at=(gate[0], 90.17), val_at=(gate[0], 92.71), absolute=True)
S.wire(cell_plus, (60.96, 96.52), drain)
S.lbl("BAT_CELL_P", (68.58, 96.52), "R")
source_node, gate_node = (121.92, 96.52), (gate[0], 109.22)
S.wire(source, source_node, (137.16, 96.52))
S.pwr("BAT_RAW", (137.16, 96.52))
S.junction(source_node)
S.wire(S.two("R", "R1012", "1M", S.wire(source_node, (121.92, 99.06)), DOWN), (121.92, 109.22), gate_node)
S.put("Transistor_FET", "2N7002", "Q3", 3, (gate[0], 111.76), UP, also={"1": LEFT}, **FET)
S.wire(gate, gate_node, S.P("Q3", 3))
S.junction(gate_node)
S.gnd(S.stub("Q3", 2))
sense_gate = S.P("Q3", 1)
sense_end = S.two("R", "R1013", "100k", S.wire(sense_gate, (86.36, sense_gate[1])), LEFT)
S.wire(sense_end, (60.96, sense_gate[1]))
S.junction((60.96, sense_gate[1]))
S.hang("R1014", "1M", 91.44, sense_gate[1], kind="R")

# =============================================================== DW01A + FS8205A protection in the negative lead
S.place("Battery_Management", "DW01A", "U8", (116.84, 152.4), value="DW01A", ref_at=(-7.62, -7.62),
        val_at=(2.54, -7.62), side="R", Manufacturer="Fortune Semiconductor", MPN="DW01A")
S.place("project", "FS8205A", "Q1", (116.84, 185.42), value="FS8205A", fp="Package_SO:TSSOP-8_4.4x3mm_P0.65mm",
        ref_at=(5.08, -11.43), val_at=(5.08, -8.89), side="R", Manufacturer="Fortune Semiconductor", MPN="FS8205A")
supply_node = (96.52, 149.86)
S.wire(S.P("U8", 5), supply_node, (88.9, 149.86))
S.flag((88.9, 149.86))
S.pwr("BAT_RAW", S.two("R", "R1015", "330R", S.wire(supply_node, (96.52, 147.32)), UP))
S.junction(supply_node)
bypass_end = S.two("C", "C1005", "100nF", S.wire(supply_node, (96.52, 152.4)), DOWN)
S.wire(bypass_end, (96.52, 162.56))
S.wire(S.P("U8", 6), (101.6, 154.94), (101.6, 162.56), (60.96, 162.56))
S.junction((96.52, 162.56))
S.flag((78.74, 162.56))
S.wire(cell_minus, (60.96, 185.42), (104.14, 185.42), S.P("Q1", 2))
S.junction((60.96, 162.56))
S.lbl("BAT_CELL_N", (68.58, 185.42), "R")
S.wire(S.P("Q1", 3), (104.14, 187.96), (104.14, 185.42))
S.junction((104.14, 185.42))
S.wire(S.P("U8", 1), S.P("Q1", 4))
S.wire(S.P("U8", 3), S.P("Q1", 5))
S.wire(S.P("Q1", 6), (129.54, 185.42), (139.7, 185.42))
S.wire(S.P("Q1", 7), (129.54, 187.96), (129.54, 185.42))
S.junction((129.54, 185.42))
S.gnd((139.7, 185.42))
S.wire(S.stub("Q1", 1), S.stub("Q1", 8))
S.gnd(S.wire(S.two("R", "R1016", "2k", S.wire(S.P("U8", 2), (132.08, 154.94)), RIGHT), (144.78, 154.94)))
S.nc_pins("U8", 4)

# =============================================================== notes
S.note("CELL AND PROTECTION", 45.72, 40.64, size=2.032)
S.note("Reverse-polarity switch: Q2 (P-FET) is in the positive lead. Q3 turns it on only when the cell's positive\n"
       "terminal is above ground: correct cell = Q3 on, Q2 gate low, Q2 on (about 45 mohm).\n"
       "Reversed cell = Q3 off, R1012 holds Q2 off, and its body diode blocks. Q2 sees up to 8 V (rated 30 V).\n"
       "R1012, R1013, R1014 draw about 7 uA from the cell.", 45.72, 60.96)
S.note("DW01A (reported thresholds): over-charge 4.3 V, over-discharge 2.4 V, over-current 150 mV across Q1\n"
       "(about 3 A with 50 mohm), short circuit. It is supplied from BAT_RAW, after Q2, so a reversed cell\n"
       "cannot bias it backwards. OD drives the discharge FET (S1 = cell minus), OC the charge FET (S2 = ground).\n"
       "Q1 drains (pins 1 and 8) are joined to each other only.", 45.72, 228.6)
S.note("This circuit is calculated, not tested: check it first with a current-limited supply in place of the cell,\n"
       "both ways round, before a cell is ever fitted. Use a certified 18650 (IEC 62133-2), 5 A or more continuous.",
       45.72, 246.38)
S.note("CHARGER AND POWER PATH", 215.9, 40.64, size=2.032)
S.note("BQ24074: 4.2 V, SYS_POWER = 4.4 V on USB or the cell voltage on battery; the cell supplements on peaks.\n"
       "Charge current: I = 890 / R1001 = 890 / 1130 = 788 mA (0.26 C for 3000 mAh).\n"
       "Input limit in ILIM mode: 1610 / R1002 = 1610 / 1620 = 994 mA.\n"
       "Termination: 0.030 x R1003 / R1001 = 80 mA (10 %). Safety timer: 10 x 48 s/k x 68.1 k = 9.1 h.", 215.9, 60.96)
S.note("Input mode (EN2, EN1) as reported from the datasheet table, to confirm against the PDF:\n"
       "0,0 = 100 mA   0,1 = 500 mA   1,0 = ILIM resistor   1,1 = USB suspend.\n"
       "Default with the MCU off: EN2 low (R1008), EN1 high (R1005) = 500 mA, so charging works with the radio off.\n"
       "CHG_EN1_LOW high turns Q5 on and pulls EN1 low. EN1 is pulled to 4.4 V, so it is never wired to an MCU pin.",
       215.9, 218.44)
S.note("TS: 75 uA into RT1 (10 k NTC taped to the cell). Charging stops below about 1 degC (2.1 V) and above about\n"
       "51 degC (0.3 V). Without RT1 the charger sees a cold fault and does not charge.\n"
       "Loss at 788 mA with the cell at 3.0 V: 1.7 W, 76 degC rise at 44.5 degC/W; thermal regulation at 125 degC.\n"
       "D1001 and D1002 keep SYS_POWER (through the LEDs) out of the MCU pins when the 3.3 V rail is off.",
       215.9, 238.76)
result = S.finalize()
