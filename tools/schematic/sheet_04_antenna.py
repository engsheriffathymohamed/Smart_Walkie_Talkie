"""Page 4, Antenna Interface: SA818S antenna pin, pi low-pass footprint, SMA connector."""
S = Sheet(4, "04_antenna_interface", "Antenna Interface")
Y = 88.9
RF0603 = "Capacitor_SMD:C_0603_1608Metric"

S.hier("RF_ANT", (45.72, Y), "L")
node_in, node_out = (60.96, Y), (83.82, Y)
series_end = S.two("L", "L401", "0R link", (68.58, Y), RIGHT,
                   Note="Fit 0 ohm until the band is fixed, then the maker's low-pass inductor")
S.wire((45.72, Y), node_in, (68.58, Y))
S.wire(series_end, node_out)
S.put("Connector", "Conn_Coaxial", "J1", 1, (106.68, Y), LEFT, value="SMA edge",
      fp="Connector_Coaxial:SMA_Samtec_SMA-J-P-H-ST-EM1_EdgeMount", ref_at=(0, -6.35), val_at=(0, -4.064),
      Manufacturer="Samtec", MPN="SMA-J-P-H-ST-EM1")
S.wire(node_out, S.P("J1", 1))
S.lbl("RF_ANT_SMA", (86.36, Y), "R")
S.gnd(S.stub("J1", 2))

for ref, point in (("C401", node_in), ("C402", node_out)):
    top = S.wire(point, (point[0], Y + 5.08))
    S.gnd(S.two("C", ref, "DNP", top, DOWN, fp=RF0603, dnp=True,
                Note="C0G, value from the module maker's low-pass filter for the licensed band"))
    S.junction(point)

S.note("Pi low-pass filter footprint. The SA818S maker recommends a low-pass filter at the antenna pin;\n"
       "its values depend on the band (VHF or UHF), which is fixed only after the frequency is licensed.\n"
       "Until then: L401 = 0 ohm link, C401 and C402 not fitted. No other matching parts are added.", 45.72, 45.72)
S.note("RF_ANT and RF_ANT_SMA: 50 ohm microstrip on layer 1 over the layer 2 ground plane,\n"
       "0.36 mm wide on JLC04161H-7628 (calculated 0.367 mm, fabricator figure 0.359 mm), under 15 mm long,\n"
       "ground stitching vias along both sides. Order as an impedance-controlled net.", 45.72, 60.96)
S.note("No test pad on this line. RF power, harmonics and frequency are measured at J1\n"
       "into a 50 ohm dummy load rated 2 W or more. No antenna before the licence is in hand.", 45.72, 121.92)
result = S.finalize()
