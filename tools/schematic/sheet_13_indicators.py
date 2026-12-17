"""Page 13, Status Indicators: six LEDs, each with its series resistor."""
S = Sheet(13, "13_status_indicators", "Status Indicators")
# reference index, title, colour, resistor, fed from, returns to
LEDS = [
    (1, "POWER", "blue", "220R", "MCU_3V3", "GND"),
    (2, "RECEIVE", "green", "680R", "LED_RX", "GND"),
    (3, "TRANSMIT", "red", "680R", "LED_TX", "GND"),
    (4, "LOW BATTERY", "red", "680R", "MCU_3V3", "FG_ALRT_N"),
    (5, "CHARGING", "amber", "1.2k", "SYS_POWER", "CHG_LED_K"),
    (6, "USB POWER", "green", "1.2k", "SYS_POWER", "PG_LED_K"),
]
RAILS = ("MCU_3V3", "SYS_POWER", "GND")
for index, title, colour, resistor, source, sink in LEDS:
    x = 45.72 + (index - 1) * 38.1
    top = (x, 81.28)
    if source in RAILS:
        S.pwr(source, top)
    else:
        S.hier(source, S.wire(top, (x - 7.62, 81.28)), "L")
    resistor_end = S.two("R", f"R130{index}", resistor, S.wire(top, (x, 83.82)), DOWN)
    cathode = S.two("LED", f"D130{index}", colour, S.wire(resistor_end, (x, 93.98)), DOWN, first="2")
    if sink == "GND":
        S.gnd(cathode)
    else:
        S.hier(sink, S.wire(cathode, (x, 106.68), (x + 5.08, 106.68)), "R")
    S.note(title, x - 7.62, 68.58, size=1.524)

S.note("Currents (forward voltages assumed, to check against the chosen LEDs):\n"
       "blue (3.3 - 2.9) / 220 = 1.8 mA;  green and red (3.3 - 2.0) / 680 = 1.9 mA;\n"
       "amber and green on SYS_POWER (4.4 - 2.0) / 1.2k = 2.0 mA while USB is connected.", 15.24, 132.08)
S.note("POWER lights whenever the 3.3 V rail is up. RECEIVE and TRANSMIT are driven by the MCU (under 2 mA, no transistor needed).\n"
       "LOW BATTERY is sunk by the fuel gauge alert output. CHARGING and USB POWER are sunk by the charger's\n"
       "open-drain outputs, so they work with the radio switched off. Charge complete = USB POWER on, CHARGING off.",
       15.24, 149.86)
S.note("LEDs: 0603, part numbers open. Light pipes or windows in the front shell.", 15.24, 167.64)
result = S.finalize()
