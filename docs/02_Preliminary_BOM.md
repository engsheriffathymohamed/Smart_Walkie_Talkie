> **Historical revision 1.0.** Superseded by 1.0B. Do not use these values, wiring, or holder dimensions for assembly. Refer to the current native sheets and GPIO map.

# Smart Walkie-Talkie V1.0 - Preliminary Bill of Materials

Designer: **SHERIF FATHY** - Status: preliminary selection (phase 4), per device. Build two.

How to read the "Checked" column:
- **Library**: a KiCad 10 symbol and footprint exist and were found on this PC.
- **Reported**: key ratings and pinout were taken from a search of the maker's datasheet, not read first-hand.
- **To select**: the part is specified by value and rating only; no part number is claimed yet.

Nothing here has been checked for stock. Supplier numbers are added when the board maker is known. Before the schematic is frozen, every pinout and land pattern is compared with the datasheet PDF.

The schematic now holds the exact part list: `bom/Smart_Walkie_Talkie_BOM.csv` is exported from it and takes precedence over this table for values and counts.

## 1. Main parts

| Ref | Function | Manufacturer | Part number | Package | Key ratings (reported) | Checked | Alternative |
|---|---|---|---|---|---|---|---|
| U1 | Controller | Espressif | ESP32-S3-WROOM-1-N8 | Module 18 x 25.5 mm | 3.0-3.6 V, 500 mA supply needed | Library, Reported | Any -N4/-N16/-R2/-R8 variant |
| U2 | FM transceiver | NiceRF | SA818S-U or SA818S-V | Module 35.6 x 19 mm, 18 pads | 3.3-5.5 V, 750 mA TX at 1 W, 60 mA RX | Reported; symbol and footprint to draw | Dorji DRA818: reported compatible, NOT assumed, must be checked pad by pad |
| U3 | Charger and power path | Texas Instruments | BQ24074RGTR | VQFN-16 3 x 3 | 4.2 V, 1.5 A max, 10.5 V input OVP, SYS 4.4 V | Library, Reported | BQ24075 (different pin 15 function and SYS voltage) |
| U4 | 3.3 V buck-boost | Texas Instruments | TPS63001DRCR | VSON-10 3 x 3 | 1.8-5.5 V in, 800 mA boost / 1.2 A buck | Library, Reported | TPS63000 (adjustable) |
| U5 | Fuel gauge | Analog Devices | MAX17048G+T10 | TDFN-8 2 x 2 | 2.5-4.5 V, 23 uA, I2C 0x36 | Reported; symbol to draw, footprint in library | Divider only (lower accuracy) |
| U6 | Mic preamp | Analog Devices | MAX4466EXK+T | SC70-5 | 2.4-5.5 V, 600 kHz GBW, 24 uA | Reported; symbol to draw | Any rail-to-rail low-noise op-amp in SC70-5 with the same pinout |
| U7 | Speaker amplifier | Diodes Inc. | PAM8302AASCR | MSOP-8 | 2.0-5.5 V, 0.95 W into 4 ohm at 3.6 V | Library, Reported | PAM8302AADCR (SO-8) |
| U8 | Battery protection | Fortune Semiconductor | DW01A | SOT-23-6 | 4.3 V over-charge, 2.4 V over-discharge | Library, Reported | TI BQ29700 family (different pinout) |
| Q1 | Protection FETs | Fortune Semiconductor | FS8205A | TSSOP-8 | Dual N, 20 V, 25 mOhm at 4.5 V | Reported; symbol to draw | Other 8205-type duals, pinout to check |
| Q2 | Reverse-polarity FET | Alpha & Omega | AO3401A | SOT-23 | P-channel, 30 V | Library; ratings to read | Any P-FET, under 60 mOhm at -2.5 V |
| Q3, Q4, Q5 | Small-signal FETs (reverse sense, transmit key, charger EN1) | Nexperia or equal | 2N7002 | SOT-23 | N-channel, 60 V | Library | BSS138 |
| U9 | USB ESD | STMicroelectronics | USBLC6-2SC6 | SOT-23-6 | 0.6 pF lines | Library, Reported | TI TPD2E2U06 |
| D1 | VBUS TVS | Littelfuse | SMF6.0A | SOD-123FL | 6 V stand-off, so a 5.5 V port does not leak through it | To select: confirm clamp voltage | |
| D701 | PTT line ESD | Nexperia | PESD5V0S1BA | SOD-323 | 5 V, bidirectional | To select: confirm ratings | |
| D1001, D1002, D1101, D1102 | Signal Schottky diodes | Diodes Inc. | BAT54WS | SOD-323 | 30 V, 200 mA | To select: confirm ratings | Any BAT54 in SOD-323 |
| F1 | VBUS fuse | - | PTC, 1.1 A hold, 6 V or more | 1206 | | To select | |
| L1 | Buck-boost inductor | Coilcraft | XAL4020-222ME | 4 x 4 x 2 mm | 2.2 uH, saturation above 1.8 A | Library footprint (XAL4020); ratings to confirm | Any 2.2 uH shielded, Isat 1.8 A or more, DCR under 60 mOhm, same land pattern |
| FB1, FB2 | Supply ferrites | Murata | BLM18PG121SN1D | 0603 | 120 ohm at 100 MHz, 2 A | To select: confirm current and DCR | |
| RT1 | Battery thermistor | Semitec | 103AT-2 | Leaded bead | 10 k at 25 degC, B 3435 | To select | Murata NCP15XH103F03RC on the board (less accurate cell temperature) |

## 2. Connectors, controls, electromechanical

| Ref | Function | Manufacturer | Part number | Checked | Notes |
|---|---|---|---|---|---|
| J1 | Antenna SMA, edge mount | Samtec | SMA-J-P-H-ST-EM1 | Library | 1.6 mm board. Amphenol 132289 footprint also in the library |
| J2 | USB-C, 16-pin USB 2.0 | Korean Hroparts | TYPE-C-31-M-12 | Library | |
| J3 | Display socket, 1 x 4, 2.54 mm, SMD | - | To select | Library has SMD socket footprints | Pin order of the display module must be checked before ordering |
| J4 | Speaker, 2-pin | JST | S2B-PH-SM4-TB | Library | |
| J5 | Debug UART, 1 x 4, 2.54 mm | - | To select | Not fitted in production | |
| BT1 | 18650 holder | Memory Protection Devices | BK-18650-PC2 | Library | Through-hole, 78.5 x 22.5 mm courtyard |
| - | Cell | Tier-one maker | 18650, 2500-3500 mAh, 5 A or more continuous | To select | IEC 62133-2 certified; length must suit the holder |
| RV1 | Volume, 10 k log, with switch | Alps Alpine | RK097 series, single, horizontal, with switch | Library footprint; ordering code to select | Switch rating must be read: it only carries the enable signal, not the load |
| SW1 | PTT, side push, SMD | Panasonic | EVQ-P7 series | To select: footprint and force to check | |
| SW2-SW4 | CH-, MENU, CH+ | C&K | PTS645 series, SMD, 6 x 6 mm | Library | |
| SW5, SW6 | BOOT, RESET | Omron | B3U-1000P | Library | |
| MK1 | Electret microphone, SMD, 4 mm | CUI Devices | CMC-4013-SMT | Library footprint; ratings to read | Sensitivity assumed -44 dBV in the calculations |
| DS1 | Display | - | 0.96 in SSD1306 module, 128 x 64, I2C, 3.3 V, 4-pin | To select | |
| LS1 | Speaker | - | 40 mm, 4 ohm, 3 W, with leads | To select | Height sets the front shell depth |
| H1-H4 | Mounting holes | - | M3, 3.2 mm | Library | |
| ANT | Antenna | - | 50 ohm SMA, for the licensed band | To select after the band is authorised | A 50 ohm 2 W dummy load is used until then |

## 3. Passives and indicators (by value; part numbers at schematic stage)

| Group | Values | Package | Rating notes |
|---|---|---|---|
| Resistors, 1 % | 0, 220, 680, 1 k, 1.13 k, 1.2 k, 1.62 k, 2.2 k, 4.7 k, 5.1 k (2, USB CC), 5.6 k, 10 k, 22 k, 100 k, 470 k, 1 M | 0402 / 0603 | |
| Trimmer RV2 | 5 k, mic level, Bourns TC33X-2-502E | 3 mm SMD | Sets deviation on the bench |
| Ceramic capacitors | 33 pF, 100 pF, 470 pF (C0G); 47 nF, 56 nF (C0G or X7R for filters); 100 nF, 1 uF, 4.7 uF, 10 uF (X5R / X7R) | 0402-0805 | 10 V or more on SYS and BAT, 16 V or more on VBUS |
| Bulk capacitors | 220 uF (RF_POWER), 100 uF (AUDIO_POWER) | Polymer or tantalum, low ESR | 6.3 V or more |
| Low-pass filter at the antenna | 2 capacitors + 1 inductor (pi), fitted as 0 ohm and open until the band is fixed | 0603 C0G / high-Q | Values from the module maker for the band |
| LEDs | Blue, green, red (2), amber, green | 0603 | About 2 mA each |
| Diodes | 2 x Schottky signal (power-enable OR) | SOD-323 | BAT54 class |
| Test points | 17 | 1.5 mm pad | |

## 4. Selection notes

- **TPS63070 and PAM8403** from the brief were considered and replaced; reasons are in `01_System_Architecture.md`, section 6.
- **SA818 and DRA818 are not treated as interchangeable.** The footprint is drawn for the SA818S from NiceRF's drawing only.
- **Custom library items to draw**: SA818S (symbol + footprint), MAX17048 (symbol), MAX4466 (symbol), FS8205A (symbol), display module (footprint).
