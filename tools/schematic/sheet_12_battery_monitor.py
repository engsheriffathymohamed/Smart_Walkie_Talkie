"""Page 12, Battery Monitoring: MAX17048 fuel gauge on the cell, and a divider into the ADC as a cross-check."""
S = Sheet(12, "12_battery_monitoring", "Battery Monitoring")
S.place("project", "MAX17048", "U5", (139.7, 99.06), value="MAX17048G+T10",
        fp="Package_DFN_QFN:TDFN-8-1EP_2x2mm_P0.5mm_EP0.8x1.2mm", ref_at=(1.27, -11.43), val_at=(1.27, -8.89),
        side="R", Manufacturer="Analog Devices", MPN="MAX17048G+T10")

# ---- supply and cell sense, both on BAT_RAW
supply = (139.7, 78.74)
S.wire(S.P("U5", 3), supply, (119.38, 78.74), (119.38, 96.52), S.P("U5", 2))
S.pwr("BAT_RAW", supply)
S.hang("C1201", "100nF", 127.0, 78.74)

# ---- unused inputs to ground, I2C, alert
S.wire(S.P("U5", 1), (121.92, 101.6), (121.92, 104.14))
S.wire(S.P("U5", 6), (121.92, 104.14))
S.gnd((121.92, 104.14))
S.hier("I2C_SDA", S.stub("U5", 8, 3), "R")
S.hier("I2C_SCL", S.stub("U5", 7, 3), "R")
S.hier("FG_ALRT_N", S.wire(S.P("U5", 5), (180.34, 101.6), (187.96, 101.6)), "R")
S.pwr("MCU_3V3", S.two("R", "R1203", "100k", S.wire((180.34, 101.6), (180.34, 99.06)), UP))
S.junction((180.34, 101.6))
pad, ground = S.stub("U5", 9), S.stub("U5", 4)
S.wire(ground, pad)
S.gnd(ground)

# ---- ADC cross-check: 1 M / 470 k divider
divider = (66.04, 129.54)
S.pwr("BAT_RAW", (66.04, 116.84))
S.wire(S.two("R", "R1201", "1M", S.wire((66.04, 116.84), (66.04, 119.38)), DOWN), divider, (66.04, 132.08))
S.gnd(S.two("R", "R1202", "470k", (66.04, 132.08), DOWN))
S.hier("BAT_ADC", S.wire(divider, (91.44, 129.54)), "R")
S.junction(divider)
S.hang("C1202", "100nF", 78.74, 129.54)

S.note("Fuel gauge: MAX17048, I2C address 0x36, on BAT_RAW at all times (23 uA active, 3 uA hibernating).\n"
       "Voltage accuracy +/-7.5 mV. State of charge comes from a voltage model, not from counted charge:\n"
       "expect a few percent of error, more with a cell that differs from the model, in the cold,\n"
       "and during transmit, when the cell voltage sags.", 15.24, 35.56)
S.note("ALRT is open drain: low when the charge falls below the threshold firmware sets (default 10 %).\n"
       "It also lights the low-battery LED on page 13 directly.", 15.24, 55.88)
S.note("Divider: V_ADC = V_BAT x 470k / 1.47M = 1.343 V at 4.2 V, 0.959 V at 3.0 V. Current 2.9 uA.\n"
       "C1202 with 320 k source: 5 Hz low-pass, and it holds the ADC sample. 1 % resistors: +/-1.4 % ratio.\n"
       "One calibration point against the fuel gauge is stored at production test.\n"
       "A percentage worked out from this voltage alone is only an estimate.", 15.24, 160.02)
S.note("BAT_RAW is measured after the protection FETs, so readings fall by up to 80 mV during transmit.\n"
       "Firmware samples in receive, or corrects for the transmit current.", 120.65, 129.54)
result = S.finalize()
