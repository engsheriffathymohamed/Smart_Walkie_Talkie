> Historical review. See the [current project status](../README.md) before using these findings.

# Smart Walkie Talkie — JLC04161H-7628 | Final local DRC / DFM

**DRC pass; fabrication HOLD.** KiCad 10.0.8, 2026-12-17T15:36:47. Board and project not edited. This is a bare-board dimensional review, not fabricator CAM approval.

Board: `Smart_Walkie_Talkie-routed.kicad_pcb`
SHA-256: `d85bbc1b34cfe1312e42f7acda59561dd159df588775edca271b38cf2685a12d`
Native report: `reports/JLC04161H-7628-Final-DRC.json`

KiCad zone refill in memory, all severities and all track errors. Zero active errors, zero active warnings, zero unconnected items, no ignored check categories. One existing exclusion: U4 SMD footprint includes four intentional plated thermal holes on pad 11. Do not interpret this exclusion as approval of via treatment. All three saved copper pours were populated. KiCad's native outline routine returned one closed outline, including footprint edges. KiCad connectivity and outline results supersede non-native estimates that simplify custom pads or omit footprint edges. No schematic parity, assembly, final CAM plots, TDR or physical testing in this pass.

## Release gates

1. **MK1.2:** ordinary via with 0.30 mm bore centered at (172.000, 79.500) in a 1.00 mm front pad with paste and mask openings. Confirm IPC-4761 Type VII filled/capped processing with JLCPCB or change the escape. The existing request specifies 12 U1.41 and 4 U4.11 bores only. If MK1 stays, identify 17 locations in total for CAM review, not all 0.30 mm drills. Ordinary tenting is not sufficient evidence of a closed, planar pad. Confirm the 0.15 mm thermal annular ring and cap planarity.
2. **Same-net gaps:** simplify or reroute the following B.Cu pairs or obtain written CAM acceptance against the 0.250 mm published same-net spacing. These are etch risks, not inter-net shorts. Values below are nearest separations of individual buffered segments, not a simulation of the full etched copper union.
   - MCU_3V3: approx. 0.023 mm between (161.00,98.00)–(161.00,101.00) and (160.40,96.40)–(160.49,101.80).
   - /ESP_BOOT: approx. 0.188 mm between (137.35,110.02)–(136.55,110.82) and (137.99,110.00)–(136.74,111.25).
3. **Land patterns:** U3 pins 1–16 and U4 pins 1–10 are 0.24 by 0.60 mm. Ask JLCPCB to approve the short side versus its generic 0.25 by 0.25 mm guidance; do not widen without package review. U2 pad 19 remains unnetted; confirm the exact NiceRF variant and host pattern with the vendor.
4. **Silkscreen:** 213 graphics across 113 footprints lie within 0.15 mm of nominal mask openings; nearest approx. 0.100 mm. 492 graphics use 0.12 mm strokes. Of 47 text items, 44 fall below 1 mm height and 18 below 0.15 mm stroke using the previous review targets. Check pin-1 and polarity marks, fit-check wording and clipping or approve cosmetic losses.
5. **Order integrity:** the existing Rev 03 order notes cite an earlier PCB checksum. Refresh the approved order package after corrections and rerun DRC, DFM and parity before fabrication. Confirm the requested NP-155F availability, black mask process, ENIG, via-in-pad scope, final impedance, coupon and TDR requirements. No production files generated.

## Current geometry, mm unless noted

KiCad native pad contours, board outline, stored fill polygons, 518 pad records, 1,322 track segments and 278 ordinary vias. Nominal geometry only; polygon approximation affects the last few micrometres. Coordinates are absolute KiCad top view, Y increasing down. Openings assumed 1:1 per pad settings. Distinct mask openings merged before measuring webs. The custom microphone ring was checked against its nominal radius as well as its polygon. Parallel-track screening is not exhaustive CAM analysis.

| Check | Current board | Reference or finding |
|---|---:|---|
| Board size / nominal thickness | 55 by 105 / 1.60 | Single closed routed outline |
| Min track / different-net separation | 0.200 / 0.200 | 0.090 / 0.090 multilayer; 0.150 different-net SMD spacing |
| MK1.1 GND ring to RV1 wiper | 0.200 nominal | Prior conflict resolved; exactly project minimum; wiper X 169.925 |
| JP1.1 / JP2.3 nearest ordinary via bore to opening | 1.097 / 0.550 | Previous two overlaps resolved |
| Ordinary drill / land | 0.300 / 0.600 | 0.150 / 0.250 |
| Via-to-via / pad-bore spacing | 0.507 / 0.690 | 0.200 / 0.450 |
| Inner bore to different-net copper: via / component PTH | 0.351 / 0.450 | 0.200 / 0.300 |
| Component PTH ring / thermal ring | 0.200 / 0.150 | 0.200 recommended; 0.150 absolute |
| J2 plated slots | 0.60 wide, 1.20 or 1.70 long | Minimum 0.35; length at least twice width |
| Routed edge: plane / pad / track | approx. 0.298 / 0.500 / 1.030 | 0.200 minimum; plane nominally 0.300 |
| Mask web front / back | 0.250 / 0.200 | Black mask minimum 0.130 |

## Stack and controlled paths

Four copper layers. Outer 0.035 mm; inner 0.0152 mm. One 7628 ply each side at 0.2104 mm, Dk 4.4. Core 1.065 mm, Dk 4.6. Both masks 0.01524 mm above trace, Dk 3.8. White silk, black mask, ENIG. Physical layer entries agree with the named published stack; nominal board thickness is an order designation rather than a measured finished thickness.

L1 USB pair: 0.250 mm width, 0.200 mm edge gap over 28.99 mm parallel length. Full straight centerlines over saved L2 GND fill; short escapes have interruptions at transitions. L1 RF traces on both sides of L401 are 0.360 mm with centerlines over L2 ground. Geometry is consistent with order intent; not proof of 90 ohm differential USB or 50 ohm RF within ±10%. Confirm actual plated profile, laminate, solder mask and return geometry with fabricator.

References: [JLCPCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities) · [stackup](https://jlcpcb.com/impedance) · [four-layer processing](https://jlcpcb.com/features/4-layer-pcb).
