# SF-Talkie V1.0 · Phase 6 · all six original CAD warnings resolved

**Integrated front-panel revision · Sherif Fathy · 29 December 2026**

**Current scope:** [seven-sheet schematic](../KiCad/SF_Talkie.kicad_sch), [front-panel PCB](../KiCad/SF_Talkie.kicad_pcb) and [engineering guide](../READ_ME_FIRST.md). The pinned [original review revision](https://github.com/engsheriffathymohamed/Smart_Walkie_Talkie/commit/85fa694a91148c6ded26cf0192d60a7cb227426a) is historical.

> **Prototype hold.** The power labels, SW1, U1 and J1 now pass the configured KiCad checks. No rules or exclusions changed. The footprints are engineering proposals, not qualified production parts. U1 and J1 require process approval and the case still needs a fit check.

## Decision register

Risk is an engineering assessment, not KiCad's severity. The three ERC entries were warnings in the original revision and no longer appear in the current report. The IDs below are local to this review.

| ID | Item | Status / risk | Finding | Next decision |
|---|---|---|---|---|
| ERC-01 | GND | Closed | 27 local names replaced by power symbols | Keep one common return. |
| ERC-02 | +3V3 | Closed | 3 local names replaced by power symbols | J4, J5 and TP2 verified. |
| ERC-03 | +4V | Closed | 2 local names replaced by power symbols | U2 and TP10 verified. |
| DRC-01 | U1 | CAD closed, DFM open | Segmented solder mask, reduced paste and edge-safe artwork | Approve hole treatment, mask registration, stencil and first article. |
| DRC-02 | SW1 | Closed | Local footprint; three residual off-board strokes removed | Confirm physical actuator travel in the enclosure. |
| DRC-03 | J1 | CAD closed, DFM open | Project footprint, relieved ground corners and corrected edge datum | Approve tolerances and stencil, then check enclosure, mating and USB in both orientations. |

## What was checked

| Check | Result at the reviewed revision |
|---|---|
| [Electrical rules](ERC.json) | 7 sheets, 0 errors, 0 warnings |
| [PCB design rules](DRC.json) | 0 errors, 0 warnings; the J1 library mismatch is cleared |
| Unconnected PCB items / schematic parity discrepancies | 0 / 0 |
| Schematic netlist vs. PCB | 104 nets, 429 distinct reference/pin assignments, 157 components; no mismatch |
| Silkscreen findings | No KiCad silkscreen violations. The front Gerber has no remaining U1 or SW1 strokes beyond the right edge. |

KiCad 10.0.8 saved seven refilled zones. A second run on the published files checked all sheets, the PCB, the project footprint library and schematic parity. The exported netlist has the same pin groups as Phase 3; only the J1 footprint assignment changed. Ignored checks are listed below.

## ERC-01 to ERC-03 · Closed in Phase 1

Local labels have sheet scope. Power symbols normally name global nets. The three warnings were grouped by rail. All 32 conflicting labels were replaced before the hierarchy conversion; the two power flags and electrical connectivity were preserved. The current sheet set uses 89 GND, 23 +3V3 and 8 +4V power symbols. The table and marker coordinates below describe the **original single-sheet** [ERC report](https://github.com/engsheriffathymohamed/Smart_Walkie_Talkie/blob/85fa694a91148c6ded26cf0192d60a7cb227426a/SF-Talkie/Validation/ERC.json), not open issues on today's pages.

| Rail | Local labels | Global power symbols | Unique schematic pins | Unique PCB pins | Differences |
|---|---:|---:|---:|---:|---:|
| GND | 27 | 62 | 112 | 112 | 0 |
| +3V3 | 3 | 20 | 31 | 31 | 0 |
| +4V | 2 | 6 | 17 | 17 | 0 |

Pin counts use distinct **reference + pin number** pairs. Multiple physical pads or thermal holes with the same number count once. The symbol counts exclude power flags.

### Historical markers before the split

Coordinates are in millimetres on the previous A1 schematic. Use the connected pin to locate the corresponding circuit on the new A3 sheets.

| ID | Example global symbol (X, Y) | Local label (X, Y) | Attached pin |
|---|---|---|---|
| ERC-01 | `#PWR030` (40.64, 99.06) | GND (267.97, 83.82) | R6.2 |
| ERC-02 | `#PWR058` (449.58, 316.23) | +3V3 (594.36, 261.62) | J5.6 |
| ERC-03 | `#PWR001` (565.15, 60.96) | +4V (320.04, 500.38) | TP10.1 |

### All local-label endpoints

| Rail | Function | Pins to review |
|---|---|---|
| GND | Charger and programming resistors | U3.4, U3.6, R5.2, R6.2, R7.2 |
| GND | Converter configuration and gauge | U4.1, U4.15, U5.1, U5.15, U6.1, U6.6 |
| GND | USB-C pull-downs and battery return | R1.2, R2.2, J3.3 |
| GND | Power and pushbuttons | SW1.1, SW2.2, SW3.2, SW4.2, SW5.2, SW6.2, SW7.2 |
| GND | Display, volume and audio | J4.1, J5.1, J5.4, C47.2, R43.1, J7.2 |
| +3V3 | OLED supply, knob position supply and test point | J4.2, J5.6, TP2.1 |
| +4V | Radio VBAT and test point | U2.8, TP10.1 |

**Electrical cross-check:** U5.7 and U5.8 feed the same +3V3 net as U1.2. U4.7 and U4.8 feed the +4V net shared by U2.8 and U7.6. Ground includes U1.41, U2.9, U2.10 and the USB shield. The two positive supplies remain separate. Do not ground either BTL speaker lead.

**Verification:** the regulator and logic supplies remain separate. The hierarchy introduced sheet prefixes on 41 local nets and new footprint-to-symbol paths. The electrical pin groups, footprints and PCB geometry were preserved. No ERC rule was disabled.

## Latest board and CAM findings

| Item | Measurement | Required follow-up |
|---|---|---|
| J1 · USB-C | Board bottom and J1 edge guide both at Y = 110.000 mm. Front slots at Y = 107.400 mm. | Confirm plug seating and shell support with the finished case; the former 1.075 mm projection is removed. |
| U1 · ground pad | The annular ring is 0.175 mm. Filling and capping are not specified as enabled in board setup. | Obtain explicit via treatment and stencil acceptance. A drill file or tenting preference does not establish filling. |
| U1 · legend | Phase 3 removed the off-board line at X 61.15 mm. Pin 1 and the four-layer keepout remain unchanged. | Verify case and battery clearances. |
| SW1 · actuator | Phase 2 removed three front legend strokes at X = 55.52–55.73 mm. The actuator outline still extends approximately 0.65 mm beyond the edge. | Check the actual actuator in the case. No change to the component body or outline. |

## DRC · Board versus library

The comparisons below use the installed KiCad libraries and footprint-local coordinates after accounting for placement and rotation. PCB locations are from the upper left, in millimetres. A mismatch records a difference, not necessarily an error in the board. **Do not bulk-refresh these footprints from the stock libraries.** SW1, U1 and J1 use the project library.

### DRC-01 · U1 — ESP32-S3-WROOM-1-N8

**KiCad mismatch resolved; fabrication and assembly process NOT signed off.** [Project footprint](../KiCad/SF_Talkie.pretty/ESP32_S3_WROOM_1_025.kicad_mod) `SF_Talkie:ESP32_S3_WROOM_1_025`, [sheet 04](../KiCad/04_Controller.kicad_sch). Top side, X 48.25 mm, Y 81 mm, rotation −90°. MPN unchanged. This is not a vendor-approved pattern or a claim of improved operating temperature.

![U1 ground pad, overlay derived from CAM and coordinates for 12 plated holes](U1_Thermal_CAM.png)

| Feature | Phase 2 PCB | Phase 3 PCB |
|---|---|---|
| Edge contacts, pins 1–40 | 1.50 × 0.90 mm, 1.27 mm pitch | Unchanged; all 40 pad records compared |
| GND pin 41 | Continuous 3.90 mm square copper | Same ground spreader and net |
| Thermal holes | Twelve plated Ø0.25 mm, Ø0.60 mm lands | Same X/Y and drill size, between windows, with no dedicated mask openings |
| Front mask | Large opening over pad and holes | Nine 0.90 mm square openings on 1.40 mm pitch, spanning 3.70 mm |
| Front paste | Nine 0.90 mm squares | Nine centered 0.80 mm squares, inset 0.05 mm per side |
| Legend | One remaining stroke beyond the right edge | Removed. Pin 1 triangle retained. |

**Design intent.** [Espressif v1.8, pp. 10–12, 41–42 and 45](../References/ESP32-S3-WROOM-1.pdf#page=45) identifies pin 41 as ground. Figure 11-1 shows nine copper islands and twelve interstitial holes. We chose continuous ground copper with mask-defined solder sites on that pattern, **not** nine isolated copper islands. This keeps the existing heat-spreading copper and ground connections while placing a nominal mask dam between solder sites and holes. The mask-defined method and paste reduction are project engineering choices, not specified by Espressif. Its p. 41 notes that soldering the EPAD is optional and too much paste can lift the module.

**Nominal geometry, not tolerance guarantees:** the hole annular ring is 0.175 mm. Nearest hole-edge to exposed opening is 0.125 mm; nearest hole-edge to stencil opening is 0.175 mm. The mask web between adjacent openings is 0.50 mm. RF ground and switching loops were not rerouted.

- Exposed solderable area: 7.29 mm². Stencil opening area: 5.76 mm², down 21.0% from Phase 2. At equal stencil thickness, actual transferred paste volume still depends on release, printing and process.
- Paste is 79.0% of the **new exposed area**, or 37.9% of the **unchanged 15.21 mm² copper area**. The former 47.9% used copper as the denominator. Do not compare 79.0% directly to 47.9%.
- The antenna keepout still covers all four copper layers at X 55–76 and Y 57–105 mm. The nominal antenna overhang is 6 mm beyond the right edge. Check 15 mm clearance from surrounding hardware in the housing per the [Espressif layout guide, PDF p. 33](../References/ESP32-S3-guidelines.pdf#page=33).

**Send the [hole map](U1_Thermal_CAM.png) with the [CAM review package](../Fabrication-Review/SF_Talkie_Gerber_Excellon.zip).** Request a quote and written confirmation for selective epoxy filling, planarization and copper capping of these 12 positions, or a qualified alternative with equivalent control of solder loss. The files use 0.25 mm **plated component drills** at U1, not routed vias. Other board vias share the diameter. Identify by coordinates, not by drill size alone. The mask files request no openings on these bores; this does not prove tenting or filling. The board-wide filling and capping defaults were deliberately not changed. See [JLCPCB via treatments](https://jlcpcb.com/blog/five-via-finishes).

**Hold before tooling:** confirm drill registration and mask tolerances against the 0.125 mm nominal gap; qualify the stencil thickness, 0.80 mm aperture choice, solder volume and cap planarity. Plan assembly so U1 sees one reflow only per [Espressif p. 47](../References/ESP32-S3-WROOM-1.pdf#page=47). Inspect first articles for lift, all perimeter joints, EPAD voids and solder loss; use X-ray where appropriate. Check heat rise and RF performance in the housing.

**Verified digitally:** DRC with zone refill and parity; unchanged 104 nets and 429 assigned pin IDs. The updated mask, paste and silkscreen were checked in the exported Gerbers. All four copper plots, both drill outputs, board profile and all other layer plots matched Phase 2 after removing date metadata. All 129 SMD placements are the same except U1's package name. Verify the assembler's pad-centre convention for the offset U1 origin before ordering.

### DRC-02 · SW1 — C&K / Littelfuse PCM12SMTR

**Closed in Phase 2.** Front, (52.50, 48.90) mm, 90°. [SF_Talkie:PCM12SMTR_Edge](../KiCad/SF_Talkie.pretty/PCM12SMTR_Edge.kicad_mod) is assigned to both sheet 02 and the PCB. Based on KiCad `Button_Switch_SMD:SW_SPDT_PCM12`; no stock library was modified.

The earlier board omitted two actuator strokes. Phase 2 removed the other three outside the PCB, leaving five front silkscreen strokes. Front Gerber inspection confirms the furthest stroke centre is X = 54.23 mm. The printed edge is X = 54.29 mm with the 0.12 mm line width, leaving 0.71 mm to the 55 mm board edge. The three contacts, four mechanical solder lands and two 0.90 mm locating holes match the stock footprint. All 10 F.Fab lines, 8 courtyard lines, model, rotation, tracks and vias are unchanged.

| Contact | Net | Effect |
|---|---|---|
| 1 | GND | Position 1 joins 1–2 and pulls RUN low. |
| 2 | RUN | Common; connects to R12.1, U4.14 and U5.14. |
| 3 | SYS | Position 2 joins 2–3 and enables both regulators. |

The [PCM series datasheet, pp. 1–2](../References/PCM12.pdf#page=2) gives a 0.3 A rating at 6 V DC and the SPDT contact diagram. This switch controls the regulator enables, not the full transmitter supply current. **OFF does not isolate the cell or charger.** Check enclosure travel, access and orientation with the actual switch before assembly. The footprint warning is closed, not a claim of enclosure fit.

### DRC-03 · J1 — GCT USB4105-GF-A

**Phase 4 · CAD resolved; assembly qualification pending.** [Local footprint](../KiCad/SF_Talkie.pretty/USB4105_GF_A_Rev1.kicad_mod) · [sheet 02](../KiCad/02_Supply.kicad_sch) · [GCT USB4105, B4, sheet 1](../References/USB4105dwg.pdf#page=1) · [CAM for review](../Fabrication-Review/SF_Talkie_Gerber_Excellon.zip).

The local derivative of KiCad's `Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal` retains the 16 contact numbers, 12 distinct SMD lands, mechanical pads, edge guide and 3D link. The two paired ground lands have one mirrored, locator-facing 0.27 mm chamfer each. This is a **project deviation** from GCT's rectangular artwork, not an approved vendor land pattern. The three other corners retain a 0.15 mm radius. Keep the library under revision control.

| Feature | Phase 3 | Phase 4 |
|---|---:|---:|
| Body centre, mm; front, 0° | 27.500, 107.400 | 27.500, 106.325 |
| Front slot centre to PCB edge | 1.525 mm | 2.600 mm |
| PCB edge guide Y | 111.075 mm | 110.000 mm |
| A1/B12 and B1/A12 land envelope | 0.60 × 1.10 mm | 0.60 × 1.15 mm |
| Ground land centre Y | 103.695 mm | 102.645 mm |
| Nearest nominal pad-to-locator edge | 0.2431 mm | 0.2481 mm |

**CAM verification.** Front view, X right and Y down from the upper left. The bottom edge is Y 110.000. The front and rear slot centres are at X 23.18 and 31.82, Y 107.40 and 103.22 respectively. The plated slots are 0.60 × 1.40 front and 0.60 × 1.70 rear, with 1.00 × 1.80 and 1.00 × 2.10 lands. The two non-plated Ø0.65 locators are at (24.61, 103.72) and (30.39, 103.72). Excellon uses negative Y. Confirm the standard 0.95 mm stake option with the assembler. The shell slots carry front paste openings inherited from the KiCad source: confirm the stencil and soldering method, not just the outlines.

The front copper, mask and paste files contain matching mirrored aperture polygons at (24.30, 102.645) and (30.70, 102.645). Each polygon measures about 0.638 mm². Duplicate pad IDs produce coincident flashes, not extra stencil thickness. The nearest point to the left locator is the end of the chamfer at (24.33, 103.22). Subtract the hole radius from the distance to the locator centre:

$$
g = \sqrt{0.28^2 + 0.50^2} - 0.325 = 0.24806\ \mathrm{mm}.
$$

The nominal margin over the project 0.200 mm rule is 0.048 mm, **not** a worst-case guarantee. A rounded-rectangle-only approximation that drops the chamfer reports 0.1944 mm; native KiCad and the actual aperture polygons include the relief. GCT specifies ±0.05 mm PCB-layout tolerance. Confirm hole registration, copper etch, mask, stencil, tail coverage and solder fillets as a tolerance stack. [JLCPCB capabilities](https://jlcpcb.com/capabilities/) distinguish the 0.20 mm NPTH-to-track guide from pad-hole-to-hole spacing; ask for the actual NPTH-to-SMD-land limit and written approval of this artwork.

**Local routing.** J1 moved inward by 1.075 mm. D1 moved to (27.5, 99.4); R1 and R2 to (21.1, 100.2) and (33.9, 100.2). No other component centres changed. J1 now has a visible reference; C1, C2 and nearby legends were repositioned. The two separate 5.1 kΩ pull-downs remain; no PD or automatic current detection was added. The D1 pin map matches [ST USBLC6-2, p. 1](../References/USBLC6.pdf#page=1): 1/6 DM, 3/4 DP, 2 GND, 5 VBUS. Unchanged SOT-23-6 lands are 0.60 × 1.325 mm at 2.275 mm row spacing, not the exact 0.60 × 1.20 and 2.30 mm in Fig. 19, p. 13. Check paste and soldering. D1.5 to C2.1 is about 6.93 mm by copper, through two vias. Verify suppression at the connector on hardware.

| Track centreline from J1 to resistor pad 2 | D+ to R4 | D− to R3 | Difference |
|---|---:|---:|---:|
| A6 / A7 | 41.53 mm | 46.11 mm | 4.58 mm |
| B6 / B7 | 40.67 mm | 43.45 mm | 2.77 mm |

Lengths sum the connected segment centrelines, including runs through D1 pads, not pad-edge shortcuts. The longest skew corresponds to roughly 27 ps at 6 ps/mm versus an 83 ns full-speed bit at 12 Mbit/s. Both lines are 0.25 mm on F.Cu, without data vias. Both projected centrelines lie inside the In1 ground-zone polygon in the Gerber. The 38 opposite-side USB pour projections are not In1 trace slots. This is not an impedance or signal-integrity test; qualify 90 Ω differential, connector branches, ESD and both plug orientations.

**USB power path.** The 0.55 mm J1 connections and 0.65 mm backside link are unchanged. See [Phase 5](#phase-5--charger-input) for the updated feed to U3.

| Connector contacts | PCB nets checked |
|---|---|
| A1, A12, B1, B12 and shield | GND |
| A4, A9, B4, B9 | VBUS |
| A5 / B5 | CC1 / CC2, independent pull-downs |
| A6, B6 / A7, B7 | DP / DM respectively |
| A8, B8 | Separate intentional no-connects |

**Acceptance:** inspect connector seating, shell anchors, both outer ground joints and mask registration. Test charging, programming, recovery and retention with both plug orientations in the case. Pin mapping alone does not certify USB compliance.

## Phase 5 — Charger input

**Routing change only.** Replaced all twelve 0.31 mm VBUS segments with seven 0.65 mm segments between the transition at (18.795, 96.3375) and the side of U3 pin 13. Verified the apertures and endpoints in the front and rear copper Gerbers: 13.707 mm on the front and 0.420 mm on the back. The last segment overlaps the existing input pad, not its adjacent TIMER pad. The charger-side via moved from (12.335, 87.0725) to (12.210, 86.900) mm. The 0.55 mm via diameter and 0.25 mm drill are unchanged. Coordinates are front view, Y down. Use the copper and plated drill data from the same [review package](../Fabrication-Review/SF_Talkie_Gerber_Excellon.zip).

| Check | Phase 4 | Phase 5 |
|---|---:|---:|
| Charger-side series trace width | 0.31 mm | 0.65 mm |
| Minimum series trace from J1 to U3 | 0.31 mm | 0.55 mm at J1 |
| Estimated A4 / A9 to U3.13 resistance | 31.7 / 35.3 mΩ | 21.8 / 25.4 mΩ |
| Estimated A4 / A9 drop at 1.158 A | 36.7 / 40.9 mV | 25.2 / 29.4 mV |
| Estimated rise of the replaced trace at 1.158 A | 13.3 °C | 3.9 °C |

Resistance estimates include three via transitions per path; they exclude the cable, contacts and ground return. Each drop assumes one leg supplies the load. The narrower C7, D1 and indicator branches do not feed the full charger current. No other net's tracks or vias changed. All component positions, pads, assignments, USB data lines, outline and rules were preserved. All seven zones were refilled. KiCad 10.0.8 found no ERC or DRC errors or warnings, no opens and no parity differences. Drill comparison found only the one moved via. Mask, paste and silkscreen artwork did not change.

**Engineering screen, not a measured rating.** [TI BQ24074, pp. 12–13, 21 and 40](../References/BQ24074.pdf#page=12) separates input limiting from battery charge current. With R6 at its low 1% tolerance, the programmed upper input estimate is \(1720/(1500\times0.99)=1.158\,\mathrm{A}\). For 35 µm outer copper, the legacy IPC-2221 approximation \(I=0.048\,\Delta T^{0.44} A^{0.725}\), with area in square mils, gives about 1.75 A for 0.65 mm and 1.55 A for 0.55 mm at 10 °C rise. A 0.25 mm barrel with assumed 20 µm plating screens at roughly 1.34 A by equivalent area; the trace formula is not a validated via thermal model. Confirm finished copper thickness and barrel plating. Do not infer USB or thermal certification.

**Before high-current operation:** retain USB100 until the dedicated source and full path are qualified. Use a current-limited fixture and cell emulator. Check J1-to-U3 voltage drop, case temperature, both SYS output escapes and via heating under sustained combined system and charge load. The firmware setting and battery path are unchanged. Phase 6 widened the SYS connections. The assembly STEP still lacks U3 and U6 models.

## Phase 6 — U3 SYS outputs

Both BQ24074 OUT pins now reach their original SYS vias on 0.65 mm rear copper. The 0.20 mm traces were removed. The two runs are offset toward one another by 0.11 mm each to preserve clearance to pad 9 (CHG) and pad 12 (ILIM). They intentionally merge on the same net under the mask. Separate solder-mask and paste openings remain at each pad.

| U3 output | Existing via centre, mm | Track width | Routed centreline length |
|---|---|---:|---:|
| 10 | (11.2625, 88.7500) | 0.65 mm | 0.846 mm |
| 11 | (11.1025, 88.2500) | 0.65 mm | 1.006 mm |

**Geometry and CAM.** The straight portions overlap by 0.37 mm, giving a 0.93 mm common span. Nominal clearance to the neighbouring CHG and ILIM pads is 0.16 mm versus the 0.15 mm project rule. Four 0.65 mm strokes were verified in the rear copper Gerber. The opposite copper, planes, drills, mask, paste, outline and legends did not change. Both Ø0.25 mm vias still join the In2 SYS plane. All other tracks, 412 vias, 157 component placements, footprints and the Phase 5 VBUS feed were preserved. Schematic and assembly assignments are unchanged.

**Checks and limits.** KiCad 10.0.8 refilled all seven zones. The saved board has zero DRC findings, opens or parity differences. ERC found no issues on the seven sheets. The Phase 5 empirical screen for a single 0.65 mm outer conductor applies only as a sizing reference here. Do not add two independent current ratings: the copper overlaps, and SYS may also be fed by the battery. Confirm via plating, current sharing, heating and voltage drop under the maximum intended SYS load at low cell voltage, as well as while charging. No battery path, charger setting or firmware changes were made.

## Remaining DRC action plan

**Status: Phase 6 CAD complete; process approval, enclosure checks and bench qualification remain open.** No rules were relaxed and no new exclusions were added.

### Phase 3 — U1 thermal pad and antenna

- [x] Preserve the 40 perimeter pads, GND pad 41, all twelve thermal drills and the four-layer antenna keepout.
- [x] Add the local U1 footprint with segmented mask, reduced paste and no overhanging legend. Assign it on sheet 04 and the PCB. Verify the Gerbers, drills and KiCad checks.
- [ ] Obtain written fabricator and assembler acceptance of the selective fill/cap, registration, stencil and reflow plan. Use the [marked hole map](U1_Thermal_CAM.png).
- [ ] Check solder joints, temperature and enclosure clearance on a physical sample. No measured results are claimed.

### Phase 4 — J1 USB-C land pattern and placement

- [x] **Mechanical datum in CAD.** Checked the dimension chain against the GCT sheet and the plated-slot and profile exports. Physical connector and case fit are not established.
- [x] **Assign and check.** J1 uses the same project definition on sheet 02 and the PCB. Native ERC, refill, DRC, parity, before/after net sets, copper, mask, stencil, drills and placement data were checked.
- [ ] **Process approval.** Obtain acceptance for the relieved ground lands, minimum gaps, locating holes and plated slots. Inspect paste on the four shell slots, stake solder fill and the ground fillets. Confirm impedance and ESD performance on the finished stack.
- [ ] **Test the assembled connector.** Inspect the anchor and ground joints; verify charging, USB programming and recovery in both cable orientations. Document retention and insertion/removal results with the enclosure fitted.

### Acceptance after each phase

| Check | Phase 2 verified | Phase 3 CAD verified | Phase 4 CAD verified |
|---|---|---|---|
| ERC errors / warnings | 0 / 0 | 0 / 0 | 0 / 0 |
| DRC errors / warnings | 0 / 2 (U1, J1) | 0 / 1 (J1) | 0 / 0 |
| Opens / schematic parity differences | 0 / 0 | 0 / 0 | 0 / 0 |
| Electrical connectivity | 104 nets, 429 pin assignments | Same pin sets | Same pin sets |

For each phase, retain the approved drawing or written process decision, CAD diff, new check reports and CAM review. Keep project rules and warning exclusions unchanged. Record physical fit and bench results separately; do not close them on the basis of a clean DRC.

## Closure checklist

- [x] **Schematic:** all 32 local power labels replaced. Seven-sheet netlist and board parity checked. No ERC warnings or errors remain.
- [x] **SW1:** edge footprint assigned, all 104 nets and 429 pin IDs preserved. ERC, DRC, schematic parity and the exported switch legend rechecked. No other component assignment changed.
- [ ] **Manufacturing:** obtain fabricator/assembler acceptance of U1 and J1, including stencil and hole tolerances. Check SW1 travel in the enclosure. If a change is required, repeat the appropriate clearance and routing reviews.
- [x] **U1 library:** footprint assigned and artwork verified. This closes only the library warning.
- [x] **J1 library:** the local definition and instance agree; positioning, signal pairs, grounds, locators and shell features were reviewed. No positional correction has been applied to the native placement export.
- [x] **After board changes:** refreshed ERC, DRC, schematic parity, CAM, BOM, SMD positions, STEP, renders and the schematic PDF. Zero errors, warnings, opens or parity differences under the same configured checks. STEP lacks the U3 and U6 models; check the physical clearance of both parts separately.
- [ ] **Prototype:** record the actual parts, hardware revision, photos, measurements and test conditions before marking mechanical or electrical items passed.

### Independent release holds

Clearing all six warnings cannot release the product. The [project review and bench procedure](../READ_ME_FIRST.md) also requires:

- Verify the exact SA818S-U landing, orientation, logic levels, enclosure and antenna. Confirm R16's exact 96.0 kΩ MPN with Vishay or an authorized source. Confirm accessory dimensions and sourcing.
- Qualify the battery protection, reverse connection behavior, NTC, charging and USB limits. Check converter stability, heating, ripple and rail droop under low-cell and peak-load conditions. Use current-limited test equipment before connecting a cell.
- Build and test the ESP-IDF firmware. Confirm reset and held-PTT behavior, invalid-setting lockout, timeout and fault recovery. No authorized channel configuration is supplied.
- Verify the actual stackup, RF impedance, matching, harmonics, desense and audio performance. Keep TX inhibited until authorized. For authorized conducted tests, use a screened setup, appropriate attenuation and a low-VSWR 50 Ω load rated at least 5 W continuous across the test band. Confirm applicable equipment and frequency permissions before operation.

## Reproduce the saved-file checks

Use KiCad 10.0.8 with the project and stock libraries available. Run from the repository root in a clean checkout; choose new output names if they already exist. These commands do not save a refilled board. Inspect the JSON, not just the process exit status. Library versions can affect comparison results.

```sh
kicad-cli sch erc --format json --severity-all -o review-erc.json SF-Talkie/KiCad/SF_Talkie.kicad_sch
kicad-cli sch export netlist -o review.net SF-Talkie/KiCad/SF_Talkie.kicad_sch
kicad-cli pcb drc --format json --severity-all --refill-zones --all-track-errors --schematic-parity -o review-drc.json SF-Talkie/KiCad/SF_Talkie.kicad_pcb
```

Compare the netlist nodes with the board pad nets, grouping by net name and deduplicating repeated pin numbers. Compare the three embedded footprints with the assigned project versions in local coordinates. Check the USB ground flashes in front copper, mask and paste against the non-plated locator drill file, and U1 paste windows against the plated component drill file.

The saved reports also list checks configured as ignored. These are not additional findings or checks that passed:

- **ERC:** `single_global_label`, `four_way_junction`, `simulation_model_issue`, `footprint_filter`.
- **DRC:** `missing_courtyard`, `track_not_centered_on_via`, `tuning_profile_track_geometries`, `footprint_filters_mismatch`, `footprint_type_mismatch`.

### Pinned evidence · historical single-sheet baseline

The links below point to the exact inputs and reports at the reviewed commit, even if the main branch later changes. Checksums are of the Git blob contents, before checkout-specific line-ending conversion.

| Reviewed input | SHA-256 |
|---|---|
| [KiCad/SF_Talkie.kicad_sch](https://github.com/engsheriffathymohamed/Smart_Walkie_Talkie/blob/85fa694a91148c6ded26cf0192d60a7cb227426a/SF-Talkie/KiCad/SF_Talkie.kicad_sch) | `7b98f5ed34228c1ce7b121568c0275b2f7c3fc7556a6ab1da8f5d2f070e05674` |
| [KiCad/SF_Talkie.kicad_pcb](https://github.com/engsheriffathymohamed/Smart_Walkie_Talkie/blob/85fa694a91148c6ded26cf0192d60a7cb227426a/SF-Talkie/KiCad/SF_Talkie.kicad_pcb) | `44b1d31505842d1f73ea3ea19102a5a99aa5633ed90bc641d51f4ef9aa248410` |
| [KiCad/SF_Talkie.kicad_pro](https://github.com/engsheriffathymohamed/Smart_Walkie_Talkie/blob/85fa694a91148c6ded26cf0192d60a7cb227426a/SF-Talkie/KiCad/SF_Talkie.kicad_pro) | `1bd843c5ca85120d99e0b9680558f7e010eebb6bbb27696cef91ad5881846dff` |
| [Validation/ERC.json](https://github.com/engsheriffathymohamed/Smart_Walkie_Talkie/blob/85fa694a91148c6ded26cf0192d60a7cb227426a/SF-Talkie/Validation/ERC.json) | `037ea5c56c096fc0353a46e8e1cd2e6458f2589141e2a53f8aa26a4cd0f6476d` |
| [Validation/DRC.json](https://github.com/engsheriffathymohamed/Smart_Walkie_Talkie/blob/85fa694a91148c6ded26cf0192d60a7cb227426a/SF-Talkie/Validation/DRC.json) | `48e087226180358e440709ee88edd5748bf6871a0fb64fdaf085284e338bcfba` |
| [Fabrication-Review/SF_Talkie_Gerber_Excellon.zip](https://github.com/engsheriffathymohamed/Smart_Walkie_Talkie/blob/85fa694a91148c6ded26cf0192d60a7cb227426a/SF-Talkie/Fabrication-Review/SF_Talkie_Gerber_Excellon.zip) | `731a4698d114f6b9c40102948a9633056180a09f771891bc5e3ec3608cac135a` |
