"""Smart Walkie-Talkie V1.0 - preliminary electrical calculations.

Run with any Python 3 (standard library only). Writes
docs/04_Power_Budget_and_Calculations.md next to this folder.

Every input carries its origin:
  [D] datasheet value as reported by a search of the maker's datasheet;
      it must be re-read first-hand from the PDF before the schematic is frozen
  [E] engineering estimate, to be replaced by a measurement on the prototype
Results are CALCULATED only. Nothing here is simulated or measured.

Designer: SHERIF FATHY
"""
from math import exp, log, pi, sqrt
from pathlib import Path

# ---------------------------------------------------------------- inputs
CELL_CAPACITY_MAH = 3000.0          # [E] 18650, 2500-3500 mAh allowed
USABLE_FRACTION = 0.85              # [E] down to the 3.3 V loaded cut-off
V_CELL_NOMINAL = 3.7
V_SYS_USB = 4.4                     # [D] BQ24074 OUT regulation with USB present
V_3V3 = 3.3
BUCK_BOOST_EFFICIENCY = 0.90        # [E] TPS63001 at 50-400 mA ([D] "up to 96 %")

RF_TX_HIGH_MA = 750.0               # [D] SA818S, 1 W, upper figure of 650-750 mA
RF_TX_LOW_MA = 550.0                # [D] SA818S, 0.5 W, upper figure of 450-550 mA
RF_RX_MA = 60.0                     # [D] SA818S receive
RF_SLEEP_MA = 0.001                 # [D] SA818S PD low
RF_MIN_SUPPLY_V = 3.3               # [D] SA818S supply range 3.3-5.5 V

ESP_ACTIVE_MA = 45.0                # [D] ESP32-S3 modem-sleep, 80 MHz: 22-47.3 mA
ESP_WIFI_PEAK_MA = 355.0            # [D] 802.11b 1 Mbps TX peak (config mode only)
ESP_LIGHT_SLEEP_MA = 0.24           # [E] light sleep, to confirm in the datasheet
OLED_TYPICAL_MA = 10.0              # [E] SSD1306 0.96 in, about half the pixels lit
OLED_MAX_MA = 20.0                  # [E]
LED_MA = 2.0
MISC_3V3_MA = 1.5                   # [E] pull-ups, mic bias, preamp, fuel gauge
AMP_QUIESCENT_MA = 4.0              # [D] PAM8302A
AMP_EFFICIENCY = 0.85               # [D] PAM8302A
SPEECH_AVERAGE_W = 0.30             # [E] average speaker power at a loud setting

OFF_STATE_UA = {                    # switch off, battery fitted
    "BQ24074 battery pin leakage": 10.0,    # [E] to confirm
    "DW01A protection IC": 3.0,             # [D]
    "MAX17048 hibernate": 3.0,              # [D]
    "SA818S power-down": 1.0,               # [D]
    "PAM8302A shutdown": 1.0,               # [D]
    "TPS63001 shutdown": 1.0,               # [E]
    "Battery ADC divider 1M + 470k": 4.2 / 1.47,
    "Reverse-polarity gate pull 1M": 3.7,
}

SERIES_RESISTANCE_MOHM = {          # cell to RF module supply pin
    "18650 cell internal": 45.0,            # [E]
    "Holder contacts": 20.0,                # [E]
    "Reverse-polarity P-FET": 45.0,         # [E] candidate AO3401A class
    "FS8205A protection FETs (2 in series)": 50.0,   # [D] 25 mOhm each at 4.5 V
    "BQ24074 battery FET": 100.0,           # [E] to confirm in the datasheet
    "Ferrite bead": 30.0,                   # [E]
    "Copper": 20.0,                         # [E]
}

CHARGE_K_ISET = 890.0               # [D] A*ohm
CHARGE_K_ILIM = 1610.0              # [D] A*ohm, typical
R_ISET = 1130.0                     # chosen, E96
R_ILIM = 1620.0                     # chosen, E96
V_USB = 5.0
THETA_JA_CHARGER = 44.5             # [D] degC/W, RGT package
NTC_R25 = 10000.0
NTC_BETA = 3435.0                   # [E] 103AT class thermistor
TS_CURRENT_A = 75e-6                # [D] BQ24074 TS bias current
TS_COLD_V = 2.1                     # [D]
TS_HOT_V = 0.3                      # [E] to confirm in the datasheet

MIC_SENSITIVITY_DBV = -44.0         # [E] typical electret, dBV at 94 dB SPL
RF_MIC_INPUT_MV = 10.0              # [D] SA818S MIC sensitivity
RF_AF_OUT_MV = 700.0                # [D] SA818S AF output, 200 ohm source
PREAMP_RF, PREAMP_RG = 100e3, 10e3
PREAMP_CG, PREAMP_CF = 47e-9, 470e-12
PAD_SERIES, PAD_SHUNT, PAD_CAP = 5.6e3, 1.0e3, 56e-9
PREAMP_GBW = 600e3                  # [D] MAX4466
AMP_GAIN = 15.0                     # [D] PAM8302A 23.5 dB
AMP_INPUT_OHM = 10e3                # [D]
VOLUME_POT_OHM, VOLUME_SERIES_OHM = 10e3, 22e3
SPEAKER_OHM = 4.0
AMP_P_1PCT_3V6 = 0.95               # [D] W into 4 ohm at 3.6 V, 1 % THD
AMP_P_10PCT_3V6 = 1.25              # [D]

STACK_H_MM, STACK_ER, STACK_T_MM = 0.2104, 4.4, 0.035   # [D] JLC04161H-7628, L1 over L2


# ---------------------------------------------------------------- helpers
def from_battery(ma_at_3v3, v_battery=V_CELL_NOMINAL):
    """Battery current that feeds a 3.3 V load through the buck-boost."""
    return ma_at_3v3 * V_3V3 / (v_battery * BUCK_BOOST_EFFICIENCY)


def microstrip_z0(width, height=STACK_H_MM, thickness=STACK_T_MM, er=STACK_ER):
    """Hammerstad-Jensen with the usual strip-thickness width correction."""
    effective = width + thickness / pi * (1 + log(2 * height / thickness))
    u = effective / height
    if u >= 1:
        e_eff = (er + 1) / 2 + (er - 1) / 2 / sqrt(1 + 12 / u)
        return 120 * pi / (sqrt(e_eff) * (u + 1.393 + 0.667 * log(u + 1.444)))
    e_eff = (er + 1) / 2 + (er - 1) / 2 * (1 / sqrt(1 + 12 / u) + 0.04 * (1 - u) ** 2)
    return 60 / sqrt(e_eff) * log(8 / u + u / 4)


def width_for(z_target):
    low, high = 0.05, 2.0
    for _ in range(60):
        middle = (low + high) / 2
        if microstrip_z0(middle) > z_target:
            low = middle
        else:
            high = middle
    return (low + high) / 2


def differential_z(width, gap):
    return 2 * microstrip_z0(width) * (1 - 0.48 * exp(-0.96 * gap / STACK_H_MM))


def ipc2221_width_mm(amps, rise_c=10.0, copper_oz=1.0, external=True):
    k = 0.048 if external else 0.024
    area_mil2 = (amps / (k * rise_c ** 0.44)) ** (1 / 0.725)
    return area_mil2 / (1.378 * copper_oz) * 0.0254


def trace_mohm(length_mm, width_mm, thickness_mm=0.035):
    return 1.72e-8 * (length_mm / 1000) / (width_mm / 1000 * thickness_mm / 1000) * 1000


def ntc_temperature_c(resistance):
    kelvin = 1 / (1 / 298.15 + log(resistance / NTC_R25) / NTC_BETA)
    return kelvin - 273.15


def corner_hz(resistance, capacitance):
    return 1 / (2 * pi * resistance * capacitance)


# ---------------------------------------------------------------- calculations
def calculate():
    r = {}
    logic_ma = ESP_ACTIVE_MA + OLED_TYPICAL_MA + LED_MA + MISC_3V3_MA
    logic_from_battery = from_battery(logic_ma)
    amp_ma = AMP_QUIESCENT_MA + SPEECH_AVERAGE_W / AMP_EFFICIENCY / V_CELL_NOMINAL * 1000
    r["modes"] = {
        "Off (switch off)": sum(OFF_STATE_UA.values()) / 1000,
        "Listening, power save (display off, MCU light sleep)":
            RF_RX_MA + from_battery(ESP_LIGHT_SLEEP_MA + MISC_3V3_MA),
        "Receive idle (display on, squelch closed)": RF_RX_MA + logic_from_battery,
        "Receive with audio (0.30 W average)": RF_RX_MA + logic_from_battery + from_battery(LED_MA) + amp_ma,
        "Transmit 0.5 W": RF_TX_LOW_MA + logic_from_battery + from_battery(LED_MA),
        "Transmit 1 W": RF_TX_HIGH_MA + logic_from_battery + from_battery(LED_MA),
    }
    r["logic_ma"] = logic_ma
    r["logic_peak_ma"] = ESP_WIFI_PEAK_MA + OLED_MAX_MA + 3 * LED_MA + MISC_3V3_MA
    usable = CELL_CAPACITY_MAH * USABLE_FRACTION
    m = r["modes"]
    profile_display = (0.05 * m["Transmit 0.5 W"] + 0.05 * m["Receive with audio (0.30 W average)"]
                       + 0.90 * m["Receive idle (display on, squelch closed)"])
    profile_save = (0.05 * m["Transmit 0.5 W"] + 0.05 * m["Receive with audio (0.30 W average)"]
                    + 0.90 * m["Listening, power save (display off, MCU light sleep)"])
    r["runtime"] = {
        "5/5/90 duty, display always on": (profile_display, usable / profile_display),
        "5/5/90 duty, power save while listening": (profile_save, usable / profile_save),
        "Continuous receive idle": (m["Receive idle (display on, squelch closed)"],
                                    usable / m["Receive idle (display on, squelch closed)"]),
        "Continuous transmit 0.5 W (not a permitted duty)": (m["Transmit 0.5 W"], usable / m["Transmit 0.5 W"]),
    }
    r["off_years"] = CELL_CAPACITY_MAH / m["Off (switch off)"] / 8760

    total_mohm = sum(SERIES_RESISTANCE_MOHM.values())
    r["series_mohm"] = total_mohm
    r["drop"] = {}
    for label, rf_ma in (("0.5 W", RF_TX_LOW_MA), ("1 W", RF_TX_HIGH_MA)):
        amps = (rf_ma + logic_from_battery) / 1000
        drop = amps * total_mohm / 1000
        r["drop"][label] = (amps, drop, RF_MIN_SUPPLY_V + drop)

    i_charge = CHARGE_K_ISET / R_ISET
    i_limit = CHARGE_K_ILIM / R_ILIM
    r["charge"] = {"i_charge": i_charge, "i_limit": i_limit}
    idle_a = m["Receive idle (display on, squelch closed)"] / 1000
    cases = {}
    for label, input_a in (("USB 500 mA mode", 0.5), ("ILIM mode (source advertises 1.5 A or more)", i_limit)):
        charge_a = min(i_charge, input_a - idle_a)
        loss = (V_USB - V_SYS_USB) * input_a + (V_SYS_USB - 3.0) * charge_a
        hours = CELL_CAPACITY_MAH * 0.8 / (charge_a * 1000) + 1.0
        cases[label] = (charge_a, loss, loss * THETA_JA_CHARGER, hours)
    r["charge"]["cases"] = cases
    r["ntc"] = {"cold_c": ntc_temperature_c(TS_COLD_V / TS_CURRENT_A),
                "hot_c": ntc_temperature_c(TS_HOT_V / TS_CURRENT_A),
                "cold_ohm": TS_COLD_V / TS_CURRENT_A, "hot_ohm": TS_HOT_V / TS_CURRENT_A}

    # 3.3 V buck-boost, 2.2 uH, 1.25 MHz minimum switching frequency
    inductance, frequency, load = 2.2e-6, 1.25e6, r["logic_peak_ma"] / 1000
    boost_vin = 3.0
    boost_duty = (V_3V3 - boost_vin) / V_3V3
    boost_input = V_3V3 * load / (BUCK_BOOST_EFFICIENCY * boost_vin)
    boost_ripple = boost_vin * boost_duty / (frequency * inductance)
    buck_duty = V_3V3 / V_SYS_USB
    buck_ripple = (V_SYS_USB - V_3V3) * buck_duty / (frequency * inductance)
    effective_c = 12e-6     # [E] 2 x 10 uF after DC bias
    r["regulator"] = {
        "load": load,
        "boost_peak": boost_input + boost_ripple / 2, "boost_ripple": boost_ripple,
        "buck_peak": load + buck_ripple / 2, "buck_ripple": buck_ripple,
        "buck_vripple_mv": (buck_ripple / (8 * frequency * effective_c) + buck_ripple * 0.005) * 1000,
        "boost_vripple_mv": load * boost_duty / (frequency * effective_c) * 1000,
        "loss_w": V_3V3 * load * (1 / BUCK_BOOST_EFFICIENCY - 1),
    }

    mic_mv = 10 ** (MIC_SENSITIVITY_DBV / 20) * 1000
    gain = 1 + PREAMP_RF / PREAMP_RG
    pad = PAD_SHUNT / (PAD_SERIES + PAD_SHUNT)
    r["mic"] = {
        "mic_mv_94db": mic_mv, "gain": gain, "gain_db": 20 * log(gain, 10),
        "preamp_out_mv": mic_mv * gain, "pad": pad, "to_module_mv": mic_mv * gain * pad,
        "highpass_hz": corner_hz(PREAMP_RG, PREAMP_CG), "lowpass_hz": corner_hz(PREAMP_RF, PREAMP_CF),
        "pad_lowpass_hz": corner_hz(PAD_SERIES * PAD_SHUNT / (PAD_SERIES + PAD_SHUNT), PAD_CAP),
        "closed_loop_bw_hz": PREAMP_GBW / gain,
        "clip_input_mv": (V_3V3 - 0.2) / (2 * sqrt(2)) / gain * 1000,
        "bias_v": V_3V3 - (1000 + 2200) * 0.0004,
    }
    r["mic"]["clip_spl_db"] = 94 + 20 * log(r["mic"]["clip_input_mv"] / mic_mv, 10)

    wiper_load = VOLUME_POT_OHM * AMP_INPUT_OHM / (VOLUME_POT_OHM + AMP_INPUT_OHM)
    amp_in_mv = RF_AF_OUT_MV * wiper_load / (VOLUME_SERIES_OHM + 200 + wiper_load)
    out_v = amp_in_mv / 1000 * AMP_GAIN
    r["audio"] = {
        "amp_in_mv": amp_in_mv, "out_vrms": out_v, "out_w": out_v ** 2 / SPEAKER_OHM,
        "ideal_btl_w": {v: v ** 2 / (2 * SPEAKER_OHM) for v in (3.3, 3.6, 4.2, 4.4)},
        "scaled_1pct_w": {v: AMP_P_1PCT_3V6 * (v / 3.6) ** 2 for v in (3.3, 3.6, 4.2, 4.4)},
        "peak_supply_ma": AMP_P_10PCT_3V6 / AMP_EFFICIENCY / 3.6 * 1000,
        "loss_w": AMP_P_1PCT_3V6 * (1 / AMP_EFFICIENCY - 1),
    }

    top, bottom, cap = 1.0e6, 470e3, 100e-9
    r["divider"] = {
        "ratio": bottom / (top + bottom), "v_at_4v2": 4.2 * bottom / (top + bottom),
        "v_at_3v0": 3.0 * bottom / (top + bottom), "current_ua": 4.2 / (top + bottom) * 1e6,
        "filter_hz": corner_hz(top * bottom / (top + bottom), cap),
        "ratio_tolerance_pct": 2 * 1.0 * top / (top + bottom),
    }

    bus_pf = 50.0       # [E] MCU pin + OLED module + gauge + about 60 mm of track + socket
    r["i2c"] = {"r_min": (V_3V3 - 0.4) / 0.003, "r_max_400k": 300e-9 / (0.8473 * bus_pf * 1e-12),
                "r_max_100k": 1000e-9 / (0.8473 * bus_pf * 1e-12), "bus_pf": bus_pf,
                "rise_ns_4k7": 0.8473 * 4700 * bus_pf * 1e-12 * 1e9}

    r["leds"] = [
        ("TX red", V_3V3, 2.0, 680), ("RX green (yellow-green)", V_3V3, 2.1, 680),
        ("Power blue", V_3V3, 2.9, 220), ("Low battery red", V_3V3, 2.0, 680),
        ("Charging amber (from SYS 4.4 V)", V_SYS_USB, 2.0, 1200),
        ("USB power good green (from SYS 4.4 V)", V_SYS_USB, 2.1, 1200),
    ]

    w50 = width_for(50.0)
    r["rf"] = {"w50": w50, "z_at_jlc_width": microstrip_z0(0.3586), "z_usb": differential_z(0.2474, 0.1501),
               "z_usb_single": microstrip_z0(0.2474)}
    r["traces"] = {amps: (ipc2221_width_mm(amps), ipc2221_width_mm(amps, external=False, copper_oz=0.5))
                   for amps in (0.5, 1.0, 1.5, 2.0)}
    r["trace_mohm_1mm"] = trace_mohm(30, 1.0)
    r["thermal"] = {
        "rf_tx_low_w": V_CELL_NOMINAL * RF_TX_LOW_MA / 1000 - 0.5,
        "rf_tx_high_w": V_CELL_NOMINAL * RF_TX_HIGH_MA / 1000 - 1.0,
    }
    return r


# ---------------------------------------------------------------- report
def report(r):
    lines = []
    add = lines.append
    add("# Smart Walkie-Talkie V1.0 - Power Budget and Electrical Calculations")
    add("")
    add("Designer: **SHERIF FATHY** - Preliminary, generated by `tools/engineering_calcs.py`.")
    add("")
    add("**Status of every number here: CALCULATED**, except section 15, which is SIMULATED. Nothing is measured.")
    add("Inputs marked [D] are datasheet values as reported by a search of the maker's datasheet and must be "
        "re-read first-hand from the PDF before the schematic is frozen. Inputs marked [E] are estimates to be "
        "replaced by prototype measurements.")
    add("")
    add("## 1. Current by operating mode (from the cell, 3.7 V nominal)")
    add("")
    add(f"3.3 V rail in normal use: {r['logic_ma']:.1f} mA (ESP32-S3 radio off {ESP_ACTIVE_MA:.0f} mA [D], "
        f"OLED {OLED_TYPICAL_MA:.0f} mA [E], LED {LED_MA:.0f} mA, other {MISC_3V3_MA} mA [E]). "
        f"Referred to the cell: I_cell = I_3V3 x 3.3 / (V_cell x {BUCK_BOOST_EFFICIENCY}).")
    add("")
    add("| Mode | Cell current |")
    add("|---|---|")
    for mode, ma in r["modes"].items():
        add(f"| {mode} | {ma * 1000:.0f} uA |" if ma < 1 else f"| {mode} | {ma:.0f} mA |")
    add("")
    add(f"3.3 V rail worst-case peak (Wi-Fi configuration mode only): {r['logic_peak_ma']:.0f} mA. "
        "Wi-Fi and Bluetooth stay off in radio operation.")
    add("")
    add("Off-state contributors (uA): " + ", ".join(f"{k} {v:.1f}" for k, v in OFF_STATE_UA.items()) + ".")
    add(f"Shelf drain alone would take {r['off_years']:.0f} years to empty the cell, so cell self-discharge dominates.")
    add("")
    add(f"## 2. Battery runtime ({CELL_CAPACITY_MAH:.0f} mAh cell, {USABLE_FRACTION * 100:.0f} % usable [E])")
    add("")
    add("| Use profile | Average current | Runtime |")
    add("|---|---|---|")
    for profile, (ma, hours) in r["runtime"].items():
        add(f"| {profile} | {ma:.0f} mA | {hours:.1f} h |")
    add("")
    add("## 3. Battery path voltage drop in transmit")
    add("")
    add("| Element | mOhm |")
    add("|---|---|")
    for element, mohm in SERIES_RESISTANCE_MOHM.items():
        add(f"| {element} | {mohm:.0f} |")
    add(f"| **Total** | **{r['series_mohm']:.0f}** |")
    add("")
    add("| Transmit power | Cell current | Drop to RF pin | Lowest cell voltage that keeps the RF pin at 3.3 V |")
    add("|---|---|---|---|")
    for label, (amps, drop, minimum) in r["drop"].items():
        add(f"| {label} | {amps:.2f} A | {drop * 1000:.0f} mV | {minimum:.2f} V |")
    add("")
    add("Consequence: firmware refuses to start a transmission below these loaded cell voltages "
        "(plus 50 mV margin), and the RF module is fed from SYS directly: its 3.3-5.5 V range [D] covers "
        "the 3.3-4.4 V of SYS, so no extra RF regulator is used and none of its loss is added.")
    add("")
    add("## 4. Charger (BQ24074)")
    add("")
    c = r["charge"]
    add(f"- Fast charge: I_CHG = K_ISET / R_ISET = {CHARGE_K_ISET:.0f} / {R_ISET:.0f} = **{c['i_charge'] * 1000:.0f} mA** "
        f"({c['i_charge'] * 1000 / CELL_CAPACITY_MAH:.2f} C for a {CELL_CAPACITY_MAH:.0f} mAh cell).")
    add(f"- Input limit in ILIM mode: I_IN = K_ILIM / R_ILIM = {CHARGE_K_ILIM:.0f} / {R_ILIM:.0f} = **{c['i_limit'] * 1000:.0f} mA**. "
        "Default at power-up is the 500 mA USB mode.")
    add("- Dissipation (linear charger): P = (V_USB - V_SYS) x I_IN + (V_SYS - V_BAT) x I_CHG, worst case V_BAT = 3.0 V, "
        f"theta_JA = {THETA_JA_CHARGER} degC/W [D].")
    add("")
    add("| Input mode | Charge current while receiving | Charger loss | Junction rise | Charge time, empty to full |")
    add("|---|---|---|---|---|")
    for label, (charge_a, loss, rise, hours) in c["cases"].items():
        add(f"| {label} | {charge_a * 1000:.0f} mA | {loss:.2f} W | {rise:.0f} degC | about {hours:.1f} h |")
    add("")
    add("Charge time = 80 % of capacity at constant current plus about 1 h of constant-voltage taper [E].")
    add("In ILIM mode at 40 degC ambient the junction approaches the 125 degC thermal regulation point [D]: "
        "the charger then reduces charge current by itself. This is safe but lengthens the charge.")
    add(f"- Transmit while charging: the transmit load ({r['modes']['Transmit 0.5 W']:.0f} mA) exceeds the 500 mA USB limit. "
        "The power path then supplies the difference from the battery (supplement mode), so the rail holds; "
        "the battery is not being charged during those seconds. Firmware restriction: 0.5 W only while on USB.")
    n = r["ntc"]
    add(f"- Battery temperature window with a 10 k NTC (B = {NTC_BETA:.0f} [E]) on TS, 75 uA bias [D]: "
        f"cold stop at {n['cold_ohm'] / 1000:.1f} k = {n['cold_c']:.0f} degC, hot stop at {n['hot_ohm'] / 1000:.1f} k = {n['hot_c']:.0f} degC.")
    add("")
    add("## 5. 3.3 V buck-boost (TPS63001, 2.2 uH)")
    add("")
    g = r["regulator"]
    add(f"- Design load {g['load'] * 1000:.0f} mA (peak); rated output 800 mA in boost and 1200 mA in buck [D].")
    add(f"- Boost mode, V_IN 3.0 V: ripple {g['boost_ripple'] * 1000:.0f} mA, inductor peak {g['boost_peak']:.2f} A.")
    add(f"- Buck mode, V_IN 4.4 V: ripple {g['buck_ripple'] * 1000:.0f} mA, inductor peak {g['buck_peak']:.2f} A.")
    add("- Inductor: 2.2 uH, saturation current at least 1.8 A (the converter's switch current limit class), DCR below 60 mOhm.")
    add(f"- Output ripple with 2 x 10 uF (12 uF effective [E]): buck {g['buck_vripple_mv']:.1f} mV, boost {g['boost_vripple_mv']:.1f} mV peak to peak.")
    add(f"- Loss at full load: {g['loss_w'] * 1000:.0f} mW at {BUCK_BOOST_EFFICIENCY * 100:.0f} % efficiency [E].")
    add("")
    add("## 6. Microphone preamplifier (MAX4466)")
    add("")
    k = r["mic"]
    add(f"- Capsule bias: 3.3 V through 1 k filter + 2.2 k load at 0.4 mA [E] leaves {k['bias_v']:.2f} V on the capsule.")
    add(f"- Capsule output at 94 dB SPL: {k['mic_mv_94db']:.1f} mV RMS ({MIC_SENSITIVITY_DBV:.0f} dBV [E]).")
    add(f"- Gain = 1 + Rf / Rg = 1 + 100k / 10k = {k['gain']:.0f} ({k['gain_db']:.1f} dB); minimum stable gain of the MAX4466 is 5 [D].")
    add(f"- Preamp output at 94 dB SPL: {k['preamp_out_mv']:.0f} mV RMS. Pad 5.6k / 1k (x{k['pad']:.3f}) gives "
        f"**{k['to_module_mv']:.1f} mV RMS** at the module, against its {RF_MIC_INPUT_MV:.0f} mV sensitivity [D]. "
        "A trimmer in the pad sets the final deviation on the bench.")
    add(f"- High-pass (Rg, 47 nF): {k['highpass_hz']:.0f} Hz. Low-pass (Rf, 470 pF): {k['lowpass_hz']:.0f} Hz. "
        f"Pad low-pass (56 nF): {k['pad_lowpass_hz']:.0f} Hz.")
    add(f"- Closed-loop bandwidth {k['closed_loop_bw_hz'] / 1000:.0f} kHz (GBW 600 kHz [D]), well above the voice band.")
    add(f"- Clipping: output swing about 3.1 V peak to peak, reached at {k['clip_input_mv']:.0f} mV RMS input = {k['clip_spl_db']:.0f} dB SPL.")
    add("- Input impedance seen by the capsule: 2.2 k bias load in parallel with the 100 k bias network.")
    add("")
    add("## 7. Speaker amplifier (PAM8302A, 4 ohm bridge-tied load)")
    add("")
    a = r["audio"]
    add(f"- Level plan: AF_OUT {RF_AF_OUT_MV:.0f} mV [D] through 22 k into the 10 k log volume control loaded by the "
        f"amplifier's 10 k input [D]: {a['amp_in_mv']:.0f} mV at full volume. Gain 15 (23.5 dB [D]) gives "
        f"{a['out_vrms']:.2f} V RMS = **{a['out_w']:.2f} W** into 4 ohm.")
    add("- Achievable power into 4 ohm (the speaker's 3 W rating is not reachable from one cell):")
    add("")
    add("| Supply | Ideal bridge limit V^2 / 2R | Expected at 1 % THD (scaled from 0.95 W at 3.6 V [D]) |")
    add("|---|---|---|")
    for volts in (3.3, 3.6, 4.2, 4.4):
        add(f"| {volts} V | {a['ideal_btl_w'][volts]:.2f} W | {a['scaled_1pct_w'][volts]:.2f} W |")
    add("")
    add(f"- Peak supply current at 1.25 W output: {a['peak_supply_ma']:.0f} mA. Loss at 0.95 W: {a['loss_w'] * 1000:.0f} mW.")
    add("- Both speaker wires are driven outputs. Neither may touch ground.")
    add("")
    add("## 8. Battery monitoring")
    add("")
    d = r["divider"]
    add("- Primary: MAX17048 fuel gauge on the cell, +/-7.5 mV voltage accuracy [D]. Its state of charge comes from a "
        "voltage model, not from measured charge: expect a few percent error, more for a cell that differs from the "
        "model, in the cold, or under transmit load.")
    add(f"- Cross-check: divider 1 M / 470 k into ADC1: ratio {d['ratio']:.4f}, {d['v_at_4v2']:.3f} V at 4.2 V, "
        f"{d['v_at_3v0']:.3f} V at 3.0 V, {d['current_ua']:.1f} uA, 100 nF gives a {d['filter_hz']:.1f} Hz filter.")
    add(f"- Divider accuracy with 1 % resistors: +/-{d['ratio_tolerance_pct']:.1f} % worst case, plus the ADC's own error. "
        "A one-point calibration against the fuel gauge is stored at production test. "
        "A percentage taken from this voltage alone is an estimate only.")
    add("")
    add("## 9. I2C pull-ups (OLED 0x3C, fuel gauge 0x36)")
    add("")
    i = r["i2c"]
    add(f"- R_min = (3.3 - 0.4) / 3 mA = {i['r_min']:.0f} ohm.")
    add(f"- Bus capacitance estimate {i['bus_pf']:.0f} pF [E]. R_max = t_r / (0.8473 x C_b) = "
        f"{i['r_max_400k'] / 1000:.1f} k at 400 kHz, {i['r_max_100k'] / 1000:.1f} k at 100 kHz.")
    add(f"- Chosen 4.7 k: rise time {i['rise_ns_4k7']:.0f} ns (limit 300 ns at 400 kHz). Many OLED modules carry their own "
        "pull-ups; the parallel value still stays above R_min.")
    add("")
    add("## 10. LED resistors")
    add("")
    add("| LED | Supply | Vf [E] | Resistor | Current |")
    add("|---|---|---|---|---|")
    for name, supply, forward, resistor in r["leds"]:
        add(f"| {name} | {supply:.1f} V | {forward:.1f} V | {resistor} ohm | {(supply - forward) / resistor * 1000:.1f} mA |")
    add("")
    add("All are below 3 mA, inside the ESP32-S3 pin rating, so the MCU-driven LEDs need no transistor. "
        "The two charger LEDs are driven by the charger's open-drain outputs and work with the radio switched off.")
    add("")
    add("## 11. Controlled impedance (JLC04161H-7628, L1 over L2: 0.2104 mm, Er 4.4 [D])")
    add("")
    f = r["rf"]
    add(f"- 50 ohm microstrip by Hammerstad-Jensen: **{f['w50']:.3f} mm** (bare, no solder mask). "
        f"The fabricator's calculator is reported to give 0.359 mm (14.12 mil); this formula puts that width at {f['z_at_jlc_width']:.1f} ohm.")
    add(f"- USB pair 0.247 mm / 0.150 mm gap (fabricator's reported 90 ohm figures): single line {f['z_usb_single']:.1f} ohm, "
        f"pair {f['z_usb']:.1f} ohm by the closed-form estimate. Full-speed USB over about 30 mm is tolerant of this.")
    add("- Final widths come from the chosen fabricator's own calculator for the ordered stackup, and the RF line is "
        "ordered as an impedance-controlled net.")
    add("")
    add("## 12. Power track widths (IPC-2221, 10 degC rise)")
    add("")
    add("| Current | Outer layer, 1 oz | Inner layer, 0.5 oz |")
    add("|---|---|---|")
    for amps, (outer, inner) in r["traces"].items():
        add(f"| {amps} A | {outer:.2f} mm | {inner:.2f} mm |")
    add("")
    add(f"Voltage drop decides, not heating: BAT, SYS and RF_POWER use 1.0 mm or pours "
        f"({r['trace_mohm_1mm']:.1f} mOhm per 30 mm). 3.3 V uses 0.5 mm.")
    add("")
    add("## 13. Heat")
    add("")
    t = r["thermal"]
    add(f"- RF module in transmit: {t['rf_tx_low_w']:.1f} W at 0.5 W out, {t['rf_tx_high_w']:.1f} W at 1 W out. "
        "Ground pads tied to a stitched copper pour; transmit time-out 60 s by default.")
    add("- Charger: section 4. Buck-boost: section 5. Speaker amplifier: section 7.")
    add("")
    add("## 14. Worst cases to verify on the prototype")
    add("")
    add("1. Cell at 3.4 V, cold, transmitting: RF pin voltage and RF output power.")
    add("2. USB charging in a closed enclosure at 40 degC: charger temperature and fold-back.")
    add("3. Receive to transmit steps: droop on SYS and on 3.3 V (scope, 20 MHz limit).")
    add("4. Speaker at full volume at 3.3 V: clipping and SYS ripple reaching the microphone preamp.")
    add("5. SA818S logic levels: confirm that TXD and pin 1 never exceed 3.6 V at the ESP32 pins.")
    add("")
    add("## 15. Simulated: microphone preamp and level pad (ngspice in KiCad 10, 2026-12-14)")
    add("")
    add("Small-signal AC run of schematic page 5 with its drawn values. Model: capsule 6.3 mV RMS behind 2.2 k, "
        "op-amp as gain 100000 with one pole (GBW 600 kHz), trimmer RV2 at mid travel (2.5 k), "
        "module input assumed 10 k (the maker gives no figure).")
    add("")
    add("| Quantity | Simulated | Calculated above |")
    add("|---|---|---|")
    add("| Preamp gain at 1 kHz | 9.86 | 11 at mid-band, before the filter roll-off |")
    add("| Preamp output at 1 kHz | 62 mV RMS | 69 mV RMS |")
    add("| Preamp -3 dB band | 288 Hz to 3.68 kHz | 339 Hz to 3.39 kHz (each corner alone) |")
    add("| Level at the module input, 1 kHz | 8.1 mV RMS | 7.4 to 16 mV over the trimmer range |")
    add("| -3 dB band at the module input | 271 Hz to 2.60 kHz | - |")
    add("")
    add("The two low-pass sections together put the upper corner at 2.6 kHz, which suits a 12.5 kHz channel "
        "(voice band 300 Hz to 2.55 kHz). For a 25 kHz channel reduce C511 to 22 nF. "
        "The real response also depends on the capsule and on the module's own pre-emphasis and filters: measure it.")
    add("")
    return "\n".join(lines)


def main():
    results = calculate()
    target = Path(__file__).resolve().parent.parent / "docs" / "04_Power_Budget_and_Calculations.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(report(results), encoding="utf-8")
    return results, target


if __name__ == "__main__":
    _results, written = main()
    print("written", written)
