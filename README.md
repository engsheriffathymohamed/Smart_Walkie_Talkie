# SF-Talkie | Smart Walkie Talkie

[![KiCad: 10.0.8](.github/badges/kicad.svg)](SF-Talkie/KiCad/SF_Talkie.kicad_pro) [![PCB routing: 100%](.github/badges/routing.svg)](#validation--holds) [![ERC: Pass](.github/badges/erc.svg)](SF-Talkie/Validation/ERC.json) [![DRC: Pass](.github/badges/drc.svg)](SF-Talkie/Validation/DRC.json)

![SF-Talkie UHF prototype — 3D view of the PCB](SF-Talkie/Renders/SF_Talkie_3D_Dark_Banner.png)

**3D renders:** [Light](SF-Talkie/Renders/SF_Talkie_3D.png) · [Dark](SF-Talkie/Renders/SF_Talkie_3D_Dark_Banner.png)

**V1.0 UHF prototype** · Designed by Sherif Fathy · KiCad 10.0.8

**PCB routing: 100% complete** · **Six of six CAD phases complete** · **Fabrication on hold**

## Table of contents

- [Update summary](#update-summary)
- [Schematic sheets](#schematic-sheets)
- [Validation & holds](#validation--holds)
  - [Phase 1 · Power symbols](#phase-1--power-symbols)
  - [Phase 2 · Power switch](#phase-2--power-switch)
  - [Phase 3 · ESP32-S3 thermal pad](#phase-3--esp32-s3-thermal-pad)
  - [Phase 4 · J1 USB-C receptacle](#phase-4--j1-usb-c-receptacle)
  - [Phase 5 · Charger input](#phase-5--charger-input)
  - [Phase 6 · U3 SYS outputs](#phase-6--u3-sys-outputs)
- [Project files](#project-files)

## Update summary

- **Schematic gallery:** [Browse all seven sheets](#schematic-sheets) as 300 dpi PNGs (4961 × 3508 px). Each preview links to the full image, with the editable KiCad sheet alongside it. The [seven-page PDF](SF-Talkie/Engineering/SF_Talkie.pdf) is available for printing.
- **PCB routing:** The [saved checks](#validation--holds) show zero unrouted connections, schematic parity differences, ERC findings or DRC findings. The completion percentage applies to routing only.
- **Manufacturing approval:** Before a prototype build, verify the SA818S-U footprint and R16 sourcing, confirm enclosure fit, and obtain written approval for the stackup, U1 thermal holes, J1 lands and assembly process. Production requires first-article testing and sign-off.

[Fabrication review note (PDF)](SF-Talkie/Fabrication-Review/SF_Talkie_V1.0_Phases_1-6_Release_Note.pdf) · [Project ZIP](SF_Talkie_V1.0_Seven_Sheet_Review.zip) · [Manufacturing checklist](SF-Talkie/Validation/ERC_DRC_REVIEW.md#closure-checklist)

Each handset uses a 55 × 110 mm, four-layer board with an ESP32-S3-WROOM-1, a NiceRF SA818S-U analog FM module, a protected single-cell battery interface and USB-C. Two identical handsets form a pair.

> **Engineering review only.** Do not order or assemble boards until the fabricator and project engineer have approved the process. The prototype has not been bench-tested. Firmware is uncompiled, the 16 channel presets are empty and transmission is locked. Read the [engineering and safety notes](SF-Talkie/READ_ME_FIRST.md) first.

| Front | Back |
|:---:|:---:|
| <img src="SF-Talkie/Renders/SF_Talkie_top.png" width="300" alt="Front of the SF-Talkie PCB"> | <img src="SF-Talkie/Renders/SF_Talkie_bottom.png" width="300" alt="Back of the SF-Talkie PCB"> |

## Schematic sheets

[Seven-page PDF](SF-Talkie/Engineering/SF_Talkie.pdf) · [All PNGs](SF-Talkie/Engineering/Schematic_PNG/) · [Contact sheet](SF-Talkie/Engineering/SF_Talkie_7_Sheets.png) · [Editable KiCad project](SF-Talkie/KiCad/SF_Talkie.kicad_pro)

Select a preview to open the full **4961 × 3508 px** sheet. The seven 300 dpi images are separate exports of the A3 schematic. Keep the KiCad folder together when editing the project.

| Preview | Sheet and files | Contents |
|:---:|---|---|
| <a href="SF-Talkie/Engineering/Schematic_PNG/01_System_Overview.png"><img src="SF-Talkie/Engineering/Schematic_PNG/01_System_Overview.png" width="170" alt="01 · System overview"></a> | **01 · System overview**<br>[Full PNG](SF-Talkie/Engineering/Schematic_PNG/01_System_Overview.png) · [KiCad](SF-Talkie/KiCad/SF_Talkie.kicad_sch) | Power and voice paths, battery estimates and safety limits |
| <a href="SF-Talkie/Engineering/Schematic_PNG/02_Supply.png"><img src="SF-Talkie/Engineering/Schematic_PNG/02_Supply.png" width="170" alt="02 · USB-C, charging and cell monitoring"></a> | **02 · Supply**<br>[Full PNG](SF-Talkie/Engineering/Schematic_PNG/02_Supply.png) · [KiCad](SF-Talkie/KiCad/02_Supply.kicad_sch) | USB-C, BQ24074 charger, MAX17048 fuel gauge and battery pack |
| <a href="SF-Talkie/Engineering/Schematic_PNG/03_Regulators.png"><img src="SF-Talkie/Engineering/Schematic_PNG/03_Regulators.png" width="170" alt="03 · Regulated supplies"></a> | **03 · Regulators**<br>[Full PNG](SF-Talkie/Engineering/Schematic_PNG/03_Regulators.png) · [KiCad](SF-Talkie/KiCad/03_Regulators.kicad_sch) | 4.0 V and 3.3 V converters, feedback and stability checks |
| <a href="SF-Talkie/Engineering/Schematic_PNG/04_Controller.png"><img src="SF-Talkie/Engineering/Schematic_PNG/04_Controller.png" width="170" alt="04 · Controller, display and controls"></a> | **04 · Controller**<br>[Full PNG](SF-Talkie/Engineering/Schematic_PNG/04_Controller.png) · [KiCad](SF-Talkie/KiCad/04_Controller.kicad_sch) | ESP32-S3, GPIO assignments, USB, display and controls |
| <a href="SF-Talkie/Engineering/Schematic_PNG/05_Radio.png"><img src="SF-Talkie/Engineering/Schematic_PNG/05_Radio.png" width="170" alt="05 · UHF transceiver and transmit interlock"></a> | **05 · Radio**<br>[Full PNG](SF-Talkie/Engineering/Schematic_PNG/05_Radio.png) · [KiCad](SF-Talkie/KiCad/05_Radio.kicad_sch) | SA818S-U, UART readback, power selection and transmit interlock |
| <a href="SF-Talkie/Engineering/Schematic_PNG/06_Audio.png"><img src="SF-Talkie/Engineering/Schematic_PNG/06_Audio.png" width="170" alt="06 · Voice input and speaker output"></a> | **06 · Audio**<br>[Full PNG](SF-Talkie/Engineering/Schematic_PNG/06_Audio.png) · [KiCad](SF-Talkie/KiCad/06_Audio.kicad_sch) | Electret bias, audio filters and bridge speaker output |
| <a href="SF-Talkie/Engineering/Schematic_PNG/07_Service.png"><img src="SF-Talkie/Engineering/Schematic_PNG/07_Service.png" width="170" alt="07 · Service connections and first power"></a> | **07 · Service**<br>[Full PNG](SF-Talkie/Engineering/Schematic_PNG/07_Service.png) · [KiCad](SF-Talkie/KiCad/07_Service.kicad_sch) | TP1–TP16 locations, first power and RF dummy-load procedure |

The [63-file project ZIP](SF_Talkie_V1.0_Seven_Sheet_Review.zip) and its fabrication archive remain byte-for-byte identical to the revisions in the [release note](SF-Talkie/Fabrication-Review/SF_Talkie_V1.0_Phases_1-6_Release_Note.pdf). The individual PNGs and the release note are available separately in this repository.

## Validation & holds

| KiCad 10.0.8 check | Result |
|---|---|
| [ERC](SF-Talkie/Validation/ERC.json) | Seven sheets, zero errors and zero warnings. |
| [DRC](SF-Talkie/Validation/DRC.json) | Zero errors, zero warnings, zero unrouted items and zero schematic parity differences. |
| Electrical connectivity | 104 nets, 429 pin assignments and 157 references. Phase 6 preserved all pin assignments and component positions. |

### Phase 1 · Power symbols

Replaced 27 GND, three +3V3 and two +4V local labels with power symbols. The seven linked sheets retain the original electrical connections.

### Phase 2 · Power switch

The [PCM12SMTR edge footprint](SF-Talkie/KiCad/SF_Talkie.pretty/PCM12SMTR_Edge.kicad_mod) is assigned on sheet 02 and the PCB. The three remaining off-board switch legend strokes were removed. The front Gerber now leaves 0.71 mm between the printed switch legend and the board edge. Pads, holes, routing, switch location and the mechanical actuator outline are unchanged. Confirm physical travel in the enclosure.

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

The engineering and UHF prototype ZIPs are historical, pre-front-panel snapshots. Do not use them for this revision. Manufacturer reference documents belong to their respective publishers.
