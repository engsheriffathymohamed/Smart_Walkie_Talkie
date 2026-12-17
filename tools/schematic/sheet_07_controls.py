"""Page 7, PTT and User Controls: four buttons with pull-up and debounce, and the power switch on the volume control."""
S = Sheet(7, "07_ptt_user_controls", "PTT and User Controls")
PTS645 = dict(fp="Button_Switch_SMD:SW_SPST_PTS645Sx43SMTR92", Manufacturer="C&K", MPN="PTS645SM43SMTR92 LFS")
BUTTONS = [
    ("SW1", "PTT", "BTN_PTT_N", 1, 60.96, dict(fp="Button_Switch_SMD:SW_SPST_EVQP7A", Manufacturer="Panasonic",
                                               MPN="EVQ-P7A01P")),
    ("SW2", "CH-", "BTN_DOWN_N", 2, 111.76, PTS645),
    ("SW3", "MENU", "BTN_MENU_N", 3, 162.56, PTS645),
    ("SW4", "CH+", "BTN_UP_N", 4, 213.36, PTS645),
]
for ref, name, net, index, x, part in BUTTONS:
    node_point = (x, 76.2)
    S.pwr("MCU_3V3", (x, 60.96))
    S.wire(S.two("R", f"R70{index}", "10k", S.wire((x, 60.96), (x, 63.5)), DOWN), node_point, (x, 83.82))
    S.put("Switch", "SW_Push", ref, 1, (x, 83.82), UP, value=name, ref_at=(3.81, -1.27), val_at=(3.81, 1.27),
          side="R", **part)
    S.gnd(S.P(ref, 2))
    S.gnd(S.two("C", f"C70{index}", "100nF", S.wire(node_point, (x - 10.16, 76.2), (x - 10.16, 78.74)), DOWN))
    S.hier(net, S.wire(node_point, (x + 10.16, 76.2)), "R")
    S.junction(node_point)

# ESD clamp on the PTT line: the PTT paddle is the control the hand touches most
S.gnd(S.two("TVS", "D701", "PESD5V0S1BA", S.wire((50.8, 76.2), (33.02, 76.2), (33.02, 78.74)), DOWN,
            Manufacturer="Nexperia", MPN="PESD5V0S1BA"))
S.junction((50.8, 76.2))

# ---- power switch: unit 2 of the volume control. It carries only the regulator enable signal.
S.pwr("SYS_POWER", (60.96, 132.08))
S.wire((60.96, 132.08), (71.12, 132.08))
S.put("project", "RK097_Pot_Switch", "RV1", 4, (71.12, 132.08), LEFT, unit=2, ref_at=(0, -5.08), val_at=(0, 3.81), **RV1)
switch_node, sense_node = (91.44, 132.08), (91.44, 144.78)
S.hier("PWR_SW", S.wire(S.P("RV1", 5, unit=2), switch_node, (132.08, 132.08)), "R")
S.wire(S.two("R", "R705", "100k", S.wire(switch_node, (91.44, 134.62)), DOWN), sense_node, (91.44, 147.32))
S.gnd(S.two("R", "R706", "220k", (91.44, 147.32), DOWN))
S.hier("PWR_SW_SENSE", S.wire(sense_node, (132.08, 144.78)), "R")
S.gnd(S.two("C", "C705", "100nF", S.wire((104.14, 144.78), (104.14, 147.32)), DOWN))
for point in (switch_node, sense_node, (104.14, 144.78)):
    S.junction(point)

S.note("Buttons are active low: 10 k pull-up to MCU_3V3, 100 nF to ground (1 ms), firmware debounce 20 ms.\n"
       "BTN_PTT_N is also the source of the transmit FET on page 3: with the button released that node sits at 3.3 V\n"
       "and the transmitter cannot be keyed, whatever the MCU pin does.", 15.24, 30.48)
S.note("SW1: side-push switch behind the PTT paddle. SW2-SW4: 6 x 6 mm tactile switches under the display.\n"
       "All are surface-mount: the battery holder is on the back of this area.", 15.24, 45.72)
S.note("Power switch: closed = PWR_SW at SYS_POWER, which enables the 3.3 V regulator (page 11).\n"
       "PWR_SW_SENSE = SYS x 220k / 320k = 2.3 to 3.0 V: firmware sees the switch open, saves settings,\n"
       "mutes, then releases PWR_HOLD. Switch current is a few microamps; its contact rating is not a limit.",
       15.24, 167.64)
result = S.finalize()
