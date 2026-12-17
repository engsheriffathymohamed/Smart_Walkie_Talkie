"""Page 6, Audio Power Amplifier: volume control, PAM8302A class-D bridge amplifier, speaker connector."""
S = Sheet(6, "06_audio_power_amp", "Audio Power Amplifier")
RAIL = 66.04
BEAD = dict(Manufacturer="Murata", MPN="BLM18PG121SN1D")
S.place("Amplifier_Audio", "PAM8302AAS", "U7", (165.1, 99.06), value="PAM8302AASCR", fp="Package_SO:MSOP-8_3x3mm_P0.65mm",
        ref_at=(1.27, -11.43), val_at=(1.27, -8.89), side="R", Manufacturer="Diodes Incorporated", MPN="PAM8302AASCR")
shutdown, in_plus, in_minus = S.P("U7", 1), S.P("U7", 3), S.P("U7", 4)
out_plus, out_minus = S.P("U7", 5), S.P("U7", 8)


def hang(ref, value, x, y, kind="C", footprint=None):
    top = S.wire((x, y), (x, y + GRID))
    S.gnd(S.two(kind, ref, value, top, DOWN, fp=footprint))
    S.junction((x, y))


# ---- supply: SYS_POWER through a ferrite, bulk and ceramic decoupling
S.pwr("SYS_POWER", (104.14, RAIL))
S.wire((104.14, RAIL), (109.22, RAIL))
S.wire(S.two("FB", "FB2", "120R@100MHz 2A", (109.22, RAIL), RIGHT, **BEAD), (165.1, RAIL), S.P("U7", 6))
S.flag((121.92, RAIL))
hang("C601", "100uF", 127.0, RAIL, kind="CP")
hang("C602", "1uF", 137.16, RAIL)
hang("C609", "100nF", 147.32, RAIL)
S.pwr("AUDIO_POWER", (154.94, RAIL))

# ---- received audio: pad resistor, 10 k log volume control (unit 1 of RV1), coupling
S.put("project", "RK097_Pot_Switch", "RV1", 2, (121.92, 93.98), RIGHT, unit=1, ref_at=(-3.81, -1.27),
      val_at=(-3.81, 1.27), side="L", **RV1)
S.wire(S.P("RV1", 2), (132.08, 93.98))
hang("C606", "1nF", 127.0, 93.98)
S.wire(S.two("C", "C604", "100nF", (132.08, 93.98), RIGHT), in_plus)
S.gnd(S.wire(S.P("RV1", 1), (116.84, 101.6)))
pad_end = S.two("R", "R601", "22k", S.wire(S.P("RV1", 3), (116.84, 83.82), (111.76, 83.82)), LEFT)
S.hier("RF_AF_OUT", S.wire(S.two("C", "C603", "1uF", S.wire(pad_end, (99.06, 83.82)), LEFT), (83.82, 83.82)), "L")
S.gnd(S.wire(S.two("C", "C605", "100nF", S.wire(in_minus, (149.86, 99.06)), LEFT), (137.16, 99.06), (137.16, 101.6)))

# ---- mute: shutdown pin low = amplifier off (default)
S.hier("AMP_EN", S.wire(shutdown, (152.4, 104.14), (152.4, 114.3), (116.84, 114.3)), "L")
hang("R602", "100k", 127.0, 114.3, kind="R")

# ---- bridge outputs through ferrite + 1 nF to the speaker connector
S.wire(S.two("FB", "FB3", "120R@100MHz", S.wire(out_plus, (180.34, 93.98)), RIGHT, **BEAD), (218.44, 93.98))
hang("C607", "1nF", 193.04, 93.98)
low_lane = S.wire(out_minus, (177.8, 99.06), (177.8, 114.3), (180.34, 114.3))
S.wire(S.two("FB", "FB4", "120R@100MHz", low_lane, RIGHT, **BEAD), (210.82, 114.3), (210.82, 96.52), (218.44, 96.52))
hang("C608", "1nF", 203.2, 114.3)
S.put("Connector_Generic_MountingPin", "Conn_01x02_MountingPin", "J4", 1, (218.44, 93.98), LEFT, value="Speaker 4R",
      fp="Connector_JST:JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal", ref_at=(0, -5.08), val_at=(0, -2.794),
      Manufacturer="JST", MPN="S2B-PH-SM4-TB")
S.gnd(S.stub("J4", "MP"))
S.gnd(S.stub("U7", 7))
S.nc_pins("U7", 2)

S.note("Level plan: AF_OUT 700 mV (reported, 200 ohm source) into R601 and the volume control, which the amplifier's\n"
       "10 k input loads: 700 mV x 5k / (22k + 0.2k + 5k) = 129 mV at full volume. Gain 15 (23.5 dB, fixed): 1.93 V RMS.",
       15.24, 30.48)
S.note("Power into 4 ohm: 0.93 W at this level. Limit at 1 % THD: 0.80 W at 3.3 V, 0.95 W at 3.6 V, 1.29 W at 4.2 V.\n"
       "The speaker's 3 W rating cannot be reached from one cell. Peak supply current about 0.41 A.", 15.24, 43.18)
S.note("Bridge-tied load: J4 pins 1 and 2 are both driven outputs. Neither speaker wire may touch ground.\n"
       "LS1: 40 mm, 4 ohm speaker on leads, mounted in the front shell.", 15.24, 165.1)
S.note("AMP_EN low (R602) = shutdown: muted at reset and during transmit, about 1 uA.\n"
       "Firmware raises AMP_EN 20 ms after the squelch opens, and drops it before PTT, to avoid pops.\n"
       "FB3, FB4, C607, C608 keep class-D edges off the speaker leads, which sit beside the receiver.", 15.24, 132.08)
S.note("RV1: Alps RK097 with switch. Unit 1 (here) is the volume track, pin 3 = clockwise end.\n"
       "Unit 2, the power switch, is on page 7. Pin order must be checked against the Alps drawing.", 15.24, 149.86)
result = S.finalize()
