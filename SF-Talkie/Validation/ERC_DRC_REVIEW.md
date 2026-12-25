# SF-Talkie V1.0 · Review of the six KiCad warnings

**Integrated front-panel revision · Sherif Fathy · 25 December 2026**

Reviewed design: [85fa694](https://github.com/engsheriffathymohamed/Smart_Walkie_Talkie/commit/85fa694a91148c6ded26cf0192d60a7cb227426a) · KiCad 10.0.8 · [Engineering and safety notes](../READ_ME_FIRST.md)

> **Engineering review only. All six warnings remain open.** The schematic and PCB agree electrically. Before fabrication, resolve the USB-C land tolerances and the ESP32 thermal-pad assembly process. This review does not change copper, symbol assignments, rule settings or exclusions.

## Decision register

Risk is an engineering assessment, not KiCad's severity. All six entries are warnings in KiCad. The IDs below are local to this review.

| ID | Item | Risk | Finding | Next decision |
|---|---|---|---|---|
| ERC-01 | GND | Low | 27 local labels share a name with power symbols | Replace with GND symbols; preserve the common return. |
| ERC-02 | +3V3 | Low | 3 local labels on the logic rail | Use +3V3 symbols at J4, J5 and TP2. |
| ERC-03 | +4V | Low | 2 local labels on the radio/audio rail | Use +4V symbols at U2 and TP10. |
| DRC-01 | U1 | Medium | 12 larger plated holes in the ground pad; two removed front silkscreen strokes | Confirm via treatment and stencil with assembler. |
| DRC-02 | SW1 | Very low | Two actuator legend strokes removed; no pad changes | Retain the trim. Check enclosure travel. |
| DRC-03 | J1 | Medium–high | Two physical USB ground lands shortened, affecting four pad IDs | Obtain supplier and assembly process approval before ordering. |

## What was checked

| Check | Result at the reviewed revision |
|---|---|
| [Electrical rules](ERC.json) | 0 errors, 3 warnings, all `same_local_global_label` |
| [PCB design rules](DRC.json) | 0 errors, 3 warnings, all `lib_footprint_mismatch` |
| Unconnected PCB items / schematic parity discrepancies | 0 / 0 |
| Schematic netlist vs. PCB | 104 nets, no differences in sets of reference and pin number |
| Silkscreen findings | None reported under the configured rules |

The review reran ERC and DRC on the saved files, checked schematic parity and refilled zones in memory. The original JSON reports remain the published evidence. The DRC findings repeated. ERC selected different representative power symbols on the rerun, but the labels and warning classes were the same. The schematic is a single sheet. Neither a passed check nor library agreement proves a manufacturer pinout, RF performance or physical fit.

## ERC-01 to ERC-03 · Why there are three warnings, not 32

A power symbol names a net globally. An ordinary label has sheet scope. KiCad found both naming methods for each of three supplies. On this sheet, the exported connections show one intended net per rail, with no separate same-named local net. The distinction matters if the design is later split into sheets.

| Rail | Local labels | Global power symbols | Unique schematic pins | Unique PCB pins | Differences |
|---|---:|---:|---:|---:|---:|
| GND | 27 | 62 | 112 | 112 | 0 |
| +3V3 | 3 | 20 | 31 | 31 | 0 |
| +4V | 2 | 6 | 17 | 17 | 0 |

Pin counts use distinct **reference + pin number** pairs. Multiple physical pads or thermal holes with the same number count once. The symbol counts exclude power flags.

### Markers in the saved ERC report

Coordinates are schematic sheet millimetres, not PCB positions. Use the local label or its connected pin to find the issue if KiCad selects a different power-symbol instance.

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

**Proposed correction:** replace the 32 local labels with the corresponding `power:GND`, `power:+3V3` or `power:+4V` symbols connected to the same wires. Do not rename rails, change power flags merely to silence ERC, or introduce a second ground domain. Export the netlist before and after; compare every net and pin, not only the total count. No PCB routing change is expected if membership is preserved.

## DRC · Board versus library

The comparisons below use the installed KiCad libraries and footprint-local coordinates after accounting for placement and rotation. PCB locations are from the upper left, in millimetres. A mismatch records a difference, not necessarily an error in the board. **Do not bulk-refresh these footprints from the stock libraries.** The footprint identifiers proposed below are not yet installed.

### DRC-01 · U1 — ESP32-S3-WROOM-1-N8

**Position:** (48.25, 81.00). **Library:** `RF_Module:ESP32-S3-WROOM-1`.

| Feature | Stock | Board |
|---|---|---|
| Peripheral pads | 40 | Same positions, dimensions and numbering |
| Plated thermal holes on GND pad 41 | 12, Ø0.20 mm | 12, Ø0.25 mm |
| Thermal hole land diameter | 0.60 mm | 0.60 mm |
| Central copper | Continuous 3.9 mm square | Same |
| Stencil | Nine 0.9 mm square apertures | Same |
| Footprint line primitives | 20 | 18; two antenna-end front silkscreen lines removed |

The project minimum through-hole diameter is 0.25 mm. Restoring the original holes would put them below this setting. Nominal annular ring, compared with the 0.125 mm configured minimum:

$$
r = \frac{0.60-0.25}{2} = 0.175\ \mathrm{mm},\qquad r-0.125 = 0.050\ \mathrm{mm}.
$$

**Separate assembly issue:** [Espressif module datasheet v1.8, Figure 11-1, p. 45](../References/ESP32-S3-WROOM-1.pdf#page=45) shows a segmented copper pattern spanning about 3.7 mm. Both stock and board use continuous copper with segmented paste. These are not identical to the illustration. The nominal aperture area relative to the central copper area is

$$
\frac{9(0.9\ \mathrm{mm})^2}{(3.9\ \mathrm{mm})^2}\times100\% \approx 47.9\%.
$$

This is not a measurement of deposited solder or voiding. The [CAM archive](../Fabrication-Review/SF_Talkie_Gerber_Excellon.zip) contains 12 plated 0.25 mm component drills and nine front paste windows at U1. A drill file alone does not specify filling or capping. Ask the fabricator and assembler to approve exposed-pad copper, via treatment, paste and stencil thickness. Assess solder loss and voids on the first build, using X-ray where appropriate.

**Antenna:** the right edge is at X 55. The footprint keepout covers X 55–76 and Y 57–105 on all four copper layers, with tracks, vias, pads, pours and footprints prohibited there. This preserves the off-board antenna intent. It is not evidence of enclosure clearance: check the cell, wiring, case and metal fasteners with the actual module. See [Espressif hardware guidelines, p. 33](../References/ESP32-S3-guidelines.pdf#page=33).

**After approval:** preserve the approved geometry as `SF_Talkie:ESP32_S3_WROOM_1_025`, or revise it to the agreed process and recheck pad 41, keepout and CAM.

### DRC-02 · SW1 — C&K / Littelfuse PCM12SMTR

**Position:** (52.50, 48.90). **Library:** `Button_Switch_SMD:SW_SPDT_PCM12`.

Only two front silkscreen segments showing the overhanging actuator were removed. The footprint has 26 line primitives instead of 28. All three electrical terminals, four mechanical lands and two locating holes match the library. The actuator itself was not shortened.

| Contact | Net | Effect |
|---|---|---|
| 1 | GND | Position 1 joins 1–2 and pulls RUN low. |
| 2 | RUN | Common; connects to R12.1, U4.14 and U5.14. |
| 3 | SYS | Position 2 joins 2–3 and enables both regulators. |

The [PCM series datasheet, pp. 1–2](../References/PCM12.pdf#page=2) gives a 0.3 A rating at 6 V DC and the SPDT contact diagram. This switch controls the regulator enables, not the full transmitter supply current. **OFF does not isolate the cell or charger.** Check enclosure travel, access and orientation with the actual switch before assembly. Keep the cropped legend in `SF_Talkie:PCM12SMTR_Edge` if the fit is accepted. No electrical redesign is indicated by this warning.

### DRC-03 · J1 — GCT USB4105-GF-A

**Position:** (27.50, 107.40). **Library:** `Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal`.

This is the first manufacturing question to close. The four ground pad identifiers represent **two physical lands**: A1/B12 and A12/B1. The outer lands are shorter on the locating-hole side. The opposite edge remains fixed. The data, CC, VBUS, shield slots and locating holes are unchanged.

| Feature | Stock | Board |
|---|---:|---:|
| Ground land width | 0.60 mm | 0.60 mm |
| Ground land length | 1.15 mm | 1.10 mm |
| Local land centre Y | −3.680 mm | −3.705 mm |
| Rounded corner radius | 0.15 mm | 0.15 mm |
| Locator diameter | 0.65 mm | 0.65 mm |
| Calculated nominal land-to-hole gap | 0.1944 mm | 0.2431 mm |
| Margin against 0.2000 mm project rule | −0.0056 mm | +0.0431 mm |

**Clearance calculation.** For the left land, the centre X is −3.20 and the circular locator centre is (−2.89, −2.605). The right pair is symmetric. The nearest rounded-corner centre is 0.16 mm away horizontally from the locator centre; its vertical distance is 0.65 mm stock or 0.70 mm modified. In millimetres, subtract the corner and locator radii from their centre distance:

$$
g_{\mathrm{stock}}=\sqrt{0.16^2+0.65^2}-0.15-0.325\approx 0.1944\ \mathrm{mm}
$$

$$
g_{\mathrm{board}}=\sqrt{0.16^2+0.70^2}-0.15-0.325\approx 0.2431\ \mathrm{mm}.
$$

This is a nominal geometry comparison, not a tolerance analysis or a DRC run on a substituted footprint. The [GCT USB4105 drawing, sheet 1, revision B4](../References/USB4105dwg.pdf#page=1) specifies a recommended 1.15 mm land length and a general PCB layout tolerance of ±0.05 mm. The board nominal is already at that lower limit. The positive KiCad margin does not establish process capability. Obtain written acceptance of the land, hole diameter, drill registration, mask, stencil and assembly tolerances, or revise the pattern. Do not reduce the project clearance rule to conceal a conflict.

**CAM evidence:** front copper, mask and paste show the two shortened ground lands at board coordinates (24.30, 103.695) and (30.70, 103.695). The non-plated drill file has Ø0.65 mm locators at (24.61, 104.795) and (30.39, 104.795). Stacked pad identifiers do not mean extra physical contacts or double paste thickness.

| Connector contacts | PCB nets checked |
|---|---|
| A1, A12, B1, B12 and shield | GND |
| A4, A9, B4, B9 | VBUS |
| A5 / B5 | CC1 / CC2, independent pull-downs |
| A6, B6 / A7, B7 | DP / DM respectively |
| A8, B8 | Separate intentional no-connects |

**Acceptance:** check the exact receptacle on the finished board, inspect outer solder fillets and shield retention, then test programming and charging in both plug orientations and assess insertion/removal durability. Save the accepted land pattern as `SF_Talkie:USB4105_GF_A_Rev1` only after review. Pin mapping alone does not certify USB compliance.

## Closure checklist — proposed, not performed

- [ ] **Schematic:** replace the local power labels, verify the same 104 nets with identical pin sets, and inspect symbol placement. Do not add ERC exclusions.
- [ ] **Manufacturing:** obtain fabricator/assembler acceptance of U1 and J1, including stencil and hole tolerances. Check SW1 travel in the enclosure. If a change is required, repeat the appropriate clearance and routing reviews.
- [ ] **Libraries:** capture each approved footprint in the project library and point its schematic symbol to the same definition. Compare the resulting board against the reviewed board, including pad numbers, coordinates, layers, mask, paste, keepouts, drills and silkscreen. A matching library is not proof of fit.
- [ ] **Recheck:** rerun ERC, refill all zones, rerun DRC with schematic parity, and review the ignored-check lists. Target zero errors, zero warnings, zero unconnected items and zero parity differences **without** making the rules more permissive. Archive the new reports against the exact revision tested. Re-export and inspect affected CAM, placement and assembly data.
- [ ] **Prototype:** record the actual parts, hardware revision, photos, measurements and test conditions before marking mechanical or electrical items passed.

### Independent release holds

Closing these six warnings alone cannot release the product. The [project review and bench procedure](../READ_ME_FIRST.md) also requires:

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

Compare the netlist nodes with the board pad nets, grouping by net name and deduplicating repeated pin numbers. Compare the three embedded footprints with the stock versions in local coordinates. Check the USB ground flashes in front copper, mask and paste against the non-plated locator drill file, and U1 paste windows against the plated component drill file.

The saved reports also list checks configured as ignored. These are not additional findings or checks that passed:

- **ERC:** `single_global_label`, `four_way_junction`, `simulation_model_issue`, `footprint_filter`.
- **DRC:** `missing_courtyard`, `track_not_centered_on_via`, `tuning_profile_track_geometries`, `footprint_filters_mismatch`, `footprint_type_mismatch`.

### Pinned evidence

The links below point to the exact inputs and reports at the reviewed commit, even if the main branch later changes. Checksums are of the Git blob contents, before checkout-specific line-ending conversion.

| Reviewed input | SHA-256 |
|---|---|
| [KiCad/SF_Talkie.kicad_sch](https://github.com/engsheriffathymohamed/Smart_Walkie_Talkie/blob/85fa694a91148c6ded26cf0192d60a7cb227426a/SF-Talkie/KiCad/SF_Talkie.kicad_sch) | `7b98f5ed34228c1ce7b121568c0275b2f7c3fc7556a6ab1da8f5d2f070e05674` |
| [KiCad/SF_Talkie.kicad_pcb](https://github.com/engsheriffathymohamed/Smart_Walkie_Talkie/blob/85fa694a91148c6ded26cf0192d60a7cb227426a/SF-Talkie/KiCad/SF_Talkie.kicad_pcb) | `44b1d31505842d1f73ea3ea19102a5a99aa5633ed90bc641d51f4ef9aa248410` |
| [KiCad/SF_Talkie.kicad_pro](https://github.com/engsheriffathymohamed/Smart_Walkie_Talkie/blob/85fa694a91148c6ded26cf0192d60a7cb227426a/SF-Talkie/KiCad/SF_Talkie.kicad_pro) | `1bd843c5ca85120d99e0b9680558f7e010eebb6bbb27696cef91ad5881846dff` |
| [Validation/ERC.json](https://github.com/engsheriffathymohamed/Smart_Walkie_Talkie/blob/85fa694a91148c6ded26cf0192d60a7cb227426a/SF-Talkie/Validation/ERC.json) | `037ea5c56c096fc0353a46e8e1cd2e6458f2589141e2a53f8aa26a4cd0f6476d` |
| [Validation/DRC.json](https://github.com/engsheriffathymohamed/Smart_Walkie_Talkie/blob/85fa694a91148c6ded26cf0192d60a7cb227426a/SF-Talkie/Validation/DRC.json) | `48e087226180358e440709ee88edd5748bf6871a0fb64fdaf085284e338bcfba` |
| [Fabrication-Review/SF_Talkie_Gerber_Excellon.zip](https://github.com/engsheriffathymohamed/Smart_Walkie_Talkie/blob/85fa694a91148c6ded26cf0192d60a7cb227426a/SF-Talkie/Fabrication-Review/SF_Talkie_Gerber_Excellon.zip) | `731a4698d114f6b9c40102948a9633056180a09f771891bc5e3ec3608cac135a` |
