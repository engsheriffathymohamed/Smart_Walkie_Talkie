"""Page 11, Voltage Regulators: TPS63001 3.3 V buck-boost from SYS_POWER, with the power-enable logic."""
S = Sheet(11, "11_voltage_regulators", "Voltage Regulators")
RAIL = 71.12
DIODE = dict(Manufacturer="Diodes Incorporated", MPN="BAT54WS")
INDUCTOR_FP = "Inductor_SMD:L_Coilcraft_XAL4020-XXX"      # KiCad has this land pattern; the part is chosen to match it
if not (SYMBOLS.parent / "footprints" / "Inductor_SMD.pretty" / "L_Coilcraft_XAL4020-XXX.kicad_mod").exists():
    raise FileNotFoundError(INDUCTOR_FP)

S.place("Regulator_Switching", "TPS63001", "U4", (149.86, 99.06), value="TPS63001DRCR",
        fp="Package_SON:Texas_DRC0010J_ThermalVias", ref_at=(-10.16, -13.97), val_at=(0, -13.97), side="R",
        Manufacturer="Texas Instruments", MPN="TPS63001DRCR")
vin, vina, enable, power_save = (S.P("U4", number) for number in (5, 8, 6, 7))
coil_a, coil_b, vout, feedback = (S.P("U4", number) for number in (4, 2, 1, 10))

# ---- input: SYS_POWER with bulk and ceramic capacitors; VINA joins VIN at the pins
S.pwr("SYS_POWER", (88.9, RAIL))
S.wire(vin, (134.62, vin[1]), (134.62, RAIL), (88.9, RAIL))
S.hang("C1104", "22uF", 99.06, RAIL, fp=C0805)
S.hang("C1101", "10uF", 111.76, RAIL, fp=C0805)
S.hang("C1105", "100nF", 124.46, RAIL)
S.wire(vina, (137.16, vina[1]), (137.16, vin[1]))
S.junction((137.16, vin[1]))

# ---- enable: power switch OR the MCU's hold line, 1 M to ground
enable_node = (88.9, enable[1])
S.wire(enable, enable_node)
S.hang("R1102", "1M", 101.6, enable[1], kind="R")
S.hier("PWR_SW", S.wire(S.two("DS", "D1101", "BAT54WS", S.wire(enable_node, (83.82, enable[1])), LEFT, **DIODE),
                        (68.58, enable[1])), "L")
hold_start = S.wire(enable_node, (88.9, 106.68), (83.82, 106.68))
S.hier("PWR_HOLD", S.wire(S.two("DS", "D1102", "BAT54WS", hold_start, LEFT, **DIODE), (68.58, 106.68)), "L")
S.junction(enable_node)
S.lbl("REG_EN", (106.68, enable[1]), "R")

# ---- PS/SYNC low = power-save mode on (best light-load efficiency)
S.gnd(S.wire(power_save, (114.3, power_save[1])))

# ---- inductor between L1 and L2
coil_end = S.two("L", "L1", "2.2uH", S.wire(coil_a, (121.92, coil_a[1]), (121.92, coil_a[1] + 1.27)), DOWN,
                 fp=INDUCTOR_FP, Manufacturer="Coilcraft", MPN="XAL4020-222ME")
S.wire(coil_end, (121.92, coil_b[1]), coil_b)

# ---- output: fixed 3.3 V, FB to VOUT, 2 x 10 uF
out_node = (167.64, vout[1])
S.wire(vout, out_node, (198.12, vout[1]))
S.wire(feedback, (167.64, feedback[1]), out_node)
S.junction(out_node)
S.hang("C1102", "10uF", 177.8, vout[1], fp=C0805)
S.hang("C1103", "10uF", 187.96, vout[1], fp=C0805)
S.pwr("MCU_3V3", (198.12, vout[1]))
signal_ground, power_ground = S.stub("U4", 9), S.stub("U4", 3)
S.wire(signal_ground, power_ground)
S.gnd(power_ground)

# ---- the one PWR_FLAG for the ground net (ground enters through the battery and USB connectors)
S.flag((220.98, 119.38))
S.gnd(S.wire((220.98, 119.38), (220.98, 121.92)))

S.note("TPS63001: fixed 3.3 V buck-boost, input 1.8-5.5 V. Output 800 mA in boost (SYS below 3.3 V), 1.2 A in buck.\n"
       "Load: 58 mA in normal use, 382 mA peak with Wi-Fi on (configuration mode only).\n"
       "L1 2.2 uH: peak 0.53 A at full load; saturation current 1.8 A or more, the converter's switch limit.", 15.24, 30.48)
S.note("Ripple (calculated, 12 uF effective): 4 mV in buck at 4.4 V in, 2.3 mV in boost at 3.0 V in.\n"
       "PS/SYNC low: power-save mode enabled. If its burst ripple is heard in the microphone path,\n"
       "tie PS/SYNC to VIN instead (forced PWM) by cutting the track to ground.", 15.24, 45.72)
S.note("Power on: the switch on the volume control raises PWR_SW to SYS_POWER, D1101 enables the regulator.\n"
       "Firmware then raises PWR_HOLD (D1102). Switch off: firmware sees PWR_SW_SENSE fall, saves, mutes,\n"
       "and releases PWR_HOLD; R1102 pulls EN low. Charging does not need this rail.\n"
       "Low battery with the switch still on: firmware goes to deep sleep; the DW01A is the last line at 2.4 V.",
       15.24, 142.24)
S.note("Layout: L1, C1101 and C1102 tight against U4; PGND, GND and the thermal pad to the ground plane with vias;\n"
       "keep this block at the bottom of the board, away from the microphone preamp and the RF module.", 15.24, 165.1)
result = S.finalize()
