"""Page 14, Programming and Test Points: BOOT and RESET buttons, UART header, test pads, mounting holes."""
S = Sheet(14, "14_programming_test_points", "Programming and Test Points")
B3U = dict(fp="Button_Switch_SMD:SW_SPST_B3U-1000P", Manufacturer="Omron", MPN="B3U-1000P")
PAD = "TestPoint:TestPoint_Pad_D1.5mm"

# ---- BOOT and RESET (pull-up and reset RC are beside the module on page 2)
for ref, name, net, y in (("SW5", "BOOT", "ESP_BOOT", 63.5), ("SW6", "RESET", "ESP_EN", 83.82)):
    S.hier(net, (35.56, y), "L")
    S.wire((35.56, y), (45.72, y))
    S.put("Switch", "SW_Push", ref, 1, (45.72, y), LEFT, value=name, ref_at=(0, -5.08), val_at=(0, 3.81), **B3U)
    S.gnd(S.wire(S.P(ref, 2), (60.96, y)))

# ---- UART0 header for logs and recovery
S.place("Connector_Generic", "Conn_01x04", "J5", (66.04, 116.84), value="UART debug",
        fp="Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical", ref_at=(1.27, -6.35), val_at=(1.27, 8.89))
S.pwr("MCU_3V3", S.wire(S.P("J5", 1), (53.34, 114.3)))
S.hier("DBG_UART_TX", S.wire(S.P("J5", 2), (55.88, 116.84)), "L")
S.hier("DBG_UART_RX", S.wire(S.P("J5", 3), (55.88, 119.38)), "L")
S.gnd(S.wire(S.P("J5", 4), (53.34, 121.92)))

# ---- test pads: supplies in the upper row, signals in the lower row
SUPPLIES = [("USB_5V", "5V"), ("BAT_RAW", "BAT"), ("SYS_POWER", "SYS"), ("MCU_3V3", "3V3"), ("RF_POWER", "RF"),
            ("AUDIO_POWER", "AUD"), ("GND", "GND"), ("GND", "GND")]
SIGNALS = [("DBG_UART_TX", "TXD"), ("DBG_UART_RX", "RXD"), ("ESP_EN", "EN"), ("ESP_BOOT", "BOOT"), ("RF_PTT_N", "PTT"),
           ("RF_PD", "PD"), ("MIC_PRE_OUT", "MIC"), ("RF_AF_OUT", "AF"), ("I2C_SDA", "SDA"), ("I2C_SCL", "SCL")]
number = 0
for row_y, row in ((50.8, SUPPLIES), (96.52, SIGNALS)):
    for column, (net, mark) in enumerate(row):
        number += 1
        x = 99.06 + column * 15.24
        S.place("Connector", "TestPoint", f"TP{number}", (x, row_y), value=mark, fp=PAD,
                ref_at=(0, -8.89), val_at=(0, -6.35))
        end = S.wire((x, row_y), (x, row_y + GRID))
        if net == "GND":
            S.gnd(end)
        elif row is SUPPLIES:
            S.pwr(net, end, flip=True)
        else:
            S.hier(net, end, "D")

# ---- mounting holes
for index in range(4):
    S.place("Mechanical", "MountingHole", f"H{index + 1}", (104.14 + index * 20.32, 149.86), value="M3",
            fp="MountingHole:MountingHole_3.2mm_M3", ref_at=(0, -5.08), val_at=(0, 5.08))

S.note("Programming: native USB (page 9). Hold BOOT, tap RESET, release BOOT to force the download mode.\n"
       "J5 carries UART0 for boot logs and recovery; not fitted in production.", 15.24, 30.48)
S.note("Test pads: 1.5 mm, on the back, labelled in silkscreen with the short names shown.\n"
       "No pad on the antenna line: RF is measured at the SMA connector.", 99.06, 129.54)
S.note("H1-H4: M3 holes, 3.2 mm, at 4 mm from the board edges. Not plated to ground:\n"
       "the enclosure screws stay isolated from the circuit.", 99.06, 165.1)
result = S.finalize()
