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

## Archives

- [Current V1.0 UHF prototype review package](SF_Talkie_V1.0_UHF_Prototype_Review.zip)
- [Earlier engineering review snapshot](SF_Talkie_V1.0_Engineering_Review.zip) — superseded by the current package.
