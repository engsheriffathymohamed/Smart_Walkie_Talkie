"""Page 5, Microphone Preamplifier: electret bias, MAX4466 gain 11 with voice band-pass, level pad to the module."""
S = Sheet(5, "05_microphone_preamp", "Microphone Preamplifier")
RAIL = 50.8
S.place("project", "MAX4466", "U6", (170.18, 99.06), value="MAX4466EXK+T", fp="Package_TO_SOT_SMD:SOT-353_SC-70-5",
        ref_at=(1.27, -7.62), val_at=(1.27, -5.08), side="R", Manufacturer="Analog Devices", MPN="MAX4466EXK+T")
plus, minus, out = S.P("U6", 1), S.P("U6", 3), S.P("U6", 4)


def hang(ref, value, x, y, kind="C", footprint=None, dnp=False):
    """A part from the lane at (x, y) down to ground."""
    top = S.wire((x, y), (x, y + GRID))
    S.gnd(S.two(kind, ref, value, top, DOWN, fp=footprint, dnp=dnp))
    S.junction((x, y))


# ---- quiet supply for the microphone and the preamp: MCU_3V3 through 100 ohm and 10 uF
S.pwr("MCU_3V3", (58.42, RAIL))
S.wire((58.42, RAIL), (63.5, RAIL))
S.wire(S.two("R", "R501", "100R", (63.5, RAIL), RIGHT), (167.64, RAIL), S.P("U6", 5))
hang("C501", "10uF", 76.2, RAIL, footprint=C0805)
hang("C502", "100nF", 86.36, RAIL)
S.flag((99.06, RAIL))
S.lbl("MIC_3V3", (119.38, RAIL), "R")

# ---- capsule bias: 1 k + 10 uF filter, 2.2 k load
bias_top = S.wire((106.68, RAIL), (106.68, 53.34))
S.junction((106.68, RAIL))
filter_node, mic_node = (106.68, 63.5), (106.68, 96.52)
S.wire(S.two("R", "R502", "1k", bias_top, DOWN), filter_node, (106.68, 66.04))
S.gnd(S.two("C", "C503", "10uF", S.wire(filter_node, (116.84, 63.5), (116.84, 66.04)), DOWN, fp=C0805))
S.junction(filter_node)
S.wire(S.two("R", "R503", "2.2k", (106.68, 66.04), DOWN), mic_node, (106.68, 101.6))
S.put("Device", "Microphone_Condenser", "MK1", 2, (106.68, 101.6), UP, value="Electret -44 dB",
      fp="Sensor_Audio:CUI_CMC-4013-SMT", ref_at=(-5.08, -1.27), val_at=(-5.08, 1.27), side="L",
      Manufacturer="CUI Devices", MPN="CMC-4013-SMT-TR")
S.gnd(S.P("MK1", 1))
S.junction(mic_node)

# ---- RF bypass at the capsule, AC coupling, mid-supply reference
S.wire(mic_node, (132.08, 96.52))
hang("C504", "100pF", 114.3, 96.52)
hang("C505", "33pF", 124.46, 96.52)
input_node, ref_node = (152.4, 96.52), (152.4, 73.66)
S.wire(S.two("C", "C506", "100nF", (132.08, 96.52), RIGHT), input_node, plus)
S.wire(S.two("R", "R506", "100k", S.wire(input_node, (152.4, 93.98)), UP), ref_node, (152.4, 71.12))
S.wire(S.two("R", "R504", "100k", (152.4, 71.12), UP), (152.4, RAIL))
S.junction((152.4, RAIL))
S.junction(input_node)
S.wire(ref_node, (132.08, 73.66))
S.junction(ref_node)
hang("R505", "100k", 142.24, 73.66, kind="R")
S.gnd(S.two("C", "C507", "1uF", S.wire((132.08, 73.66), (132.08, 76.2)), DOWN))
S.lbl("MIC_VREF", (134.62, 73.66), "R")

# ---- gain 1 + R507 / R508 = 11; C509 sets the 340 Hz high-pass, C508 the 3.4 kHz low-pass
out_node, fb_node = (182.88, 99.06), (154.94, 101.6)
S.wire(out, out_node)
S.wire(minus, fb_node)
S.wire(out_node, (182.88, 119.38), (177.8, 119.38), (172.72, 119.38))
S.wire(S.two("R", "R507", "100k", (172.72, 119.38), LEFT), (160.02, 119.38), (154.94, 119.38), fb_node)
S.wire((177.8, 119.38), (177.8, 129.54), (172.72, 129.54))
S.wire(S.two("C", "C508", "470pF", (172.72, 129.54), LEFT), (160.02, 129.54), (160.02, 119.38))
S.junction((177.8, 119.38))
S.junction((160.02, 119.38))
S.junction(fb_node)
S.junction(out_node)
gain_end = S.two("R", "R508", "10k", S.wire(fb_node, (149.86, 101.6)), LEFT)
S.gnd(S.two("C", "C509", "47nF", S.wire(gain_end, (137.16, 101.6), (137.16, 104.14)), DOWN))
S.gnd(S.stub("U6", 2))
S.hier("MIC_PRE_OUT", S.wire(out_node, (182.88, 88.9), (187.96, 88.9)), "R")

# ---- level pad with trimmer: about 10 mV RMS at the module for 94 dB SPL at the capsule
pad_in = S.two("R", "R509", "3.3k", S.wire(S.two("C", "C510", "1uF", S.wire(out_node, (187.96, 99.06)), RIGHT),
                                           (200.66, 99.06)), RIGHT)
S.put("Device", "R_Potentiometer_Trim", "RV2", 1, S.wire(pad_in, (213.36, 99.06)), LEFT, also={"2": UP},
      value="5k", fp="Potentiometer_SMD:Potentiometer_Bourns_TC33X_Vertical", ref_at=(0, 3.81), val_at=(0, 6.35),
      Manufacturer="Bourns", MPN="TC33X-2-502E")
wiper, trim_end = S.P("RV2", 2), S.P("RV2", 3)
S.wire(wiper, (223.52, wiper[1]), (223.52, 99.06))
S.wire(trim_end, (243.84, 99.06))
S.junction((223.52, 99.06))
hang("R510", "1k", 228.6, 99.06, kind="R")
hang("C511", "56nF", 238.76, 99.06)
S.hier("RF_MIC_IN", S.wire(S.two("C", "C512", "1uF", (243.84, 99.06), RIGHT), (256.54, 99.06)), "R")

S.note("Capsule: bias 3.3 V - (1 k + 2.2 k) x 0.4 mA = 2.0 V. Output about 6.3 mV RMS at 94 dB SPL (-44 dBV, assumed).\n"
       "Gain = 1 + 100k / 10k = 11 (20.8 dB); MAX4466 minimum stable gain is 5, GBW 600 kHz gives 55 kHz bandwidth.\n"
       "High-pass 1 / (2 pi x 10k x 47n) = 339 Hz. Low-pass 1 / (2 pi x 100k x 470p) = 3.39 kHz.", 15.24, 142.24)
S.note("Pad: 69 mV at the preamp output x 1k / (3.3k + RV2 + 1k) = 16 mV (RV2 = 0) to 7.4 mV (RV2 = 5 k).\n"
       "The SA818S microphone input is rated 10 mV. RV2 sets the deviation on the bench (2.5 kHz peak at 12.5 kHz spacing).\n"
       "C511 adds a second low-pass near 3.4 kHz. Clipping: 3.1 V peak to peak at the output = 100 mV RMS in = 118 dB SPL.",
       15.24, 157.48)
S.note("C504 and C505 shunt RF picked up on the capsule leads (VHF and UHF).\n"
       "Keep this block away from the antenna, the speaker amplifier and the buck-boost inductor.", 15.24, 172.72)
result = S.finalize()
