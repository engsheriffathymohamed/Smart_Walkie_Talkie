# SF-Talkie | Smart Walkie Talkie

**V1.0 UHF prototype** · Designed by Sherif Fathy

A pair of identical half-duplex analog handheld radios built around the ESP32-S3-WROOM-1 and NiceRF SA818S-U. The board is 55 × 110 mm, four layers, with a protected 1S battery interface and USB-C.

> **Engineering review only — not approved for production.** The firmware is uncompiled and untested. All 16 presets are empty and transmission is locked. Read the [engineering and safety notes](SF-Talkie/READ_ME_FIRST.md) before ordering parts, connecting a battery or testing RF.

| Front | Back |
|:---:|:---:|
| <img src="SF-Talkie/Renders/SF_Talkie_top.png" width="300" alt="Front of the SF-Talkie PCB"> | <img src="SF-Talkie/Renders/SF_Talkie_bottom.png" width="300" alt="Back of the SF-Talkie PCB"> |

## Explore the project

- [KiCad 10 project and custom libraries](SF-Talkie/KiCad/) · [Schematic PDF](SF-Talkie/Engineering/SF_Talkie.pdf)
- [ESP-IDF firmware source](SF-Talkie/Firmware/) · [Channel configuration](SF-Talkie/Firmware/main/channels.h)
- [Electrical calculations](SF-Talkie/Engineering/) · [BOM, placement and STEP assembly](SF-Talkie/Assembly/)
- [ERC and DRC results](SF-Talkie/Validation/) · [Fabrication review data](SF-Talkie/Fabrication-Review/)
- [Component references](SF-Talkie/References/) · [Assembly and prototype test procedure](SF-Talkie/READ_ME_FIRST.md)

KiCad reported zero errors and zero open connections, with three ERC and three DRC warnings. These checks do not verify radio performance, battery safety, part fit or regulatory compliance. Some mechanical models are simplified or missing. Manufacturer reference documents belong to their respective publishers.

## Open engineering warnings

[Read the six-warning review](SF-Talkie/Validation/ERC_DRC_REVIEW.md) for the pin audit, footprint comparisons, CAM evidence and closure checklist for hardware revision [85fa694](https://github.com/engsheriffathymohamed/Smart_Walkie_Talkie/commit/85fa694a91148c6ded26cf0192d60a7cb227426a). All 104 nets matched. Three ERC warnings concern power-label scope; the three footprint warnings cover U1, SW1 and J1. **Before fabrication, confirm J1 USB land tolerances and U1 thermal-pad assembly with the manufacturer.** No warnings were suppressed or fixed in this documentation update.

## Front-panel review revision

Use the [redesigned PCB](SF-Talkie/KiCad/SF_Talkie.kicad_pcb), [matching BOM](SF-Talkie/Assembly/SF_Talkie_BOM.xlsx) and [validation reports](SF-Talkie/Validation/) together. The two-sided layout has 44 front and 85 rear SMD placements. The [front-panel models](SF-Talkie/KiCad/Models/) show provisional fit, not supplier-verified parts. R16 still requires sourcing confirmation. See the [mounting dimensions and open issues](SF-Talkie/READ_ME_FIRST.md).

## Historical archives

These archives predate the integrated front-panel layout. Do not mix them with the current placement or fabrication files.

- [Earlier UHF prototype](SF_Talkie_V1.0_UHF_Prototype_Review.zip)
- [Earlier engineering snapshot](SF_Talkie_V1.0_Engineering_Review.zip)
