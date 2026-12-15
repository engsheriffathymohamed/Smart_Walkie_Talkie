"""Page 9, USB Type-C Interface: receptacle, VBUS fuse and clamp, CC resistors and sense, data-line ESD protection."""
S = Sheet(9, "09_usb_type_c", "USB Type-C Interface")
RAIL = 40.64
S.place("Connector", "USB_C_Receptacle_USB2.0_16P", "J2", (60.96, 104.14), value="USB-C 16P",
        fp="Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12", ref_at=(-10.16, -22.86), val_at=(-10.16, -20.32),
        side="R", Manufacturer="Korean Hroparts Elec", MPN="TYPE-C-31-M-12")
S.place("Power_Protection", "USBLC6-2SC6", "U9", (200.66, 101.6), value="USBLC6-2SC6",
        ref_at=(1.27, -8.89), val_at=(1.27, -6.35), side="R", Manufacturer="STMicroelectronics", MPN="USBLC6-2SC6")

# ---- VBUS: resettable fuse, clamp, input capacitor
S.wire(S.P("J2", "A4"), (78.74, 88.9), (78.74, RAIL), (83.82, RAIL))
S.wire(S.two("F", "F1", "1.1A PTC", (83.82, RAIL), RIGHT), (200.66, RAIL), S.P("U9", 5))
S.hang("D1", "SMF6.0A", 104.14, RAIL, kind="TVS", fp="Diode_SMD:D_SOD-123F", Manufacturer="Littelfuse", MPN="SMF6.0A")
S.hang("C901", "1uF", 116.84, RAIL, fp=C0603, Voltage="25 V")
S.pwr("USB_5V", (132.08, RAIL))
S.flag((142.24, RAIL))
S.lbl("VBUS_CONN", (78.74, 60.96), "U")

# ---- CC1 and CC2: 5.1 k to ground each (sink), summed through 100 k for the source-current sense
S.wire(S.P("J2", "A5"), (83.82, 93.98), (83.82, 60.96), (104.14, 60.96))
S.hang("R901", "5.1k", 96.52, 60.96, kind="R")
S.wire(S.two("R", "R903", "100k", (104.14, 60.96), RIGHT), (119.38, 60.96), (119.38, 78.74))
S.wire(S.P("J2", "B5"), (88.9, 96.52), (88.9, 78.74), (104.14, 78.74))
S.hang("R902", "5.1k", 96.52, 78.74, kind="R")
S.hier("USB_CC_SENSE", S.wire(S.two("R", "R904", "100k", (104.14, 78.74), RIGHT), (137.16, 78.74)), "R")
S.junction((119.38, 78.74))
S.hang("C902", "100nF", 127.0, 78.74)

# ---- D- and D+: both receptacle rows joined, through the ESD array, then series resistors to the MCU
S.wire(S.P("J2", "B7"), (81.28, 104.14), (81.28, 101.6))
S.wire(S.P("J2", "A7"), (81.28, 101.6), S.P("U9", 1))
S.junction((81.28, 101.6))
S.wire(S.P("J2", "A6"), (81.28, 106.68), (81.28, 109.22))
S.wire(S.P("J2", "B6"), (81.28, 109.22), (187.96, 109.22), (187.96, 104.14), S.P("U9", 3))
S.junction((81.28, 109.22))
S.lbl("USB_D_N_CONN", (114.3, 101.6), "R")
S.lbl("USB_D_P_CONN", (114.3, 109.22), "R")
S.hier("USB_D_N", S.wire(S.two("R", "R906", "0R", S.wire(S.P("U9", 6), (210.82, 101.6)), RIGHT), (226.06, 101.6)), "R")
S.hier("USB_D_P", S.wire(S.two("R", "R905", "0R", S.wire(S.P("U9", 4), (208.28, 104.14), (208.28, 114.3), (210.82, 114.3)),
                               RIGHT), (226.06, 114.3)), "R")
S.gnd(S.stub("U9", 2))

# ---- unused and ground pins
S.nc_pins("J2", "A8", "B8")
shell, ground = S.stub("J2", "SH"), S.stub("J2", "A1")
S.wire(shell, ground)
S.gnd(ground)

S.note("Sink only: two separate 5.1 k resistors on CC1 and CC2 (R901, R902), as USB Type-C requires.\n"
       "USB_CC_SENSE reads half of the active CC voltage: about 0.2 V default, 0.45 V for 1.5 A, 0.85 V for 3 A.\n"
       "Firmware raises the charger's input limit above 500 mA only when the source advertises 1.5 A or more.",
       15.24, 142.24)
S.note("F1: PTC, 1.1 A hold, 6 V or more, 1206 (part number open). D1: 6 V stand-off clamp, cathode (pin 1) to VBUS.\n"
       "Charger input withstands 28 V and shuts off above 10.5 V. Total capacitance on VBUS stays under 10 uF.",
       15.24, 157.48)
S.note("USB 2.0 full speed to the ESP32-S3 native USB (GPIO19 = D-, GPIO20 = D+).\n"
       "Route D+ and D- as a pair, 0.25 mm wide with 0.2 mm gap over the ground plane, under 40 mm.\n"
       "R905 and R906 are 0 ohm places for series resistors, as Espressif's guidelines suggest keeping.",
       15.24, 170.18)
result = S.finalize()
