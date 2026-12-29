# SF-Talkie | Smart Walkie Talkie

**V1.0 UHF prototype** · Designed by Sherif Fathy

A pair of identical half-duplex analog handheld radios built around the ESP32-S3-WROOM-1 and NiceRF SA818S-U. The board is 55 × 110 mm, four layers, with a protected 1S battery interface and USB-C.

> **Engineering review only — not approved for production.** The firmware is uncompiled and untested. All 16 presets are empty and transmission is locked. Read the [engineering and safety notes](SF-Talkie/READ_ME_FIRST.md) before ordering parts, connecting a battery or testing RF.

| Front | Back |
|:---:|:---:|
| <img src="SF-Talkie/Renders/SF_Talkie_top.png" width="300" alt="Front of the SF-Talkie PCB"> | <img src="SF-Talkie/Renders/SF_Talkie_bottom.png" width="300" alt="Back of the SF-Talkie PCB"> |

## Phase 6 · Seven-sheet revision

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
| [DRC](SF-Talkie/Validation/DRC.json) | Zero errors, zero warnings, zero unrouted items and zero schematic parity differences. |
| Electrical connectivity | 104 nets, 429 pin assignments and 157 references. Phase 6 preserved all pin assignments and component positions. |

**SW1 resolved.** The [PCM12SMTR edge footprint](SF-Talkie/KiCad/SF_Talkie.pretty/PCM12SMTR_Edge.kicad_mod) is assigned on sheet 02 and the PCB. The three remaining off-board switch legend strokes were removed. The front Gerber now leaves 0.71 mm between the printed switch legend and the board edge. Pads, holes, routing, switch location and the mechanical actuator outline are unchanged. Confirm physical travel in the enclosure.

### Phase 3 · ESP32-S3 thermal pad

**U1’s KiCad mismatch is resolved. Manufacturing approval is still pending.** The [local U1 footprint](SF-Talkie/KiCad/SF_Talkie.pretty/ESP32_S3_WROOM_1_025.kicad_mod) is assigned on sheet 04 and the PCB. Pad 41 keeps the continuous ground copper and twelve 0.25 mm plated holes. Nine 0.90 mm solder-mask openings and nine centered 0.80 mm paste apertures replace the previous pattern. The off-board U1 legend was removed without changing the antenna keepout or routing.

[View the marked thermal-hole map](SF-Talkie/Validation/U1_Thermal_CAM.png) · [Read the verification and manufacturing checklist](SF-Talkie/Validation/ERC_DRC_REVIEW.md#remaining-drc-action-plan)

Before ordering, confirm selective hole filling and capping, mask registration, stencil thickness and the first-article inspection plan. The design change is not a measured thermal result.

### Phase 4 · J1 USB-C receptacle

The [local GCT USB4105-GF-A footprint](SF-Talkie/KiCad/SF_Talkie.pretty/USB4105_GF_A_Rev1.kicad_mod) is assigned on [sheet 02](SF-Talkie/KiCad/02_Supply.kicad_sch) and the [PCB](SF-Talkie/KiCad/SF_Talkie.kicad_pcb). Moving J1 inward by 1.075 mm places the front shield slots 2.60 mm from the board edge. Both outer ground lands are now 1.15 mm long with 0.27 mm corner relief facing the locators. The exported artwork gives a nominal 0.248 mm pad-to-hole gap against the 0.200 mm project rule. Both USB data lines remain on the front layer without signal vias.

**All six original CAD warnings are resolved. Production approval is still pending.** See the [validation review](SF-Talkie/Validation/ERC_DRC_REVIEW.md) for the CAM checks and remaining tests. Confirm the modified ground lands, slot stencil, connector fit and both plug orientations on samples. The assembly STEP lacks U3 and U6 models.

### Phase 5 · Charger input

The [PCB](SF-Talkie/KiCad/SF_Talkie.kicad_pcb) now uses a 0.65 mm VBUS feed to U3 pin 13 in place of the 0.31 mm section. One VBUS via moved; use the [updated copper and drill files](SF-Talkie/Fabrication-Review/SF_Talkie_Gerber_Excellon.zip) together. The USB-C pad connections remain 0.55 mm wide.

The [current estimate and CAM checks](SF-Talkie/Validation/ERC_DRC_REVIEW.md#phase-5--charger-input) support the wider trace, but do not establish a measured current rating. Keep the default 100 mA mode until the source, via plating, voltage drop and temperature rise have been verified under load.

### Phase 6 · U3 SYS outputs

Both U3 output traces (pins 10 and 11) now use 0.65 mm rear copper instead of 0.20 mm. They join under the solder mask and retain separate solder openings and both existing vias. The [SYS review](SF-Talkie/Validation/ERC_DRC_REVIEW.md#phase-6--u3-sys-outputs) records the Gerber comparison and local clearances. The traces share copper, so their individual current estimates cannot be added. Verify current sharing, temperature rise and voltage drop under load before enabling high-current operation.

The [engineering guide](SF-Talkie/READ_ME_FIRST.md) lists the other open items, including R16 sourcing, radio pin orientation, battery and regulator safety, firmware readback and prototype measurements. The panel models are provisional. The BOM, placements and schematic are unchanged from Phase 4. The workbook’s net audit retains earlier flat net names. Re-export all production data after sign-off.

## Project files

- [PCB](SF-Talkie/KiCad/SF_Talkie.kicad_pcb) · [Custom footprints](SF-Talkie/KiCad/SF_Talkie.pretty/) · [Mechanical models](SF-Talkie/KiCad/Models/)
- [BOM for two units](SF-Talkie/Assembly/SF_Talkie_BOM.xlsx) · [Two-sided placement and assembly](SF-Talkie/Assembly/) · [Fabrication review only](SF-Talkie/Fabrication-Review/)
- [Electrical calculations](SF-Talkie/Engineering/SF_Talkie_Electrical_V1.0.xlsx) · [Reference documents](SF-Talkie/References/) · [Prototype procedure](SF-Talkie/READ_ME_FIRST.md)
- [ESP-IDF source](SF-Talkie/Firmware/) · [Empty channel table and transmit lock](SF-Talkie/Firmware/main/channels.h)

The two older ZIPs on this branch are historical, pre-front-panel snapshots. Do not use them for this revision. Manufacturer reference documents belong to their respective publishers.
