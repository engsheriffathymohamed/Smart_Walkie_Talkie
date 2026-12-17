# Smart Walkie-Talkie | Hardware 1.0B

**Engineering snapshot • Rev 04 • 17 December 2026 • Fabrication on hold**

Designed by Sherif Fathy. Handheld half-duplex radio with an ESP32-S3, SA818S, OLED and USB-C charging.

## Open the correct design in KiCad 10

- **Current PCB:** [routed board](Smart_Walkie_Talkie-routed.kicad_pcb) and [routed project rules](Smart_Walkie_Talkie-routed.kicad_pro). The unsuffixed PCB is the older baseline with 86 open connections. Do not order it.
- **Schematic:** [root sheet](Smart_Walkie_Talkie.kicad_sch) and its 13 child sheets. Keep both project-local footprint libraries and the library tables with the project.
- **Exports:** [BOM](bom/Smart_Walkie_Talkie_BOM.csv) and [netlist](Smart_Walkie_Talkie.net). U1, U6, U9 and U10 now use the routed footprints.
- **Checks:** [current DRC](reports/Rev04-Routed-DRC.json) has zero active errors, warnings or opens, with one documented U4 exclusion. Schematic ERC was clean; 178 footprint assignments and 461 assigned terminals matched. Older DRC/DFM reports, the schematic PDF and images are historical snapshots.

## Before fabrication

Read the [Rev 04 fabrication notes](FAB_ORDER.txt). The board is four layers, 1.60 mm nominal, JLC04161H-7628. The USB and RF impedances are targets, not measurements. The latest reroutes improved MK1 ground-ring clearance, cleared both jumper vias and moved the UART RX via away from the USB return path.

1. Obtain NiceRF guidance on the [U2 land pattern and pad 19](docs/U2-SA818S-Pad19.md). Qualify the discontinued MK1 replacement and resolve its center via.
2. Review MCU_3V3 and ESP_BOOT same-net gaps, narrow U3/U4 pads and silkscreen. Confirm NP-155F, impedance testing, selective fill and cap planarity with JLCPCB.
3. Complete sourcing and mechanical checks. Use a qualified, keyed protected 1S pack with a 10 kΩ thermistor and verify J6 polarity. The microphone simulation is preliminary; no hardware validation is claimed.
4. Repeat checks after any changes and inspect final fabrication outputs before release. Keep R304 unpopulated; do not transmit without the applicable authorizations. See the [regulatory notes](docs/05_Regulatory_Requirements.md).

## Historical design notes

The following records predate Rev 04. The earlier footprint and routing status is retained for traceability, not as current ordering guidance. Do not regenerate the current design from the 1.0 scripts.

## Footprint audit

**Revision 1.0B • 15 December 2026 • Placement on hold.** All 178 [BOM](bom/Smart_Walkie_Talkie_BOM.csv) references resolve to 36 distinct library footprints, including DNP positions. Numbered pads match netlist pin numbers; all 461 electrical connections were preserved. [KiCad ERC](reports/erc_schematic.json) returned no findings across 14 sheets. The [new project library](SWT_Components.pretty/) must travel with the project. No PCB has been placed or checked by DRC.

### Resolve before placement

| References | Finding and next action |
|---|---|
| U2 | **Fit check only.** The [NiceRF SA818S v1.8 drawing](https://www.nicerf.com/pdf/sa818s-1w-embedded-walkie-talkie-module-v1.8.pdf), pp. 10–11, shows module contacts, not host solder lands. The template maps 18 contacts using the 4.45 mm contact-view datum, 2.66 and 2.54 mm end offsets, and 4.60 mm lower side pitch. It provides no toe extension, right-side unnumbered lands or paste apertures. Confirm the 4.50 vs 4.45 mm discrepancy, orientation, side spacing, unnumbered metal and host land pattern with NiceRF before layout. Band remains open. |
| C301, C601 | Assigned KEMET T520V227M010ATE040 (220 µF, 1.9 mm maximum body height) and T520W107M010ATE040 (100 µF, 1.5 mm maximum). Both are 10 V, 40 mΩ polymer tantalum. [KEMET T520](https://media.digikey.com/pdf/Data%20Sheets/Kemet%20PDFs/T520_Rev10_13_15_ds.pdf) table 2, density B: 2.37 by 2.43 mm lands, 3.87 mm inner gap. Positive stripe to pad 1. Confirm sourcing, transients, ripple and assembled clearances. |
| U1, U4 | Drill-size conflict resolved in the project-local library: 12 ESP32 and four regulator thermal holes now use 0.30 mm plated drills and 0.60 mm lands. Confirm filled and copper-capped via-in-pad processing and stencil design with the fabricator and assembler. |
| U3 | The charger footprint has a 1.60 mm square exposed pad. TI's RGT0016C example uses 1.68 mm. Review the perimeter pads, paste openings and thermal pad together. |
| MK1 | The [CMC-4013-SMT-TR drawing](https://www.sameskydevices.com/product/resource/cmc-4013-smt-tr.pdf) matches the concentric land dimensions, but the manufacturer marks the part discontinued. Qualify a replacement, including polarity, sensitivity and acoustic port. |
| RV1, L401 | Confirm the exact switched RK097 ordering code and shaft geometry. L401 is a zero-ohm receive evaluation link on an inductor footprint; verify the selected link fits. It is not a transmit filter. |

### Land pattern comparisons

Measurements below are in millimetres. Differences from example layouts need review, not automatic rejection. Confirm pin 1 and assembly orientation against the final ordered packages.

| Device and drawing | Installed KiCad pattern | Manufacturer example |
|---|---|---|
| [U1 ESP32-S3-WROOM-1, fig. 11-1](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) | 1.27 pitch; 1.50 × 0.90 perimeter; 3.90 square center | Same perimeter; 3.70 square center |
| [U3 BQ24074, RGT0016C](https://www.ti.com/lit/ds/symlink/bq24074.pdf) | 0.875 × 0.25 perimeter; 1.60 square center | 0.60 × 0.24 perimeter; 1.68 square center |
| [U4 TPS63001, DRC0010J](https://www.ti.com/lit/ds/symlink/tps63001.pdf) | 0.60 × 0.24 perimeter; 1.65 × 2.40 center | Matching pad sizes; project-specific drill positions and paste windows |
| [U6 TLV9001, DCK0005A](https://www.ti.com/lit/ds/symlink/tlv9001.pdf) | 1.025 × 0.35; 0.65 pitch | 0.95 × 0.40; 0.65 pitch |
| [U9 USBLC6-2SC6, fig. 19](https://www.st.com/resource/en/datasheet/usblc6-2.pdf) | 1.325 × 0.60; 0.95 pitch | 1.20 × 0.60; 0.95 pitch |
| [U10 SN74LVC2G17, DBV0006A](https://www.ti.com/lit/ds/symlink/sn74lvc2g17.pdf) | 1.325 × 0.60; 0.95 pitch | 1.10 × 0.60; 0.95 pitch |

**Sourcing remains open.** Only 35 references have a nonempty manufacturer part-number field, including provisional entries. Another 115 intended fitted components lack an MPN, excluding four DNP positions and 24 mounting holes, test points and solder jumpers. Manufacturer drawings were not available for every component. Confirm connector fit and mating direction, J6 harness polarity, switch geometry, and all remaining package variants before placement.

**Thermal footprint update.** Keep the [project library](SWT_Thermal.pretty/) and [library table](fp-lib-table) together with the project. The patterns derive from KiCad 10's ESP32-S3-WROOM-1 and Texas_DRC0010J_ThermalVias. U1 retains its hole locations and stencil. U4 moves the four centers inwards and notches the two large paste openings. Both have 0.15 mm nominal annular rings and at least 0.10 mm nominal drill-edge to paste clearance. Do not treat the stencil clearance as protection against solder wicking. The PCB is not yet laid out; full DRC remains pending.

## Original 1.0 history (superseded)

| Phase | Work | State |
|---|---|---|
| 1 | Reference image analysis | Not done: no image was received. Text description used instead |
| 2-3 | Requirements, block diagram | Done, preliminary: `docs/01_System_Architecture.md` |
| 4 | Component selection | Preliminary: `docs/02_Preliminary_BOM.md`. Datasheets not yet read first-hand |
| 5 | GPIO allocation | Done: `docs/03_GPIO_Allocation.md` |
| 6 | Electrical calculations | Calculated only: `docs/04_Power_Budget_and_Calculations.md` |
| - | Regulatory | `docs/05_Regulatory_Requirements.md` |
| - | Mechanical fit study | `docs/06_Mechanical_Placement_Plan.md` |
| 7 | KiCad schematic | Drawn: 14 pages, 187 parts, 121 nets. Regenerated by the scripts in `tools/schematic/` |
| 8 | ERC | KiCad 10.0.8 ERC run on the saved project: 0 errors, 0 warnings (`reports/erc_schematic.json`) |
| 9 | Footprints | Assigned from KiCad's libraries for every part except U2 (SA818S: none exists, to be drawn from the maker's drawing). None compared with a datasheet yet |
| 10-20 | PCB, DRC, enclosure, firmware, manufacturing files, renders, bring-up | Not started |

The schematic passes KiCad's rules check and its netlist was compared net by net with the intended circuit. Nothing has been simulated, built or measured, and no pinout has been read first-hand from a datasheet PDF yet.

## Folder layout

| Path | Content |
|---|---|
| `Smart_Walkie_Talkie.kicad_pro` | KiCad project (KiCad 10; design rules and net classes) |
| `Smart_Walkie_Talkie.kicad_sch` | Page 1, System Overview, with the 13 child sheets |
| `02_...kicad_sch` to `14_...kicad_sch` | One file per functional block |
| `Smart_Walkie_Talkie.kicad_sym`, `sym-lib-table` | Project symbols: SA818S, MAX17048, MAX4466, FS8205A, RK097 with switch, and the six supply symbols |
| `Smart_Walkie_Talkie.net` | Netlist exported from the schematic |
| `bom/Smart_Walkie_Talkie_BOM.csv` | Bill of materials exported from the schematic |
| `docs/` | Engineering documents |
| `tools/engineering_calcs.py` | Regenerates the calculation report |
| `tools/mechanical_fit_study.py` | Regenerates the placement plan picture and overlap check |
| `tools/schematic/` | Scripts that draw each schematic page (run inside Vector's KiCad tool) |
| `reports/` | ERC reports and the schematic PDF |

## Archived workflow for 1.0 only

```
python tools/engineering_calcs.py
python tools/mechanical_fit_study.py     (needs matplotlib)
```

## Open decisions

1. Reference image (not received).
2. Board manufacturer and whether it also assembles: sets the stackup, the design rules and the part numbers.
3. Licensed service, frequency and power: sets the SA818S variant, antenna and filter values.
