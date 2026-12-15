# Smart Walkie-Talkie V1.0 - Regulatory Requirements

Designer: **SHERIF FATHY** - Status: preliminary, from published sources. This is not legal advice. Confirm every point with the NTRA before any transmission.

## 1. Egypt: what the sources report

| Point | Reported position | Source |
|---|---|---|
| Legal basis | Telecommunication Regulation Law No. 10 of 2003: using or possessing wireless equipment without an NTRA licence is prohibited. | NTRA licensing guide (digital.tra.gov.eg) |
| PMR446 (446.0-446.2 MHz, 0.5 W) | Not found as licence-exempt in Egypt. Do not assume the European exemption applies. | NTRA short-range device guidelines; regional survey |
| Licence-exempt short-range devices | Specific bands only, for example 433.05-434.79 MHz at about 1-10 mW e.r.p., with conditions such as an integral antenna. Equipment still needs type approval. | NTRA "Guidelines for using short range devices in Egypt" |
| Type approval | Technical file and laboratory test reports submitted to the NTRA. Type approval is not an import permit. | NTRA type-approval FAQ; CSA Group summary |
| Operating licence | A handheld FM transceiver above short-range limits needs a user licence and frequency assignment; processing is reported at up to 90 days and may include security clearance. | NTRA licensing guide |
| Amateur radio | Licences exist and are issued through the NTRA. An amateur licence covers amateur bands only, and only the licensee. | NTRA licensing guide |

Source pages:
- https://digital.tra.gov.eg (licensing guide and type-approval FAQ, Arabic)
- https://ib-lenhardt.com/assets/pdf/archive/Guidelines-for-using-short-range-devices-srd-in-egypt.pdf
- https://www.csagroup.org/global-certification-regulatory-update/egypt-ntra-type-approval-regulation-guidelines/

## 2. What this means for the design

1. **This radio is not licence-exempt in Egypt.** At 0.5 W or 1 W with a detachable SMA antenna it is far above every reported short-range limit. Over-the-air transmission needs an NTRA frequency assignment and operating licence, and the equipment needs type approval.
2. **The frequency band is not chosen yet.** The SA818S-U (400-480 MHz) and SA818S-V (134-174 MHz) share one pinout, so the schematic and board are the same for both. The variant, the antenna and the low-pass filter values are fixed only once the NTRA has assigned a frequency.
3. **Transmit power defaults to the lower setting**, 0.5 W, by a resistor strap. The licence states the permitted power; the strap is changed only if the licence allows it.
4. **Firmware ships receive-only.** The channel table holds a transmit-permitted flag per channel, all cleared by default. Transmission is enabled only by loading a channel table that matches the licence. No band-wide tuning from the keys, no out-of-table frequencies.
5. **Bench testing uses a 50 ohm dummy load** rated for at least 2 W, connected through the SMA. No antenna is fitted until the licence is in hand.

## 3. Technical limits to design against

These come from the ETSI standards that such equipment is normally tested to; the NTRA decides which apply.

| Item | Requirement to plan for | Design response |
|---|---|---|
| Channel spacing | 12.5 kHz narrowband is the usual condition | Module set to 12.5 kHz; deviation set on the bench with the trimmer |
| Peak deviation | 2.5 kHz at 12.5 kHz spacing | Mic band-pass and level pad; module limiter |
| Harmonics and spurious | Module is stated at -60 dBc; conducted limits are absolute (typically -36 dBm below 1 GHz) | Low-pass filter footprint at the antenna pin, values per the module maker for the band |
| Frequency error | Module reference | Measured at bring-up |
| Transmit time-out | Good practice, often a licence condition | 60 s default in firmware |
| Antenna | Only the type and gain named in the approval | SMA; antenna chosen with the band |
| Battery and charger safety | IEC 62133-2 cell, IEC 62368-1 equipment | Certified cell, on-board protection, NTC |
| EMC | EN 301 489 series | Ground plane, filtering, ESD protection on USB and PTT |
| Wi-Fi / Bluetooth | The ESP32 module's own approval covers its radio only if used as approved | Off in operation; if never used, disable in firmware and say so in the file |

## 4. Not allowed in this project

- Frequencies outside the licensed table.
- Transmit power above the licensed value.
- Removing the receive-only default, the transmit time-out or the PTT hardware interlock.
- Certification marks on the board or enclosure before a certificate exists.

## 5. Open questions for the NTRA (to answer before the band is fixed)

1. Which service fits two private handhelds: private mobile radio licence, or amateur service for a licensed amateur?
2. Assigned frequency or frequencies, channel spacing, permitted power and antenna.
3. Whether a self-built prototype can be type-approved, and which test reports are accepted.
4. Whether importing the SA818S module itself needs a permit.
