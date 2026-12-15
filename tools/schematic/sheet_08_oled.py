"""Page 8, OLED Display: 4-pin socket for a 0.96 inch SSD1306 module, supply-order jumpers, I2C pull-ups."""
S = Sheet(8, "08_oled_display", "OLED Display")
JUMPER = "Jumper:SolderJumper-3_P1.3mm_Bridged12_RoundedPad1.0x1.5mm"
S.place("Connector_Generic", "Conn_01x04", "J3", (190.5, 99.06), value="OLED 0.96in SSD1306 I2C",
        fp="Connector_PinSocket_2.54mm:PinSocket_1x04_P2.54mm_Vertical_SMD_Pin1Left",
        ref_at=(1.27, -6.35), val_at=(1.27, 8.89))
pin1, pin2, scl, sda = (S.P("J3", number) for number in (1, 2, 3, 4))

# ---- supply-order jumpers: default bridges give pin 1 = GND, pin 2 = 3.3 V
S.put("Jumper", "SolderJumper_3_Bridged12", "JP1", 2, (175.26, 78.74), DOWN, value="GND | 3V3", fp=JUMPER,
      ref_at=(0, -8.128), val_at=(0, -5.588))
S.put("Jumper", "SolderJumper_3_Bridged12", "JP2", 2, (154.94, 78.74), DOWN, value="3V3 | GND", fp=JUMPER,
      ref_at=(0, -8.128), val_at=(0, -5.588))
S.wire(pin1, (175.26, 96.52), (175.26, 78.74))
S.wire(pin2, (154.94, 99.06), (154.94, 78.74))
ground = (165.1, 74.93)
S.wire(S.P("JP1", 1), ground)
S.wire(S.P("JP2", 3), ground)
S.gnd(ground)
S.pwr("MCU_3V3", S.wire(S.P("JP1", 3), (185.42, 74.93)))
S.pwr("MCU_3V3", S.wire(S.P("JP2", 1), (144.78, 74.93)))
S.wire((154.94, 86.36), (160.02, 86.36))
S.wire(S.two("C", "C801", "1uF", (160.02, 86.36), RIGHT), (175.26, 86.36))
S.junction((154.94, 86.36))
S.junction((175.26, 86.36))

# ---- I2C with pull-ups
S.hier("I2C_SCL", S.wire(scl, (144.78, 101.6), (134.62, 101.6)), "L")
S.pwr("MCU_3V3", S.two("R", "R801", "4.7k", S.wire((144.78, 101.6), (144.78, 99.06)), UP))
S.junction((144.78, 101.6))
S.hier("I2C_SDA", S.wire(sda, (116.84, 104.14), (106.68, 104.14)), "L")
S.pwr("MCU_3V3", S.two("R", "R802", "4.7k", S.wire((116.84, 104.14), (116.84, 101.6)), UP))
S.junction((116.84, 104.14))

S.note("Display: 0.96 inch, 128 x 64, SSD1306, I2C address 0x3C, 3.3 V, on a 4-pin SMD socket (J3).\n"
       "4-pin modules exist with pin order GND-VCC-SCL-SDA and with VCC-GND-SCL-SDA.\n"
       "JP1 and JP2 are bridged for GND-VCC by default. For a VCC-GND module cut both bridges and solder the other side.\n"
       "Check the module before it is plugged in: a wrong order puts 3.3 V across it backwards.", 15.24, 35.56)
S.note("Pull-ups: R_min = (3.3 - 0.4) / 3 mA = 967 ohm. With about 50 pF on the bus (estimate),\n"
       "R_max = 300 ns / (0.8473 x 50 pF) = 7.1 k at 400 kHz. 4.7 k gives a 199 ns rise time.\n"
       "Many modules carry their own 4.7 k or 10 k pull-ups; the parallel value stays above R_min.\n"
       "The fuel gauge (page 12, address 0x36) shares this bus.", 15.24, 132.08)
S.note("The module stands at least 3 mm above the board: battery holder pin 1 and one locating hole\n"
       "come through underneath it. Cover the pin end with insulating tape.", 15.24, 154.94)
result = S.finalize()
