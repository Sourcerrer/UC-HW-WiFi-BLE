# Wi-Fi + BLE module — design spec

Draft 0.1, 2026-12-25. Status: design not started; this spec collects what is decided and proposes the rest.

Sources: PRD WB-1 to WB-7, IO-10, PWR-2, PWR-10, SYS-11, SYS-12 and D-37 (`docs/arch/docs/01_Requirements_PRD.md` in the umbrella repo); shared interfaces in `docs/arch/docs/02_Specifications.md`; part study R03; BOM lines in `docs/arch/docs/diagram/build_architecture.py` (`"wifi"`, `"wifi_n16"`).

Anything marked **proposed** still needs the owner's agreement. Anything marked **to verify** must be checked against the datasheet at schematic capture.

Block diagram: [block-diagram.svg](block-diagram.svg).

---

## 1. Role

- A low-cost Wi-Fi + BLE uplink for customers who do not need 4G (WB-1, WB-4).
- BLE is used for commissioning: an app reads the IO and sets the configuration.
- **Standalone:** a Wi-Fi IO node with its own IO, RS-485 and CAN.
- **In a stack:** it joins the 4-pin RS-485 stack bus (SYS-11, SYS-12). It acts as coordinator when there is no Fieldbus controller; the priority order is Fieldbus controller, then Wi-Fi + BLE, then LoRa.
- It is not a high-throughput hotspot. Customers who need a full Wi-Fi router use the Tier-2 router (WB-4).

## 2. Summary specification

| Item | Value | Ref |
|---|---|---|
| Radio module | Espressif ESP32-C6-WROOM-1-N8 (standard), 8 MB flash, pre-certified. Option: -N16 (16 MB). Use -WROOM-1U-N8 / -N16 with an SMA antenna (§3.2) | WB-3, WB-7 |
| Radio | Wi-Fi 6 (802.11ax/b/g/n) 2.4 GHz, BLE 5, 802.15.4 Thread; Matter over Thread and Wi-Fi (owner, 2026-12-25; Zigbee dropped) | WB-2 |
| CPU | ESP32-C6: RISC-V 160 MHz, plus a 20 MHz low-power core. Secure boot and flash encryption | — |
| Firmware | Zephyr (FW-1). OTA uses two image slots in the module's own flash; the data log is a partition of the same flash (N8 ≈ 4 MB, N16 ≈ 12 MB) | WB-7 |
| Digital inputs | 6 × 24 V, opto-isolated, with their own common | WB-5 |
| Digital outputs | 4 × 24 V high-side, short-circuit protected. A hardware watchdog forces them off if the ESP32-C6 hangs | WB-5 |
| Relays | 2 × SPDT 10 A changeover, 230 VAC / 30 VDC, 5 V coil, 5 kV coil–contact, each fused 10 A in a front-access holder | WB-5, IO-10 |
| Analog inputs | 4 × 0–10 V / 4–20 mA, on the ESP32-C6 ADC (12-bit). Assembly option: ADS1115-class external ADC for 4–20 mA accuracy | WB-5 |
| Field RS-485 | Isolated, Modbus RTU: CA-IS2092W (integrated isolated DC-DC) | WB-6 |
| CAN | Isolated classic CAN 2.0 from the ESP32-C6 TWAI controller, up to 1 Mbit/s: CA-IS2062A (integrated isolated DC-DC). Not CAN-FD | WB-6 |
| Stack bus | 2 × Molex Micro-Fit 3.0 4-pin headers, non-isolated RS-485 at 2 Mbit/s (proposed) | Specs §1 |
| Power inputs | DC terminal 5–32 V, BUS_V, USB-C 5 V (no PD), battery board | Specs §4 |
| Field 24 V | Separate input, feeds only the high-side outputs | Specs §4.1 |
| Battery | Optional battery + charger board on the 2 × 4 socket | PWR-2, Specs §3 |
| I²C accessory port | JST SH 4-pin, Qwiic pin order | Specs §3.4 |
| Indicators | PWR, WIFI, BLE on the front; one LED per field IO channel (16) | — |
| Service | USB-C: 5 V power, plus the ESP32-C6 USB serial / JTAG for console, flashing and debug | — |
| Housing | 45 mm DIN-rail module. The pilot housing is metal (D-37) | WB-5, D-37 |
| BOM target | ≈ INR 1,959 at 100 units (architecture estimate, §9) | — |

## 3. Radio module

### 3.1 Choice
- **ESP32-C6-WROOM-1-N8** is the standard part (owner, 2026-11-23). It is 18 × 25.5 mm, −40 to 85 °C, and costs about INR 310 at 100 units (LCSC).
- **-N16** is an option at about +INR 100. It gives a larger log.
- The WROOM-1 has 23 usable GPIO; the 4 MB MINI-1 it replaced had about 22.
- ESP32-C5, ESP32-C61 and the Arm alternatives were not adopted (WB-3).
- NXP RW612 stays as a later upgrade on the same outline and connectors (WB-2).

### 3.2 Antenna (open, W-1)
- The architecture drawing shows an SMA ("Wi-Fi / BLE"). The specsheet offers an SMA, plus an internal-antenna version for plastic housings.
- **The pilot housing is metal (D-37).** A PCB antenna inside a metal case will not radiate usefully.
- **Proposed:** fit the WROOM-1U (U.FL) with a U.FL-to-SMA bulkhead pigtail and an external 2.4 GHz antenna as the standard build. Keep the WROOM-1 PCB-antenna footprint and board-edge keep-out for a plastic-housing build. Both modules share one footprint; the 1U has no antenna overhang.
- The pigtail and antenna are not in the BOM yet: about +INR 80–150 (ESTIMATE).

## 4. Block diagram

```
                       DC IN 5–32 V   USB-C 5 V        BUS-L ◄──── 4-pin stack bus ────► BUS-R
                            │             │              │ BUS_V, GND, A, B (pass-through)│
                            ▼             ▼              ▼                                ▼
  ┌──────────────────────── POWER STAGE (Specs §4.2) ────────────────────────┐   ┌─ STACK BUS PORT ─┐
  │ rev. P-FET · PTC · TVS · Schottky OR (DC IN / BUS_V / USB) · PTC F2       │   │ RS-485 transceiver│
  │ LMR51420 buck → 5V0 (2 A) ── LDO → 3V3                                    │   │ THVD1420, ESD     │
  │ 5V0 ── P-FET (OUT_EN · WDT_OK) ── 5V_RLY        5V0 ↔ battery socket      │   └───────┬──────────┘
  │ FIELD 24 V ── rev. P-FET · TVS ── 24V_FIELD                               │           │ UART1 + DE
  └──────────────────────────────────────────────────────────────────────────┘           │
                                                                                          │
   ┌──────────────┐ I²C ┌──────────────────────────────────────────┐ USB D± ──────── USB-C
   │ PCA9555 IO   │◄───►│        ESP32-C6-WROOM-1-N8 (N16 opt.)    │
   │ expander     │     │  Wi-Fi 6 · BLE 5 · 802.15.4 · 8 MB flash │──── U.FL → SMA antenna (W-1)
   └─┬───┬────┬───┘     │                                          │
     │   │    │         │  ADC1 ×4 ◄── AI front end ×4 ◄────────── │ 4 AI   0–10 V / 4–20 mA
     │   │    │         │  ADC  ◄── VIN_MON                        │
     │   │    │         │  UART0 + DE ──► CA-IS2092W iso RS-485 ──►│ RS-485 (Modbus RTU)
     │   │    │         │  TWAI      ──► CA-IS2062A iso CAN 2.0 ──►│ CAN
     │   │    │         │  WDT_KICK  ──► watchdog ── WDT_OK ───────┼──► DO enable, 5V_RLY enable
     │   │    │         └──────────────────────────────────────────┘
     │   │    │   I²C also to: battery socket (charger), JST SH accessory port
     │   │    └── 2 × relay driver ── 2 × SPDT 10 A + 10 A fuse ──► 2 RLY (6 poles)
     │   └─────── TPS4H160B quad high-side ◄── 24V_FIELD ──────────► 4 DO
     └─────────── 6 × opto DI (own common) ◄──────────────────────── 6 DI
```

## 5. Pin map (proposed, to verify)

ESP32-C6-WROOM-1 GPIO: IO0–IO13, IO15, IO16 (TXD0), IO17 (RXD0), IO18–IO23, which makes 23.
- Strapping pins: IO8, IO9 and IO15; IO4 / IO5 (MTMS / MTDI) select the JTAG source only.
- USB serial / JTAG: IO12 / IO13.
- ADC1: IO0–IO6.

| GPIO | Signal | Notes |
|---|---|---|
| IO0 | AI1 | ADC1_CH0 |
| IO1 | AI2 | ADC1_CH1 |
| IO2 | AI3 | ADC1_CH2 |
| IO3 | AI4 | ADC1_CH3 |
| IO4 | CAN_TX | TWAI through the GPIO matrix. MTMS: harmless while the JTAG source eFuse selects USB |
| IO5 | CAN_RX | MTDI, as above |
| IO6 | VIN_MON | ADC1_CH6, divider from VIN_SYS (relay inhibit at low input, Specs S-6) |
| IO7 | BUS_DE | Stack-bus transceiver driver enable; pull-down |
| IO8 | LED_STATUS | Strapping: needs a high level at boot, so drive the LED active-low from 3V3 with a pull-up |
| IO9 | BOOT button | Strapping: low at reset selects download mode. Front-recessed button |
| IO10 | BUS_TX | UART1 |
| IO11 | BUS_RX | UART1 |
| IO12 | USB_D− | USB serial / JTAG (console, flashing) |
| IO13 | USB_D+ | |
| IO15 | spare | Strapping (ROM log); leave free or use as a test point |
| IO16 | RS485_TX | UART0 TXD0. The ROM boot log appears here; RS485_DE is held low at boot, so nothing reaches the line |
| IO17 | RS485_RX | UART0 RXD0 |
| IO18 | RS485_DE | Pull-down |
| IO19 | I2C_SDA | One bus: IO expander, battery socket, accessory port, ADS1115 option. One pair of 4.7 kΩ pull-ups |
| IO20 | I2C_SCL | |
| IO21 | I2C_INT_N | Wired-OR: PCA9555 INT, battery-board BAT_INT_N |
| IO22 | WDT_KICK | To the external watchdog (§6.3) |
| IO23 | OUT_EN | Enables DO and 5V_RLY together with WDT_OK; 100 k pull-down |
| EN | RESET | RC + reset button / USB auto-reset |

21 of 23 GPIO are used; IO15 and one more remain as spares.

**PCA9555 (16 bits, I²C 0x20):**

| Bits | Use |
|---|---|
| 6 | DI1–DI6 (inputs) |
| 4 | DO1–DO4 (outputs, to the TPS4H160B IN pins) |
| 2 | RLY1, RLY2 (outputs, to the relay drivers) |
| 2 | LED_WIFI, LED_BLE |
| 1 | BAT_DET_N (input) |
| 1 | DO_FAULT (TPS4H160B diagnostic, input) |

All 16 bits are used. The PCA9555 powers up with every pin as an input, so the DO and relays stay off until firmware sets them.

## 6. Circuits

### 6.1 Power stage
- The Specs §4.2 topology on this PCB (PWR-10), with no separate DC-DC board.
- **Buck:** TI LMR51420 with the common 7 × 6.6 mm inductor footprint (through-hole pads overlaid).
- **LDO:** TLV75733P-class, 5V0 → 3V3.
- **Inputs:** DC IN, BUS_V and USB VBUS, joined by a Schottky OR. Includes D4 and F2 (Specs §4.2).
- **5V_RLY:** a P-FET switched by OUT_EN AND WDT_OK, off in reset.
- **24V_FIELD:** a separate field-supply terminal with its own reverse P-FET and TVS. It feeds the TPS4H160B only.
- **3V3 budget (W-2):**
  - The ESP32-C6 draws peaks of about 350 mA during Wi-Fi transmit (to verify), with a much lower average.
  - Specs §4.3 limits the LDO to about 0.25 A continuous at 85 °C.
  - Feed the isolated transceivers from 5V0 wherever their supply range allows.
  - Put bulk capacitance on 3V3 next to the module (≥ 22 µF + 0.1 µF).
  - If the average is still above budget, use a second buck for 3V3 (Specs S-5).
- **Surge:** the same open point as the family (D-42c).

### 6.2 Stack bus port
- Two Micro-Fit 3.0 headers (BUS-L, BUS-R) with all four pins joined.
- TI THVD1420 (3.3 V, IEC 61000-4-2) with ESD protection. No fixed termination (Specs §1.3).
- Driven from UART1 with BUS_DE.

### 6.3 Watchdog and output safety (WB-5)
- An external watchdog IC (TPS3431 class, about INR 15, ESTIMATE) is kicked by IO22.
- Its WDT_OK output is ANDed with OUT_EN. The result drives:
  - the TPS4H160B enable / supply path, and
  - the 5V_RLY P-FET.
- If firmware stops kicking it, all 4 DO and both relays drop out within the watchdog period, independent of the ESP32-C6.
- The watchdog is in the PRD requirement but not yet a separate BOM line.

### 6.4 Digital inputs
- 6 × 24 V inputs, opto-isolated (LTV-217 class, as on the LoRa module), with their own common terminal.
- Each input has a current-limited input stage and a reverse diode, rated for IEC 61131-2 type 1/3 levels (to set).
- Each status LED sits in the field-side loop.
- Outputs go to the PCA9555.

### 6.5 Digital outputs
- 4 × 24 V high-side switches on one TI TPS4H160B quad: current limit, thermal shutdown, diagnostics. This is the same part as on the LoRa module.
- TVS on each output.
- One status LED per channel, on the output side.
- Field 0 V is the module GND, because the outputs are not isolated (Specs §4.2).

### 6.6 Relays
- 2 × SPDT 10 A, 5 V coil, 5 kV coil–contact. Hongfa, Omron or Panasonic, owner price INR 40 each.
- Each relay has a transistor driver from the PCA9555, a flyback diode and a coil LED.
- Each relay has a 10 A fuse in a front-access holder (owner price INR 20).
- Three 300 V terminal poles per relay (C, NO, NC).
- **Creepage and clearance from the 230 VAC relay contacts to SELV, and to a metal housing,** need protective earthing or reinforced insulation (SAF-2, IEC 61010-1; D-37). The layout needs an isolation slot under the relays.

### 6.7 Analog inputs
- 4 channels, 0–10 V or 4–20 mA, using the LoRa module's front end:
  - 0.1 % divider and shunt
  - 25 mA current limiter
  - TVS, clamps and a PTC per channel
- The mode is selected per channel (jumper or solder bridge, **proposed**).
- The inputs go to ESP32-C6 ADC1, which has nonlinear ends; firmware calibrates the useful range.
- **ADS1115 option:** same I²C bus, footprint fitted, part DNP in the standard build.

### 6.8 Isolated RS-485 and CAN
- **CA-IS2092W:** isolated RS-485 with an integrated isolated DC-DC. Driven from UART0 with RS485_DE.
- **CA-IS2062A:** isolated CAN with an integrated DC-DC. Driven from TWAI.
- Each port has field-side TVS, a 120 Ω termination switch and a 3-pole terminal (A, B, iso-GND / CAN_H, CAN_L, iso-GND).
- Check whether a supply of 5V0 or 3V3 suits each part (W-2).

### 6.9 Battery socket and I²C accessory port
- **Battery socket:** 2 × 4 2.54 mm socket per Specs §3.2.
  - 5V_BAT is tied to 5V0.
  - BAT_DET_N goes to the PCA9555.
  - BAT_INT_N is wired-OR onto I2C_INT_N.
  - 4 × M3 standoff holes.
- **Accessory port:** JST SH 4-pin, SM04B-SRSS-TB, per Specs §3.4. 3V3 load ≤ 30 mA.
- Whether this module moves to the LoRa VCHG / VSYS scheme (Specs §3.3) is the owner's decision (Specs S-7).

## 7. Front panel and connectors

| Position | Item |
|---|---|
| Top | DC IN 5–32 V (2-pole coded pluggable); field 24 V input (poles to confirm, W-3) |
| Front | USB-C, LEDs PWR / WIFI / BLE, BOOT and RESET (recessed), SMA antenna (W-1) |
| Bottom | RS-485 (3), CAN (3), 6 DI (7: 6 + common), 4 DO (5), 4 AI (5), 2 relays (6) |
| Sides | BUS-L, BUS-R (Micro-Fit 3.0 4-pin) |
| Inside | Battery socket, I²C accessory port |

- Field terminals: 3.81 mm pluggable with screw flange (D-34). The relay terminals use a 300 V rated pitch.
- That is about 29 bottom poles plus the top terminals. The 45 mm width (WB-5) must be checked against the terminal pitch in the fit study (W-3).

## 8. PCB

- 4-layer (architecture estimate), ENIG.
- Antenna keep-out at the board edge for the WROOM-1 variant.
- Isolation barriers:
  - the relay contacts against everything else (reinforced, 230 VAC)
  - the RS-485 and CAN isolated sides (functional isolation)
  - the DI field side

## 9. Cost (architecture estimate, INR at 100 units)

| Line | INR |
|---|---|
| ESP32-C6-WROOM-1-N8 | 310 |
| Power stage on the module PCB | 85 |
| Stack-bus connectors, bridge share, transceiver, ESD | 58 |
| PCB 4-layer, passives, LEDs | 130 |
| Enclosure 45 mm | 130 |
| Node IO: 6 DI, 4 DO + watchdog, 4 AI, terminals | 514 |
| Isolated RS-485 + CAN, IO expander, terminals | 558 |
| 16 IO status LEDs | 24 |
| 2 relays, drivers, fuses, terminals | 150 |
| **Total** | **1,959** |

- **Options:** N16 +100; ADS1115 ≈ +195.
- **Not yet costed:** antenna pigtail and SMA antenna (W-1), the watchdog IC, the metal housing at the owner's ≤ INR 100 (D-37) instead of 130.
- Prices go in `../bom-src/prices.csv` once the schematic exists. The module BOM then replaces these lines in `build_architecture.py`.

## 10. Open points

| ID | Point | Ref |
|---|---|---|
| W-1 | Antenna in the metal pilot housing: WROOM-1U + U.FL-SMA pigtail + external antenna as standard (proposed) | §3.2, D-37 |
| W-2 | 3V3 budget with Wi-Fi transmit peaks and the isolated transceivers on the LDO; second buck if exceeded | §6.1, Specs S-5 |
| W-3 | Terminal count (≈ 29 bottom poles + field 24 V) against the 45 mm width | §7, WB-5 |
| W-4 | Relay mains insulation inside a metal housing: earthing or reinforced insulation | §6.6, SAF-2, D-37 |
| W-5 | AI mode selection: jumper, solder bridge, or an analog switch from spare expander bits | §6.7 |
| W-6 | Battery-socket scheme: standard (BQ25601 boost) or the LoRa VCHG / VSYS scheme | §6.9, Specs S-7 |
| W-7 | The ESP32-C6 ADC's accuracy for 4–20 mA without the ADS1115 option | §6.7, WB-5 |
