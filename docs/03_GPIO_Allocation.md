# Smart Walkie-Talkie V1.0 - GPIO Allocation

Designer: **SHERIF FATHY** - Module: ESP32-S3-WROOM-1 (any memory variant)

Module pin numbers were read from the KiCad 10 symbol `RF_Module:ESP32-S3-WROOM-1`. Pin capabilities are from the Espressif datasheet and hardware design guidelines as reported by search; they are re-checked first-hand when the controller sheet is drawn.

## 1. Allocation

| GPIO | Module pin | Net | Direction | Function | Boot-time state and notes |
|---|---|---|---|---|---|
| EN | 3 | ESP_EN | in | Reset | 10 k pull-up, 1 uF to ground, RESET button |
| 0 | 27 | ESP_BOOT | in | Boot strap | 10 k pull-up, BOOT button to ground |
| 1 | 39 | BAT_ADC | analog in | Battery divider 1 M / 470 k | ADC1_CH0 |
| 2 | 38 | CC1_ADC | analog in | CC1 monitor after R903 | ADC1_CH1, not thermistor |
| 3 | 15 | - | - | Strap (JTAG source) | Not connected, test pad only |
| 4 | 4 | CC2_ADC | analog in | CC2 monitor after R904 | ADC1_CH3 |
| 5 | 5 | CHG_STAT_N | in | BQ24074 CHG, open drain, low = charging | 100 k pull-up to 3V3 |
| 6 | 6 | RF_AUDIO_N | in | Active low audio request from U2.1 | Level translated by U10B |
| 7 | 7 | RF_PD | out | SA818S PD, high = awake | 100 k pull-down: module asleep until firmware wakes it |
| 8 | 12 | I2C_SDA | bidir | OLED, fuel gauge | 4.7 k pull-up |
| 9 | 17 | I2C_SCL | out | OLED, fuel gauge | 4.7 k pull-up |
| 10 | 18 | BTN_PTT_N | in | PTT button, low = pressed | 10 k pull-up, 100 nF; also the source of the transmit FET |
| 11 | 19 | BTN_UP_N | in | Channel up | 10 k pull-up, 100 nF |
| 12 | 20 | BTN_DOWN_N | in | Channel down | 10 k pull-up, 100 nF |
| 13 | 21 | BTN_MENU_N | in | Menu | 10 k pull-up, 100 nF |
| 14 | 22 | PWR_SW_SENSE | analog in | Power switch at two thirds of SYS | ADC2; use calibrated thresholds, Wi-Fi off |
| 15 | 8 | RF_PTT_REQ | out | High = transmit request to the transmit FET gate | 100 k pull-down + 10 k / 100 nF filter: receive by default |
| 16 | 9 | RF_HL_OD | open drain | Option only (resistor not fitted): low = 0.5 W | Never driven high. Default strap: 0 ohm to ground = 0.5 W |
| 17 | 10 | RF_UART_TX | out | UART1 TX to SA818S RXD (pin 16) | 9600 8N1 |
| 18 | 11 | RF_UART_RX | in | UART1 from U2.17 | Level translated by U10A |
| 19 | 13 | USB_D_N | bidir | Native USB D- | |
| 20 | 14 | USB_D_P | bidir | Native USB D+ | |
| 21 | 23 | PWR_HOLD | out | Keeps the 3.3 V regulator enabled after the switch opens | Diode-OR with the switch, 1 M pull-down |
| 35, 36, 37 | 28, 29, 30 | - | - | Reserved | Used inside the module on octal-memory variants: not connected |
| 38 | 31 | AMP_EN | out | PAM8302A shutdown pin, high = amplifier on | 100 k pull-down: muted by default |
| 39 | 32 | CHG_PGOOD_N | in | BQ24074 PGOOD, low = USB power good | 100 k pull-up |
| 40 | 33 | FG_ALRT_N | in | MAX17048 alert, low = low battery; also drives the low-battery LED | 100 k pull-up |
| 41 | 34 | CHG_EN1 | out | Active high, non-inverted | 10 k pull-down; USB100 at startup |
| 42 | 35 | CHG_EN2 | out | Input-current mode bit 2 | 10 k pull-down; USB100 at startup |
| 43 | 37 | DBG_UART_TX | out | UART0 TX, debug header and test pad | |
| 44 | 36 | DBG_UART_RX | in | UART0 RX, debug header and test pad | |
| 45 | 26 | - | - | Strap (flash voltage) | Not connected: must stay low at reset |
| 46 | 16 | - | - | Strap (boot mode / ROM log) | Not connected: must stay low at reset |
| 47 | 24 | LED_TX | out | Red LED, high = on | |
| 48 | 25 | LED_RX | out | Green LED, high = on | |

Used: 29 of 36 module GPIOs. Free: none outside the reserved and strap pins, which is why the blue power LED sits on the 3.3 V rail and the low-battery LED on the fuel-gauge alert line.

## 2. Compatibility checks

| Check | Result |
|---|---|
| ADC allocation | GPIO1/2/4 on ADC1, GPIO14 on ADC2. Keep Wi-Fi off. |
| USB on GPIO19 / GPIO20 | Yes, nothing else on them. |
| UART0 on GPIO43 / GPIO44 | Yes, debug only. |
| Strap pins GPIO0, 3, 45, 46 | GPIO0 has only its pull-up and button. GPIO3, 45, 46 carry nothing. |
| Octal-memory pins GPIO35-37 | Unused, so N4, N8, N16, R2, R8 variants all fit. |
| Startup | Hold module asleep. R304 must remain DNP for this revision. |
| Pin current | LEDs below 2 mA each. |

## 3. Revision 1.0B interfaces

The protected pack NTC terminates only at U3 TS. GPIO2 now measures CC1. GPIO4 measures CC2. The U10 buffers translate incoming radio signals. Drive UART TX low before putting U2 to sleep. Keep R304 unpopulated. GPIO41 now drives EN1 directly. EN2/EN1 modes: 00 USB100, 01 USB500, 10 programmed limit, 11 suspend. Validate source permission and enumeration before raising the limit. Do not use an older firmware pin map.

## 4. Firmware pin map (must match the schematic)

```c
// Smart Walkie-Talkie V1.0 - SHERIF FATHY - pin map, hardware revision 1.0B
#define PIN_BAT_ADC        1
#define PIN_CC1_ADC   2
#define PIN_CC2_ADC   4
#define PIN_CHG_STAT_N     5
#define PIN_RF_AUDIO_N          6
#define PIN_RF_PD          7
#define PIN_I2C_SDA        8
#define PIN_I2C_SCL        9
#define PIN_BTN_PTT_N      10
#define PIN_BTN_UP_N       11
#define PIN_BTN_DOWN_N     12
#define PIN_BTN_MENU_N     13
#define PIN_PWR_SW_SENSE   14
#define PIN_RF_PTT_REQ     15
#define PIN_RF_HL_OD       16   // option, open drain only, never drive high
#define PIN_RF_UART_TX     17
#define PIN_RF_UART_RX     18
#define PIN_PWR_HOLD       21
#define PIN_AMP_EN         38
#define PIN_CHG_PGOOD_N    39
#define PIN_FG_ALRT_N      40
#define PIN_CHG_EN1    41   // high = charger EN1 high
#define PIN_CHG_EN2        42
#define PIN_DBG_UART_TX    43
#define PIN_DBG_UART_RX    44
#define PIN_LED_TX         47
#define PIN_LED_RX         48
```
