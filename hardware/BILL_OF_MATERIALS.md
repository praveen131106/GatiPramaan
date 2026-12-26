# Bill of materials

**Status: planning estimates, not quotations.** Prices are rough Indian retail estimates made in December 2026 without supplier quotes. Check every line before buying.

## A. Bench prototype (build this first)

| Part | Qty | Estimate (₹) |
|---|---:|---:|
| ESP32 DevKit (38-pin) | 2 | 1,000 |
| HLK-LD2451 24 GHz vehicle radar | 2 | 3,600 |
| DS3231 clock module with CR2032 cell | 2 | 400 |
| MAX7219 32x8 LED matrix (FC-16) | 1 | 400 |
| 5 V supply or power bank, wires, breadboards | 1 set | 600 |
| **Bench total** | | **6,000** |

## B. Field pilot set (one village approach)

| Part | Sign unit (₹) | Witness unit (₹) |
|---|---:|---:|
| Radar + ESP32 + clock | 2,500 | 2,500 |
| Outdoor high-brightness 3-digit display and driver | 7,000 | not needed |
| Solar panel and charge controller | 2,700 | 900 |
| LiFePO4 battery | 4,500 | 1,300 |
| Weatherproof enclosure, bracket, surge protection | 3,500 | 1,300 |
| Pole and foundation | 4,000 | uses an existing pole |
| **Unit total** | **24,200** | **6,000** |

**Field set: about ₹30,200** before labour, certification and maintenance.

## C. The cheaper way to scale: audit signs that already exist

An existing sign needs only a witness unit (about ₹6,000) and a timer relay on the display supply (about ₹1,500, not designed yet). Total: **about ₹7,500**. One kit moved every 14 days could audit about 24 sites a year, allowing some days for moving. That is roughly ₹300 of hardware per site, plus travel and labour.

## Wiring (both units)

| ESP32 pin | Connects to |
|---|---|
| GPIO16 (RX) | LD2451 TX |
| GPIO17 (TX) | LD2451 RX |
| GPIO21 / GPIO22 | DS3231 SDA / SCL |
| GPIO23 / GPIO18 / GPIO5 | MAX7219 DIN / CLK / CS (sign unit only) |
| 5V and GND | Radar and display supply. Join all grounds. Confirm the radar's supply voltage in its manual |

The ESP32 uses 3.3 V logic and so does the radar's serial port. Many MAX7219 modules run at 5 V and may need a level shifter on DIN, CLK and CS.
