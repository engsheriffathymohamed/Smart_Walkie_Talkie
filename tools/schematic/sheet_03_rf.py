"""Page 3, RF Transceiver: SA818S module, its supply filter, transmit key with hardware interlock, logic interface."""
S = Sheet(3, "03_rf_transceiver", "RF Transceiver")
OX, OY = 187.96, 109.22
S.place("project", "SA818S", "U2", (OX, OY), value="SA818S-U / SA818S-V", fp="",
        ref_at=(-12.7, -19.05), val_at=(2.54, -19.05), side="R",
        Manufacturer="NiceRF", MPN="SA818S-U or SA818S-V (variant open until the band is licensed)")

# ---- supply: SYS_POWER through a ferrite, bulk and ceramic decoupling, to pin 8
RAIL_Y = 63.5
S.pwr("SYS_POWER", (116.84, RAIL_Y))
bead_end = S.two("FB", "FB1", "120R@100MHz 2A", (121.92, RAIL_Y), RIGHT, Manufacturer="Murata", MPN="BLM18PG121SN1D")
S.wire((116.84, RAIL_Y), (121.92, RAIL_Y))
S.wire(bead_end, (OX, RAIL_Y), S.P("U2", 8))
S.flag((134.62, RAIL_Y))
S.pwr("RF_POWER", (180.34, RAIL_Y))
for ref, value, x, kind, footprint in (("C301", "220uF", 142.24, "CP", None), ("C302", "10uF", 152.4, "C", C0805),
                                       ("C303", "100nF", 162.56, "C", None), ("C304", "100pF", 172.72, "C", None)):
    top = S.wire((x, RAIL_Y), (x, RAIL_Y + GRID))
    S.gnd(S.two(kind, ref, value, top, DOWN, fp=footprint))
    S.junction((x, RAIL_Y))
for x in (134.62, 180.34):
    S.junction((x, RAIL_Y))

# ---- transmit key: MCU request AND the PTT button physically pressed
ptt = S.P("U2", 5)                                  # (172.72, 99.06)
pull_node, tap, drain_x = (157.48, ptt[1]), (167.64, ptt[1]), 116.84
S.wire(ptt, tap, pull_node, (drain_x, ptt[1]), (drain_x, ptt[1] + GRID))
S.pwr("MCU_3V3", S.two("R", "R301", "100k", S.wire(pull_node, (pull_node[0], ptt[1] - GRID)), UP))
S.junction(pull_node)
S.hier("RF_PTT_N", S.wire(tap, (tap[0], ptt[1] - 5.08)), "U")
S.junction(tap)
S.put("Transistor_FET", "2N7002", "Q4", 3, (drain_x, ptt[1] + GRID), UP, also={"1": LEFT},
      value="2N7002", ref_at=(6.35, -1.27), val_at=(6.35, 1.27), side="R", Manufacturer="Nexperia", MPN="2N7002,215")
gate, source = S.P("Q4", 1), S.P("Q4", 2)
gate_y = gate[1]
S.wire(gate, (104.14, gate_y), (93.98, gate_y), (88.9, gate_y))
S.gnd(S.two("C", "C305", "100nF", S.wire((104.14, gate_y), (104.14, gate_y + GRID)), DOWN))
S.gnd(S.two("R", "R303", "100k", S.wire((93.98, gate_y), (93.98, gate_y + GRID)), DOWN))
S.junction((104.14, gate_y))
S.junction((93.98, gate_y))
S.hier("RF_PTT_REQ", S.wire(S.two("R", "R302", "10k", (88.9, gate_y), LEFT), (76.2, gate_y)), "L")
S.hier("BTN_PTT_N", S.wire(source, (drain_x, ptt[1] + 27.94), (76.2, ptt[1] + 27.94)), "L")

# ---- logic interface
rxd, txd, sq, pd = S.P("U2", 16), S.P("U2", 17), S.P("U2", 1), S.P("U2", 6)
LABEL_X = 144.78
S.wire(rxd, (165.1, rxd[1]))
S.hier("RF_UART_TX", S.wire(S.two("R", "R312", "100R", (165.1, rxd[1]), LEFT), (LABEL_X, rxd[1])), "L")
S.wire(txd, (154.94, txd[1]))
S.hier("RF_UART_RX", S.wire(S.two("R", "R310", "10k", (154.94, txd[1]), LEFT), (LABEL_X, txd[1])), "L")
S.wire(sq, (165.1, sq[1]))
S.hier("RF_SQ", S.wire(S.two("R", "R308", "10k", (165.1, sq[1]), LEFT), (LABEL_X, sq[1])), "L")
pd_node = (167.64, pd[1])
S.hier("RF_PD", S.wire(pd, pd_node, (LABEL_X, pd[1])), "L")
S.gnd(S.two("R", "R305", "100k", S.wire(pd_node, (pd_node[0], pd[1] + GRID)), DOWN))
S.junction(pd_node)

# ---- transmit power strap: H/L low = 0.5 W. The pin is never driven high.
hl = S.P("U2", 7)
hl_node = (hl[0], 142.24)
S.wire(hl, hl_node)
S.gnd(S.two("R", "R306", "0R", S.wire(hl_node, (hl[0], 144.78)), DOWN))
S.hier("RF_HL_OD", S.wire(S.two("R", "R307", "0R", S.wire(hl_node, (175.26, 142.24)), LEFT, dnp=True), (160.02, 142.24)), "L")
S.junction(hl_node)

# ---- grounds and the analog and RF pins
g1, g2 = S.stub("U2", 9), S.stub("U2", 10)
S.wire(g1, g2)
S.gnd(g2)
S.hier("RF_ANT", S.stub("U2", 12, 2), "R")
S.hier("RF_AF_OUT", S.stub("U2", 3, 2), "R")
S.hier("RF_MIC_IN", S.stub("U2", 18, 2), "R")
S.nc_pins("U2", 2, 4, 11, 13, 14, 15)

S.note("Supply: SA818S runs from SYS_POWER (3.3-4.4 V); its range is reported as 3.3-5.5 V, typical 4.2 V.\n"
       "Transmit current 750 mA at 1 W, 550 mA at 0.5 W; receive 60 mA; PD low under 1 uA.\n"
       "C301 holds the rail during receive-to-transmit steps. Use 1.0 mm track or a pour for RF_POWER.", 15.24, 30.48)
S.note("Transmit key (fail-safe): pin 5 is pulled high = receive. Q4 pulls it low only when\n"
       "RF_PTT_REQ is high AND the PTT button holds BTN_PTT_N at ground (Q4's source).\n"
       "R302 and C305 (1 ms) keep power-up glitches on the MCU pin from keying the transmitter.", 15.24, 43.18)
S.note("PD: low = sleep. R305 keeps the module asleep through reset and boot.\n"
       "H/L: R306 fitted = 0.5 W. For 1 W remove R306 (pin open), only if the licence allows it.\n"
       "R307 (not fitted) lets the MCU pull H/L low as an open drain. Never drive H/L high.", 15.24, 152.4)
S.note("Logic levels: one source gives the module's levels as following its supply (up to 4.4 V).\n"
       "R308 and R310 (10 k) limit the current into the ESP32 pin clamps to under 0.1 mA in that case.\n"
       "Measure pins 1 and 17 at bring-up. Module inputs are driven at 3.3 V.", 15.24, 165.1)
S.note("UART 9600 8N1. Channel, squelch, CTCSS and filters: AT+DMOSETGROUP, AT+SETFILTER.\n"
       "Pin numbers are as reported from the NiceRF SA818S datasheet V1.8: confirm against the PDF.\n"
       "Footprint: none in KiCad's libraries; to be drawn from the maker's drawing (phase 9).", 15.24, 137.16)
result = S.finalize()
