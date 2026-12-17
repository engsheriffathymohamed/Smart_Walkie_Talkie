> Historical review. See the [current project status](../README.md) before using these findings.

# Smart Walkie-Talkie | Rev 03 | JLCPCB design-for-manufacture review

**HOLD — resolve the MK1 clearance before fabrication.** 17 December 2026. Local design review, not a JLCPCB CAM approval. No upload or fabrication data release. Board unchanged.

Routed board SHA-256 (matches order notes): `eb7c58c7ec83ef881d6264a3b24189f9051412bf06fd7e008444b5301481b023`. Four-layer FR-4, 55 × 105 mm, 1.60 mm; 1 oz outer, 0.5 oz inner, routed edges. Requested stack JLC04161H-7628 / NP-155F per order notes, not a verified fabrication stack. Dimensions in mm. Coordinates are KiCad absolute, top view, Y down.

## Release decisions

1. **Reroute the volume wiper at MK1.** On F.Cu, MK1.1 GND ring is centered at (172.000, 79.500), outside radius 1.750. Its left edge and the right edge of the 0.250 wide wiper trace at X 170.125 both lie at X 170.250. Nominal clearance is zero. KiCad's faceted pad contour gave about 0.004, still below both the 0.100 pad-to-trace and 0.090 mask-to-neighbor trace requirements. This is a short risk, not a measured short. Route away to obtain at least the project's 0.200 clearance to the full ring, not merely its pad anchor. Check again if the microphone changes.
2. **Resolve three extra drills in openings.** A 0.30 via sits at the center of MK1.2 (172.000, 79.500) inside the paste-bearing pad. Treat as filled/capped or revise the microphone escape. A surrounding ground ring constrains routing. Two 0.30 GND vias at (154.400, 63.100) and (163.000, 63.100) enter the B.Cu jumper mask openings JP1.1 and JP2.3 by 0.100. Move these clear or obtain an approved closure process. Tenting settings alone are not a guarantee in an opening. Only 12 U1 and 4 U4 holes were specified for fill. Reconcile the CAM fill map after changing this scope.
3. **Remove narrow same-net channels or get CAM acceptance.** JLCPCB lists 0.250 same-net spacing. B.Cu MCU_3V3 has a narrow taper near X 160.72 between Y 98.20 and 100.86, approximately 0.026–0.070 in the sampled open region. B.Cu /ESP_BOOT near (137.17,110.51) has about 0.188. These are etching concerns, not inter-net shorts. Simplify redundant routes or separate the branches. See locations below.
4. **Confirm narrow IC lands.** U3 pins 1–16 and U4 pins 1–10 have 0.24 × 0.60 lands. The short dimension is below JLCPCB's generic 0.25 × 0.25 SMD pad entry. Request written acceptance of the rectangular TI lands before changing them. This is not evidence the packages are wrong.
5. **Revise legend or accept clipping/legibility risk.** 44 of 47 visible text items below 1.0 high; 18 have strokes below 0.15. 492 graphical primitives have 0.12 strokes. 213 graphical items across 113 footprints are within 0.15 of mask openings (closest about 0.100). Text alone clears by at least 0.320. Protect polarity/pin-1 marks and essential labels first. Review the U2 FIT ONLY and REV 1.0B FIT CHECK wording before production. Legend issues are not electrical shorts.

![Drill and copper findings](Rev03-JLCPCB-Details.png)

## Checks that passed the dimensional screen

| Feature | Observed | Published reference |
|---|---:|---:|
| Track width / different-net track spacing | 0.200 / 0.200 | 0.090 / 0.090 multilayer |
| Different-net SMD separation | 0.200 | 0.150 |
| Ordinary via drill / land | 0.300 / 0.600 | 0.150 / 0.250 |
| Minimum bore separation, vias / pad holes | 0.507 / 0.805 | 0.200 / 0.450 |
| Inner-layer via bore to other copper | 0.351 | 0.200 |
| Inner-layer component PTH bore to other copper | 0.451 | 0.300 |
| Via drill to different-net track | 0.350 | 0.200 |
| Min. component PTH ring including J2 slots | 0.200 | 0.150 absolute, 0.200 recommended |
| U1/U4 thermal ring if classed as PTH | 0.150 | 0.150 absolute, no extra margin |
| NPTH minimum drill | 0.650 | 0.500 |
| J2 plated slots | 0.60 wide; lengths 1.20 and 1.70 | 0.35 multilayer, length at least twice width |
| Routed edge to copper, including fills | approx. 0.30 | 0.20 |
| Distinct solder-mask webs | 0.200 | 0.100 standard colors, 0.130 black/white |

Four pairs of same-net USB-C pad numbers at J2 intentionally share identical openings and were treated as one opening each. No claim of blanket copper clearance compliance: see MK1. KiCad confirms one closed outline including the 10.4 mm segment supplied by RV1. Recheck the outline if that footprint changes.

## Verification and remaining approvals

KiCad 10.0.8 DRC with zone refill in memory, all severities and all track errors: zero active errors, zero active warnings, zero opens; one existing U4 classification exclusion. [KiCad DRC](Rev03-JLCPCB-DRC.json). Independent checks used native KiCad pad and legend polygons, segments, 278 vias, 16 thermal holes, 16 other PTH including four slots, six NPTH, and saved zone fill contours. Mask review assumes the board's nominal 1:1 openings. Geometric distances are nominal and rounded. Near-parallel same-net scan used 0.05 or finer sampling in overlaps at least 0.10 long, excluding joined copper; not a full etch simulation. No final Gerber, drill, stencil, assembly or vendor CAM review performed.

Keep U2 pad 19 and the host pattern on hold for NiceRF. Confirm with JLCPCB the stack/material, impedance limits and precision testing, filled/capped hole map, planarization and cap thickness. Do not infer impedance or manufacturing approval from DRC. After changes refill zones, recheck schematic parity, rerun DRC/DFM, refresh checksum and verify final plotted outputs before release.

## Locations

Near-parallel same-net tracks, sampled gap range in mm:

- B.Cu MCU_3V3 (161.0, 98.0)->(161.0, 101.0) and B.Cu MCU_3V3 (160.4, 96.4)->(160.49, 101.8): 0.0257 to 0.0700.

- B.Cu /ESP_BOOT (137.35, 110.02)->(136.55, 110.82) and B.Cu /ESP_BOOT (137.99, 110.0)->(136.74, 111.25): 0.1884 to 0.1884.

Footprints with graphics near mask openings: C1105, C1201, C1202, C201, C203, C303, C304, C305, C306, C502, C504, C505, C506, C507, C508, C509, C510, C511, C512, C602, C603, C604, C605, C606, C607, C608, C609, C701, C702, C703, C704, C705, C801, C902, C903, J1, R1001, R1002, R1003, R1004, R1005, R1006, R1007, R1008, R1010, R1011, R1102, R1201, R1202, R1203, R1301, R1302, R1303, R1304, R1305, R1306, R201, R202, R301, R302, R303, R304, R305, R306, R307, R308, R310, R312, R501, R502, R503, R504, R505, R506, R507, R508, R509, R510, R601, R602, R701, R702, R703, R704, R705, R706, R801, R802, R901, R902, R903, R904, R905, R906, RV2, TP1, TP10, TP11, TP12, TP13, TP14, TP15, TP16, TP17, TP18, TP2, TP3, TP4, TP5, TP6, TP7, TP8, TP9.

Text below 1.0 mm, by side, height and stroke:

- B, height 0.8, stroke 0.13: TXD, RXD, EN, 5V, RF, BOOT, BAT, AUD, PTT, SYS, GND, PD, 3V3, GND, MIC, AF, SDA, SCL.

- B, height 0.85, stroke 0.15: SPK, TX LOCK, PORTABLE RADIO COMMUNICATION SYSTEM, HARDWARE V1.0B, UART, BOOT, RST, +, T, -, 1S PACK.

- F, height 0.85, stroke 0.15: U2  /  FIT ONLY, CH -, PWR, MENU, USB-C, RX, TX, VOL, CHG, LOW, CH +, USB, PTT, MIC.

- F, height 0.9, stroke 0.15: REV 1.0B   /   FIT CHECK.

## Sources

- [JLCPCB capabilities: drills, copper, mask, legend and outline](https://jlcpcb.com/capabilities/pcb-capabilities)
- [Four-layer options](https://jlcpcb.com/features/4-layer-pcb)
- [Via covering and selective filling](https://jlcpcb.com/help/article/pcb-via-covering)
