# SF-Talkie | Smart Walkie Talkie

**V1.0 UHF prototype** · Designed by Sherif Fathy

A pair of identical half-duplex analog handheld radios built around the ESP32-S3-WROOM-1 and NiceRF SA818S-U. The board is 55 × 110 mm, four layers, with a protected 1S battery interface and USB-C.

> **Engineering review only — not approved for production.** The firmware is uncompiled and untested. All 16 presets are empty and transmission is locked. Read the [engineering and safety notes](SF-Talkie/READ_ME_FIRST.md) before ordering parts, connecting a battery or testing RF.

| Front | Back |
|:---:|:---:|
| <img src="SF-Talkie/Renders/SF_Talkie_top.png" width="300" alt="Front of the SF-Talkie PCB"> | <img src="SF-Talkie/Renders/SF_Talkie_bottom.png" width="300" alt="Back of the SF-Talkie PCB"> |

## Phase 2 · Seven-sheet revision

**[Download the project ZIP](SF_Talkie_V1.0_Seven_Sheet_Review.zip)** · [Read the seven-page schematic](SF-Talkie/Engineering/SF_Talkie.pdf) · [See all pages at a glance](SF-Talkie/Engineering/SF_Talkie_7_Sheets.png)

Open the [KiCad 10 project](SF-Talkie/KiCad/SF_Talkie.kicad_pro) with the entire KiCad folder in place. The root sheet connects six editable subsystem sheets. Each includes explanatory notes, signal names and checks to perform on a prototype.

| Page | Editable schematic | Contents |
|---|---|---|
| 01 | [System overview](SF-Talkie/KiCad/SF_Talkie.kicad_sch) | Power and voice paths, battery estimates and safety limits |
| 02 | [Supply](SF-Talkie/KiCad/02_Supply.kicad_sch) | USB-C, BQ24074, MAX17048 and protected pack interface |
| 03 | [Regulators](SF-Talkie/KiCad/03_Regulators.kicad_sch) | Separate 4.0 V and 3.3 V converters and stability checks |
| 04 | [Controller](SF-Talkie/KiCad/04_Controller.kicad_sch) | ESP32-S3, GPIO map, controls, USB and OLED |
| 05 | [Radio](SF-Talkie/KiCad/05_Radio.kicad_sch) | SA818S-U, UART readback, power selection and TX interlock |
| 06 | [Audio](SF-Talkie/KiCad/06_Audio.kicad_sch) | Mic bias, passive AC simulation, volume and isolated speaker output |
| 07 | [Service](SF-Talkie/KiCad/07_Service.kicad_sch) | TP1–TP16 coordinates, first-power sequence and RF dummy load |

## Validation and release holds

| KiCad 10.0.8 check | Result |
|---|---|
| [ERC](SF-Talkie/Validation/ERC.json) | Seven sheets, zero errors and zero warnings. Phase 1 replaced 32 local power labels. |
| [DRC](SF-Talkie/Validation/DRC.json) | Zero errors; two footprint-library warnings (U1 and J1). No unrouted items or parity differences. |
| Electrical connectivity | 104 nets, 429 pin assignments and 157 references. Sheet links and local net paths were updated without moving copper. |

**SW1 resolved.** The [PCM12SMTR edge footprint](SF-Talkie/KiCad/SF_Talkie.pretty/PCM12SMTR_Edge.kicad_mod) is assigned on sheet 02 and the PCB. The three remaining off-board switch legend strokes were removed. The front Gerber now leaves 0.71 mm between the printed switch legend and the board edge. Pads, holes, routing, switch location and the mechanical actuator outline are unchanged. Confirm physical travel in the enclosure.

### Next hardware decisions

The [Phase 3 and 4 action plan](SF-Talkie/Validation/ERC_DRC_REVIEW.md#remaining-drc-action-plan) separates KiCad warning closure from manufacturing approval. **Both footprint warnings remain open.**

| Phase | Item | Needed before changing the footprint |
|---|---|---|
| 3 | U1 · ESP32-S3 | Confirm thermal-pad copper, via treatment and stencil; preserve the antenna keepout. |
| 4 | J1 · USB-C | Verify ground-land tolerances and the 1.075 mm edge-guide offset against the connector and enclosure. |

Do not bulk-refresh the two footprints from stock libraries or relax clearance rules. The proposed one-warning and zero-warning milestones are targets, not current results.

The [engineering guide](SF-Talkie/READ_ME_FIRST.md) lists the other open items, including R16 sourcing, radio pin orientation, battery and regulator safety, firmware readback and prototype measurements. The panel models are provisional. The BOM, placement, fabrication review data, schematic PDF and reports reflect Phase 2. The workbook’s net audit retains earlier flat net names. Re-export all production data after sign-off.

## Project files

- [PCB](SF-Talkie/KiCad/SF_Talkie.kicad_pcb) · [Custom footprints](SF-Talkie/KiCad/SF_Talkie.pretty/) · [Mechanical models](SF-Talkie/KiCad/Models/)
- [BOM for two units](SF-Talkie/Assembly/SF_Talkie_BOM.xlsx) · [Two-sided placement and assembly](SF-Talkie/Assembly/) · [Fabrication review only](SF-Talkie/Fabrication-Review/)
- [Electrical calculations](SF-Talkie/Engineering/SF_Talkie_Electrical_V1.0.xlsx) · [Reference documents](SF-Talkie/References/) · [Prototype procedure](SF-Talkie/READ_ME_FIRST.md)
- [ESP-IDF source](SF-Talkie/Firmware/) · [Empty channel table and transmit lock](SF-Talkie/Firmware/main/channels.h)

The two older ZIPs on this branch are historical, pre-front-panel snapshots. Do not use them for this revision. Manufacturer reference documents belong to their respective publishers.
