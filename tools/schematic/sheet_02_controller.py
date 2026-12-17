"""Page 2, ESP32-S3 Controller: module, decoupling, reset RC, boot pull-up, and every GPIO net."""
S = Sheet(2, "02_esp32s3_controller", "ESP32-S3 Controller")
OX, OY = 127.0, 109.22
S.place("RF_Module", "ESP32-S3-WROOM-1", "U1", (OX, OY), value="ESP32-S3-WROOM-1-N8", fp="RF_Module:ESP32-S3-WROOM-1",
        Manufacturer="Espressif", MPN="ESP32-S3-WROOM-1-N8")
S.text("U1", ref_at=(-2.54, -26.67), side="L")
S.text("U1", val_at=(2.54, -26.67), side="R")

# module pin number -> net (GPIO in the comment)
NETS = {
    39: "BAT_ADC",        # GPIO1  ADC1_CH0
    38: "BAT_TEMP_ADC",   # GPIO2  ADC1_CH1
    4: "USB_CC_SENSE",    # GPIO4  ADC1_CH3
    5: "CHG_STAT_N",      # GPIO5
    6: "RF_SQ",           # GPIO6
    7: "RF_PD",           # GPIO7
    12: "I2C_SDA",        # GPIO8
    17: "I2C_SCL",        # GPIO9
    18: "BTN_PTT_N",      # GPIO10
    19: "BTN_UP_N",       # GPIO11
    20: "BTN_DOWN_N",     # GPIO12
    21: "BTN_MENU_N",     # GPIO13
    22: "PWR_SW_SENSE",   # GPIO14
    8: "RF_PTT_REQ",      # GPIO15
    9: "RF_HL_OD",        # GPIO16
    10: "RF_UART_TX",     # GPIO17
    11: "RF_UART_RX",     # GPIO18
    13: "USB_D_N",        # GPIO19
    14: "USB_D_P",        # GPIO20
    23: "PWR_HOLD",       # GPIO21
    31: "AMP_EN",         # GPIO38
    32: "CHG_PGOOD_N",    # GPIO39
    33: "FG_ALRT_N",      # GPIO40
    34: "CHG_EN1_LOW",    # GPIO41
    35: "CHG_EN2",        # GPIO42
    37: "DBG_UART_TX",    # GPIO43 TXD0
    36: "DBG_UART_RX",    # GPIO44 RXD0
    24: "LED_TX",         # GPIO47
    25: "LED_RX",         # GPIO48
}
for number, net in NETS.items():
    end = S.stub("U1", number, 2)
    S.hier(net, end, "L" if end[0] < OX else "R")
# GPIO3, GPIO45, GPIO46: strap pins left open. GPIO35-37: used inside octal-memory variants.
S.nc_pins("U1", 15, 26, 16, 28, 29, 30)

# ---- 3.3 V and decoupling at the module supply pin
supply = (OX, 63.5)
S.wire(S.P("U1", 2), supply, (137.16, 63.5), (147.32, 63.5))
S.pwr("MCU_3V3", supply)
S.hang("C202", "22uF", 137.16, 63.5, fp=C0805)
S.gnd(S.two("C", "C203", "100nF", S.wire((147.32, 63.5), (147.32, 66.04)), DOWN))
S.gnd(S.stub("U1", 1))

# ---- EN: 10 k pull-up and 1 uF give the power-on reset delay; RESET button is on page 14
enable = S.stub("U1", 3, 2)
S.hier("ESP_EN", S.wire(enable, (enable[0], 71.12), (66.04, 71.12)), "L")
S.pwr("MCU_3V3", S.two("R", "R201", "10k", S.wire((91.44, 71.12), (91.44, 68.58)), UP))
S.junction((91.44, 71.12))
S.hang("C201", "1uF", 81.28, 71.12)

# ---- GPIO0: pull-up for normal boot; BOOT button is on page 14
boot = S.stub("U1", 27, 2)
S.hier("ESP_BOOT", S.wire(boot, (99.06, boot[1]), (93.98, boot[1])), "L")
S.pwr("MCU_3V3", S.two("R", "R202", "10k", S.wire((99.06, boot[1]), (99.06, boot[1] - GRID)), UP))
S.junction((99.06, boot[1]))

S.note("Boot straps: GPIO0 high (R202) = run from flash; BOOT button pulls it low for download.\n"
       "GPIO45 and GPIO46 must be low at reset: left open (internal pull-downs). GPIO3 left open.\n"
       "EN: R201 x C201 = 10 ms reset delay, the values Espressif recommends.", 175.26, 66.04)
S.note("Analog inputs use ADC1 only (GPIO1, 2, 4): ADC2 is not used, so Wi-Fi cannot disturb a reading.\n"
       "GPIO19 / GPIO20 are the native USB pair. GPIO43 / GPIO44 are UART0 for logs.\n"
       "GPIO35-37 stay unconnected so that any ESP32-S3-WROOM-1 memory variant can be fitted.", 175.26, 83.82)
S.note("Fail-safe at reset, set by resistors on the other pages:\n"
       "RF_PD low (module asleep), RF_PTT_REQ low (receive), AMP_EN low (muted), PWR_HOLD low,\n"
       "CHG_EN2 low and CHG_EN1 high (500 mA USB charge mode).", 175.26, 101.6)
S.note("Wi-Fi and Bluetooth are switched off during radio operation (less interference, about 45 mA instead of up to 355 mA).\n"
       "Supply: 3.3 V from the TPS63001; the module needs 500 mA available. C202 and C203 sit at pin 2.\n"
       "Antenna end of the module on the board edge, no copper under it on any layer.", 15.24, 160.02)
S.note("Full pin table and firmware pin map: docs/03_GPIO_Allocation.md", 15.24, 172.72)
result = S.finalize()
