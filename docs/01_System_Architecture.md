> **Historical revision 1.0.** Superseded by 1.0B. Do not use these values, wiring, or holder dimensions for assembly. Refer to the current native sheets and GPIO map.

# Smart Walkie-Talkie V1.0 - System Architecture

Designer: **SHERIF FATHY** - Hardware revision 1.0 - Status: preliminary architecture (phases 1 to 3)

Half-duplex analog FM handheld. An ESP32-S3 configures and supervises a self-contained FM voice transceiver module; the audio path stays analog from microphone to module and from module to speaker.

## 1. Reference image

No image reached this project (the chat carried no attachment). The mechanical arrangement below follows the written description only: antenna upper-left, volume knob top centre, PTT upper-right side, display upper centre, channel buttons below it, speaker lower front, 18650 cell vertical on the back, USB-C at the bottom edge.

## 2. Block diagram

```mermaid
flowchart LR
    USB[USB-C 5 V] --> PROT[PTC fuse + TVS + ESD]
    PROT --> CHG[BQ24074 charger + power path]
    CELL[18650 cell in holder] --> REV[Reverse-polarity FET]
    REV --> PCM[DW01A + FS8205A protection]
    PCM --> BAT((BAT_RAW))
    BAT <--> CHG
    BAT --> FG[MAX17048 fuel gauge]
    CHG --> SYS((SYS_POWER 3.3-4.4 V))
    SYS --> BB[TPS63001 buck-boost]
    BB --> V33((MCU_3V3))
    SYS --> FB1[Ferrite + bulk] --> RFP((RF_POWER))
    SYS --> FB2[Ferrite + bulk] --> AUP((AUDIO_POWER))
    V33 --> MCU[ESP32-S3-WROOM-1]
    RFP --> RF[SA818S FM transceiver]
    RF --- LPF[Low-pass filter] --- ANT[SMA antenna]
    MIC[Electret mic] --> PRE[MAX4466 preamp + band-pass] --> PAD[Level pad + trimmer] --> RF
    RF --> VOL[10 k log volume control] --> AMP[PAM8302A class-D] --> SPK[4 ohm speaker]
    AUP --> AMP
    MCU -- UART1 9600 --> RF
    MCU -- PTT / PD / squelch --> RF
    MCU -- amp enable --> AMP
    MCU -- I2C --> OLED[SSD1306 OLED]
    MCU -- I2C --> FG
    BTN[PTT, CH+, CH-, MENU] --> MCU
    USB -- D+ / D- --> MCU
```

## 3. Subsystems and the part chosen for each

| # | Subsystem | Choice | Why |
|---|---|---|---|
| 1 | Controller | ESP32-S3-WROOM-1 | Native USB for programming and logs, enough ADC1 pins, KiCad symbol and footprint exist. Wi-Fi and Bluetooth off in radio operation. |
| 2 | RF transceiver | NiceRF SA818S (U or V variant chosen after the frequency is authorised) | Documented FM voice module with UART set-up, squelch, CTCSS/CDCSS, 0.5 W / 1 W. |
| 3 | Antenna interface | Edge-mount SMA, 50 ohm microstrip, pi low-pass footprint | The module maker recommends a low-pass filter at the antenna pin. |
| 4 | Mic preamp | MAX4466, gain 11, then a pad to 10 mV | Lifts the capsule signal above RF pickup, then matches the module's 10 mV input. |
| 5 | Audio filtering | 340 Hz high-pass, 3.4 kHz low-pass, twice | Voice band only; limits over-deviation by out-of-band energy. |
| 6 | Speaker amplifier | PAM8302A mono class-D, bridge-tied | One speaker needs one channel; shutdown pin gives mute and 1 uA standby. Replaces the stereo PAM8403 candidate. |
| 7 | Speaker | 40 mm, 4 ohm, on a 2-pin JST PH | About 0.9 W at 3.6 V; the 3 W rating is headroom, not output. |
| 8 | PTT | Side button in series with the transmit FET | Transmit needs the button physically pressed AND firmware agreement. |
| 9 | Display | 0.96 in SSD1306 I2C module on an SMD socket | Replaceable; SMD socket keeps pins clear of the battery holder behind. |
| 10 | Volume | 10 k log potentiometer with switch (Alps RK097 class) | Analog control is silent and works with any module firmware; the switch is the power switch. |
| 11 | Channel keys | CH+, CH-, MENU tactile buttons | |
| 12 | Battery | One 18650 in an MPD BK-18650-PC2 holder | Through-hole holder for drop strength. |
| 13 | USB-C | 16-pin USB 2.0 receptacle, two 5.1 k CC resistors | 5 V sink only. |
| 14 | Battery protection | Reverse-polarity FET pair, then DW01A + FS8205A | Over-charge, over-discharge, over-current, short circuit, on the board, so an unprotected cell is safe. |
| 15 | Power path | BQ24074 | Runs the radio from USB while charging; battery supplements on transmit peaks. |
| 16 | Regulation | TPS63001 fixed 3.3 V buck-boost | Holds 3.3 V over the whole 3.0-4.4 V of SYS. Replaces the TPS63070 candidate, which is built for 2-16 V inputs and comes only in a hot-rod package. |
| 17 | Battery monitor | MAX17048 fuel gauge plus an ADC divider cross-check | |
| 18 | Programming | Native USB, UART0 header, BOOT and RESET buttons | |
| 19 | Indicators | Blue power, green RX, red TX, red low battery, amber charging, green USB-good | |
| 20 | Test points | 17 labelled pads, section 20 of the brief | No pad on the RF line: RF is measured at the SMA. |

## 4. Power rails

| Rail | Source | Range | Peak load | Feeds |
|---|---|---|---|---|
| USB_5V | USB-C after fuse and TVS | 4.5-5.5 V | 1.0 A (ILIM mode) | Charger input |
| BAT_RAW | Cell after protection | 2.4-4.2 V | 0.9 A | Charger BAT pin, fuel gauge |
| SYS_POWER | BQ24074 OUT | 3.3-4.4 V | 1.2 A | Everything below |
| MCU_3V3 | TPS63001 | 3.3 V | 0.4 A | ESP32, OLED, mic preamp (RC filtered), logic pull-ups |
| RF_POWER | SYS through ferrite, 220 uF + 10 uF + 100 nF + 100 pF | 3.3-4.4 V | 0.75 A | SA818S pin 8 |
| AUDIO_POWER | SYS through ferrite, 100 uF + 1 uF | 3.3-4.4 V | 0.41 A | PAM8302A |

The RF module runs straight from SYS: its 3.3-5.5 V supply range covers SYS, and a regulator in that path would only add drop when the cell is low. This must be confirmed against the SA818S datasheet PDF first-hand, and against the older SA818 (3.3-4.5 V) if that variant is ever fitted.

## 5. Fail-safe behaviour

| Condition | What the hardware does without firmware |
|---|---|
| Reset, boot, flashing | PD pulled low: module asleep. PTT pulled high: receive. Amplifier enable pulled low: muted. |
| Firmware hang | Watchdog reset, which returns to the row above. PTT also needs the button held. |
| PTT button released | Transmit FET loses its ground: module returns to receive regardless of the MCU pin. |
| USB only, no cell | Power path runs the system from USB. |
| Cell reversed | Reverse FET stays off; nothing downstream sees the cell. |
| Cell over-discharged | DW01A opens at 2.4 V; firmware has already shut down at 3.3 V loaded. |
| Power switch off | Buck-boost disabled after firmware releases its hold line; module asleep. Charging still works. |

## 6. Departures from the brief, with reasons

1. TPS63070 replaced by TPS63001 (section 3, row 16).
2. PAM8403 replaced by PAM8302A (row 6).
3. No separate RF regulator (section 4).
4. Transmit power is strapped to 0.5 W by a resistor to ground on the module's H/L pin. 1 W needs a deliberate hardware change. The H/L pin is never driven high.
5. Low-battery LED is driven by the fuel gauge alert output and the blue power LED by the 3.3 V rail, because the module has no spare pins once GPIO35-37 are kept free for every ESP32-S3-WROOM-1 memory variant.

## 7. Hierarchical sheets

| Page | Sheet | File |
|---|---|---|
| 1 | System Overview | `Smart_Walkie_Talkie.kicad_sch` |
| 2 | ESP32-S3 Controller | `02_esp32s3_controller.kicad_sch` |
| 3 | RF Transceiver | `03_rf_transceiver.kicad_sch` |
| 4 | Antenna Interface | `04_antenna_interface.kicad_sch` |
| 5 | Microphone Preamplifier | `05_microphone_preamp.kicad_sch` |
| 6 | Audio Power Amplifier | `06_audio_power_amp.kicad_sch` |
| 7 | PTT and User Controls | `07_ptt_user_controls.kicad_sch` |
| 8 | OLED Display | `08_oled_display.kicad_sch` |
| 9 | USB Type-C Interface | `09_usb_type_c.kicad_sch` |
| 10 | Battery Charger and Protection | `10_charger_protection.kicad_sch` |
| 11 | Voltage Regulators | `11_voltage_regulators.kicad_sch` |
| 12 | Battery Monitoring | `12_battery_monitoring.kicad_sch` |
| 13 | Status Indicators | `13_status_indicators.kicad_sch` |
| 14 | Programming and Test Points | `14_programming_test_points.kicad_sch` |
