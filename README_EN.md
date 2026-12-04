# DogNose · Air Quality Monitoring & Automatic Ventilation System

> 简体中文 · [English](README_EN.md)
>
> An **on-demand odor-triggered ventilation system** built on ESP32-S3 + BME688: it detects anomalies before humans can smell them and automatically adjusts exhaust fan speed without steps — truly stopping when air is clean, ramping up by odor intensity when abnormal, with a periodic forced-exchange fallback.
>
> This project focuses solely on the **DogNose system**: odor sensing + T6 fan speed control. All accounts, keys, order details, and internal addresses have been sanitized.

---

## Contents

- [Overview](#overview)
- [Device Photos & Purchase List](#device-photos--purchase-list)
- [VIVOSUN T6 Fan Specifications & Measured Data](#vivosun-t6-fan-specifications--measured-data)
- [Wiring Guide (Illustrated)](#wiring-guide-illustrated)
- [Pre-Power Checklist](#pre-power-checklist)
- [Documents & Examples](#documents--examples)
- [Compliance](#compliance)

---

## Overview

```
Gas / temp-humidity-pressure ──I²C──▶ BME688 sensing
                                        │  decision engine (evaluate every 5s)
                                        ▼
                              odor score + multi-factor max
                                        │  LEDC PWM
                                        ▼
                        MOSFET low-side ──▶ VIVOSUN T6 fan
                                        │
                                      Wi-Fi ──▶ Home Assistant / MQTT (optional)
```

- **MCU**: ESP32-S3-N16R8 (16MB Flash / 8MB PSRAM)
- **Sensor**: BME688 (VOC / gas resistance + temperature + humidity + pressure)
- **Actuator**: MOSFET low-side switch driving the 12V fan control line (PWM stepless speed)
- **Firmware**: ESPHome
- **Positioning**: a trigger, not a gas analyzer — the goal is "exhaust when smelled, don't over-exhaust, don't miss"

---

## Device Photos & Purchase List

> Images are product photos and module close-ups. Prices / ASINs are for reference only; brand and product names belong to their respective owners.

### Devices on hand

**VIVOSUN T6 EC Inline Fan** (6 inch / 150mm, 100–240V mains, independently powered)

![T6 fan](assets/设备实拍/amazon_photos/t6fan_01.jpg)

**ESP32-S3-N16R8 Development Board**

![ESP32-S3](assets/设备实拍/esp32.jpg)

**KOOBOOK BME688 Odor Sensor**

![BME688](assets/设备实拍/bme688.jpg)

**MOSFET Low-Side Switch Module**

![MOSFET module](assets/设备实拍/mosfet.jpg)

**xiwai Type-C Female to 4Pin Cable**

![Type-C cable](assets/设备实拍/typec.jpg)

### Purchase list (5 items; prices / ratings are a snapshot at capture time)

| Item | ASIN | Key specs | Unit price | System role |
| --- | --- | --- | --- | --- |
| KOOBOOK BME688 environmental sensor | B0DRFFKHM4 | Temp ±0.5℃ / RH ±3% / pressure ±0.6hPa; I²C+SPI; MOX multi-heater gas fingerprint | $20.89 | Odor sensing core |
| ESP32-S3-N16R8 board ×3 | B0G1SD6XTN | Dual-core 32-bit 240MHz; 16MB Flash / 512KB RAM; WiFi+BT5.0; 34 GPIO; dual Type-C | $16.19 | All-in-one MCU |
| MTDELE MOSFET module ×6 | B0D9VWWLCB | DC 5–36V; 15A rated / 30A peak; heatsink included | $6.99 | Low-side switch for speed control |
| xiwai Type-C female to 4Pin ×5 | B0D7CN4BTV | 17.5cm length; snap-in panel mount; internal PWM + TACH signals | $9.99 | T6 control port adapter |
| ELEGOO jumper wires 120pcs | B01EV70C78 | 40 male-male + 40 male-female + 40 female-female; 20cm; 2.54mm | $5.93 | Low-voltage solderless connections |

**Power note**: a phone charger (5V/≥2A) powers only the ESP32-S3 + BME688 control side (operating current 80–240mA, Wi-Fi peak ~500mA). The T6 fan runs on its own mains supply — it should **not** be powered by the phone charger.

---

## VIVOSUN T6 Fan Specifications & Measured Data

### Official specifications (from product materials)

| Item | Value |
| --- | --- |
| Size | 6 inch / 150mm |
| Airflow | 408 CFM / 693 m³/h |
| Speed | 3000 RPM |
| Average power | 35 W |
| Power supply | 100–240V AC (EC motor) |
| Noise | 32 dB(A) |
| Protection | IP44 |
| Dimensions | 12.4" L × 8" W |
| Controller cable | 10 ft / 3 m |

![T6 spec sheet](assets/设备实拍/amazon_photos/t6fan_02.jpg)

### Control line measured data (multimeter on this unit — most important)

With the E12 controller unplugged, measured across the 4-pin line with a multimeter (DC mode):

| Measurement | Reading | Meaning |
| --- | --- | --- |
| Red ↔ Black | **12V** | Power positive / ground |
| Red ↔ Blue | **11V** | Blue is the control line |
| Black ↔ Blue | **≈1V** | DC mode reads the PWM average |
| Short Black—Blue | Fan **stops** | Confirms blue = control line |
| Release Black—Blue | Returns to **full speed** | Polarity: pulled-low = stop, floating = full speed |

> Wire map: Red = +12V, Black = GND, Blue = control (PWM), White = TACH (not connected).
> Fail-safe direction: a floating control signal drives the fan toward full speed (continuous ventilation) — this is the safe direction.
> TACH is unreliable at low speed; leave it unconnected and run open-loop initially.

### PWM speed-control parameters (all three required)

| Parameter | Value | Reason |
| --- | --- | --- |
| PWM frequency | 12000 Hz | Widest measured control range (25000 Hz also common) |
| `inverted` | `true` | Low-side MOSFET requires inversion |
| `zero_means_zero` | `true` | speed=0 truly stops the fan |
| `min_power` | `0.35` | Below ~35% duty the fan won't spin up |

---

## Wiring Guide (Illustrated)

> The images below are physical point-to-point diagrams: each colored wire has a dot at both ends — connect where the dots land.
> For full-size versions see: [Point-to-point wiring diagram](docs/狗鼻子T6_接线图_左右对连版.html) and [Real-photo verified guide](docs/狗鼻子T6_实物图接线教程_实测确认版.html).

### ① BME688 → ESP32 (4 wires)

![BME688 to ESP32](assets/教程图_v14/01_BME到ESP32_对连.png)

| Wire | BME688 side | ESP32-S3 side |
| --- | --- | --- |
| Red | VIN (pin 1) | Top row pin 1, silkscreen **3V3** |
| Black | GND (pin 3) | Bottom row pin 1, silkscreen **GND** (antenna end) |
| Yellow | SCK (pin 4) | Top row pin 4, silkscreen **4** (SCL) |
| Blue | SDI (pin 6) | Top row pin 5, silkscreen **5** (SDA) |

> Leave 3Vo / SDO / CS unconnected — 3Vo is an output and connecting it to power will burn the board.

### ② MOS control board → ESP32 (2 wires)

![MOS to ESP32](assets/教程图_v14/02_MOS到ESP32_对连.png)

| Wire | MOS side | ESP32-S3 side |
| --- | --- | --- |
| Orange | (PWM)+ (top hole of J1) | Top row pin 7, silkscreen **7** |
| Black | GND (bottom hole of J1) | Last bottom pin, silkscreen **GND** (Type-C end) |

> Solder the top and bottom holes of the J1 header on the MOS board first, otherwise later wiring won't connect. Keep PWM away from strapping pins (GPIO8 / GPIO9).

### ③ Fan 4-wire cable → MOS (3 connected, 1 unused)

| Fan wire | Connect to MOS | Notes |
| --- | --- | --- |
| Red (+12V) | DC+ (right of lower screw pair) | 12V positive |
| Black (GND) | DC− (left of lower screw pair) | Also shared ground with ESP32 |
| Blue (control) | OUT− (left of upper screw pair) | Low-side switching target |
| White (TACH) | Leave unconnected, trim and insulate | Speed feedback, unused here |

### ④ Complete system

![Full system topology](assets/教程图_v14/03_整套系统.png)

**Three-point common ground is critical**: fan black wire + MOS GND + ESP32 GND must all be connected together.
**12V boundary**: 12V exists only in the loop "red → MOS IN+ → OUT− → blue"; never connect it to ESP32 3V3 / 5V / GPIO or BME688 VIN.

### ⑤ Pre-power multimeter check

![Multimeter check setup](assets/教程图_万用表检测/01_万用表准备.png)

| Check | Expected | Meaning |
| --- | --- | --- |
| Should NOT conduct: 3V3 ↔ GND, 12V ↔ GND | Open | No short circuit |
| Should conduct: between the three ground points | Conducts | Common ground correct |

![Should-not-conduct check](assets/教程图_万用表检测/02_不该通的检测.png)

![Should-conduct check](assets/教程图_万用表检测/03_应该通的检测.png)

> See the detailed illustrated guide: [Multimeter check tutorial](docs/狗鼻子_万用表检测教程.html).

---

## Pre-Power Checklist

1. Use the multimeter continuity mode to verify every wire — don't trust wire colors alone.
2. Short check: no continuity between 3V3 and GND, or between 12V and GND.
3. Polarity check: short black-blue to confirm the fan stops / resumes full speed.
4. First flash the minimal test config (I²C scan only) and confirm chip ID `0x61`.
5. Then connect MOS and fan; start the first speed test at low speed.

> Disconnect power before working with 12V or mains. If you're unfamiliar with electrical modifications, ask an experienced person to help. This guide is for educational reference — verify all wiring yourself.

---

## Documents & Examples

| Document | Content |
| --- | --- |
| [docs/01-狗鼻子系统概述.md](docs/01-狗鼻子系统概述.md) | System positioning, gas sensing principles, speed-control logic (Chinese) |
| [docs/02-设备清单与接线.md](docs/02-设备清单与接线.md) | Hardware models, wiring tables, power boundaries, pre-power checks (Chinese) |
| [docs/03-组装接线教程.md](docs/03-组装接线教程.md) | Step-by-step assembly tutorial and troubleshooting (Chinese) |
| [docs/06-开源发布与脱敏清单.md](docs/06-开源发布与脱敏清单.md) | Pre-release removal list, placeholder conventions, privacy checklist (Chinese) |
| [Wiring diagram · point-to-point](docs/狗鼻子T6_接线图_左右对连版.html) | Illustrated guide: both ends of every wire |
| [Real-photo wiring guide · verified](docs/狗鼻子T6_实物图接线教程_实测确认版.html) | Illustrated guide: real photos explained item by item |
| [Multimeter check tutorial](docs/狗鼻子_万用表检测教程.html) | Illustrated guide: pre-power safety checks |
| [examples/](examples/) | Starter ESPHome config skeletons (sanitized) |

---

## Compliance

- This project is a technical teaching extraction. All accounts, keys, tokens, internal IPs, device serials, personal identity and living-scene details have been replaced with placeholders or removed.
- Credential fields such as `ssid / password / ota_password` in examples are placeholders — replace them with your own before use.
- The gas sensor is broad-spectrum and non-selective; readings are for trend / anomaly indication only, not precision measurement or safety alarming.

## License

Example code is provided under the MIT license — see [LICENSE](LICENSE). Hardware brands and product names belong to their respective owners; this project is not affiliated with them.
