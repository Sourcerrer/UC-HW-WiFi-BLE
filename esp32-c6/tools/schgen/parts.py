"""Part specs (symbol, value, footprint, fields) for the ESP32-C6 Wi-Fi + BLE module.

Part choice follows docs/arch/CLAUDE.md rule 8 (owner, 2026-12-27): the most versatile industry-standard part that goes
into professional designs - established maker, long lifecycle, franchised distribution (DigiKey, Mouser, Arrow, Avnet,
element14, TME), standard footprint with second sources. LCSC stock is never a reason to pick a part.
MPN_Alt lists approved alternates; "drop-in" means same footprint and pinout.
"""

FPR = {"0402": "Resistor_SMD:R_0402_1005Metric", "0603": "Resistor_SMD:R_0603_1608Metric",
       "1206": "Resistor_SMD:R_1206_3216Metric"}
FPC = {"0402": "Capacitor_SMD:C_0402_1005Metric", "0603": "Capacitor_SMD:C_0603_1608Metric",
       "0805": "Capacitor_SMD:C_0805_2012Metric", "1206": "Capacitor_SMD:C_1206_3216Metric",
       "CP6x7": "Capacitor_SMD:CP_Elec_6.3x7.7"}
SOT23 = "Package_TO_SOT_SMD:SOT-23"


def S(lib, val, fp, mpn="", mfr="", alt="", notes="", dnp=False, in_bom=True):
    return {"lib": lib, "val": val, "fp": fp, "dnp": dnp, "in_bom": in_bom,
            "f": {"MPN": mpn, "Manufacturer": mfr, "MPN_Alt": alt, "Notes": notes}}


def rcode(val):
    """Yageo value code: the multiplier letter replaces the decimal point (4.7k -> 4K7, 10k -> 10K, 100 -> 100R)."""
    v = val.upper()
    if v[-1] not in "KM":
        return v.replace(".", "R") if "." in v else v + "R"
    return v[:-1].replace(".", v[-1]) if "." in v else v


def R(val, size="0603", notes="", dnp=False):
    """Thick film 1 %: Yageo RC series, drop-in alternates Vishay CRCW and Panasonic ERJ."""
    code = rcode(val)
    mpn = {"0402": "RC0402FR-07%sL", "0603": "RC0603FR-07%sL", "1206": "RC1206FR-07%sL"}[size] % code
    alt = {"0402": "Vishay CRCW0402 / Panasonic ERJ-2RKF (same value, 1 %)",
           "0603": "Vishay CRCW0603 / Panasonic ERJ-3EKF (same value, 1 %)",
           "1206": "Vishay CRCW1206 / Panasonic ERJ-8ENF (same value, 1 %)"}[size]
    return S("Device:R", val, FPR[size], mpn, "Yageo", alt, notes=notes, dnp=dnp)


def RSURGE_4K7(notes=""):
    """4.7 k 0805 anti-surge thick film, 0.5 W: input load resistor (0.12 W at 24 V, 0.23 W at 33 V)."""
    return S("Device:R", "4.7k", "Resistor_SMD:R_0805_2012Metric", "ERJ-P06F4701V", "Panasonic",
             "Vishay CRCW08054K70FKEAHP (pulse-proof 0.5 W, drop-in)", notes=("0.5 W; " + notes).rstrip("; "))


def RSURGE_56(notes=""):
    """56 R 2512 2 W: half of a bus termination. Stands a 24 V miswire even when the PTC does not trip (cold board)."""
    return S("Device:R", "56", "Resistor_SMD:R_2512_6332Metric", "CRM2512-FX-56R0ELF", "Bourns",
             "Vishay CRCW251256R0FKEGHP (1.5 W, drop-in)", notes=("2 W; " + notes).rstrip("; "))


_CAPS = {
    ("100n", "0402"): ("GRM155R71H104KE14D", "Murata", "Samsung CL05B104KB5NNNC / TDK C1005X7R1H104K050BB", "50 V X7R"),
    ("100p", "0402"): ("GRM1555C1H101JA01D", "Murata", "Samsung CL05C101JB5NNNC / TDK C1005C0G1H101J050BA", "50 V C0G"),
    ("10n", "0402"): ("GRM155R71H103KA88D", "Murata", "Samsung CL05B103KB5NNNC / TDK C1005X7R1H103K050BB", "50 V X7R"),
    ("10n 100V", "0603"): ("GCM188R72A103KA37D", "Murata", "Samsung CL10B103KC8NNNC / KEMET C0603C103K1RACTU", "100 V X7R"),
    ("470n", "0603"): ("CL10B474KA8NNNC", "Samsung", "Murata GRM188R71E474KA12D / TDK C1608X7R1E474K080AE", "25 V X7R"),
    ("1u", "0603"): ("CL10B105KA8NNNC", "Samsung", "Murata GRM188R71E105KA12D / TDK C1608X7R1E105K080AB", "25 V X7R"),
    ("10u", "0805"): ("CL21B106KOQNNNE", "Samsung", "Murata GRM21BR71C106KE51L / TDK C2012X7R1C106K125AC", "16 V X7R"),
    ("22u", "0805"): ("CL21A226MPQNNNE", "Samsung", "Murata GRM21BR61A226ME44L / TDK C2012X5R1A226M125AB", "10 V X5R"),
    ("22u", "1206"): ("CL31A226KAHNNNE", "Samsung", "Murata GRM31CR61E226KE15L / TDK C3216X5R1E226M160AB", "25 V X5R"),
    ("10u", "1206"): ("CL31A106KBHNNNE", "Samsung", "Murata GRM31CR61H106KA12L / Samsung CL31B106KBHNNNE (X7R)", "50 V X5R"),
    ("47u", "CP6x7"): ("EEE-FK1H470P", "Panasonic", "Nichicon UUD1H470MCL1GS", "50 V 105 C aluminium electrolytic"),
}


def C(val, size="0402", notes="", dnp=False):
    lib = "Device:C_Polarized" if size.startswith("CP") else "Device:C"
    mpn, mfr, alt, rating = _CAPS[(val, size)]
    return S(lib, val, FPC[size], mpn, mfr, alt, notes=("%s; %s" % (rating, notes)) if notes else rating, dnp=dnp)


# ---------------------------------------------------------------------- radio
WROOM = S("UC:ESP32-C6-WROOM-1", "ESP32-C6-WROOM-1-N8", "UC:Espressif_ESP32-C6-WROOM-1", "ESP32-C6-WROOM-1-N8",
          "Espressif", alt="ESP32-C6-WROOM-1-N16 (16 MB flash, drop-in)",
          notes="pre-certified Wi-Fi 6 / BLE 5 / 802.15.4, PCB antenna, -40 to 85 C; antenna at the board edge, keep-out per "
                "datasheet v1.4 section 11; WROOM-1U (U.FL) for metal housings is a different footprint")

# ---------------------------------------------------------------------- power
SCHOTTKY = S("Device:D_Schottky", "B360A", "Diode_SMD:D_SMA", "B360A-13-F", "Diodes Inc",
             alt="Vishay SS36-E3/61T / onsemi MBRA340T3G (SMA, drop-in)", notes="60 V 3 A Schottky")
PTC750 = S("Device:Polyfuse", "0.75A", "Fuse:Fuse_1812_4532Metric", "MF-MSMF075/33X-2", "Bourns",
           alt="Littelfuse 1812L075/33DR (drop-in)", notes="0.75 A hold, 33 V")
TVS33CA = S("Device:D_TVS", "SMBJ33CA", "Diode_SMD:D_SMB", "SMBJ33CA", "Littelfuse", alt="Vishay SMBJ33CA-E3/52 (drop-in)",
            notes="600 W bidirectional: a reversed input (up to 32 V) does not make it conduct")
TVS33A = S("Device:D_Zener", "SMBJ33A", "Diode_SMD:D_SMB", "SMBJ33A", "Littelfuse", alt="Vishay SMBJ33A-E3/52 (drop-in)",
           notes="600 W unidirectional on BUS_V")
BUCK = S("Regulator_Switching:LMR51430", "LMR51420XDDCR", "Package_TO_SOT_SMD:TSOT-23-6", "LMR51420XDDCR",
         "Texas Instruments", alt="LMR51420YDDCR (1.1 MHz, with 4.7 uH) / Diodes AP64200SP-13 (footprint change)",
         notes="500 kHz PFM, 4.5-36 V in, 2 A; symbol LMR51430 (same SOT-23-6 pinout); VFB 0.6 V; family buck (PWR-10)")
L10 = S("Device:L", "10uH", "Inductor_SMD:L_Bourns_SRN6045TA", "SRN6045TA-100M", "Bourns",
        alt="Taiyo Yuden NRS6045T100MMGK / Sunlord SWPA6045S100MT (6 x 6 mm, check footprint)",
        notes="TI table: 500 kHz, 5 V out -> 10 uH, 2 x 22 uF; semi-shielded, 52 mohm, 3.2 A rms, 4.6 A saturation")
LDO = S("Regulator_Linear:TLV75733PDBV", "TLV75733PDYDR", "Package_TO_SOT_SMD:SOT-23-5", "TLV75733PDYDR",
        "Texas Instruments", alt="TLV75733PDBVR (SOT-23-5, hotter) / Diodes AP7361C-33E-13 (SOT-223, footprint change)",
        notes="1 A LDO; DYD package (thermal pad) per 02_Specifications 4.3 - footprint to make in UC-HW-Library, shared "
              "with the Fieldbus base card; 3V3 budget about 0.25 A at 85 C")

# ---------------------------------------------------------------------- USB
USBC = S("Connector:USB_C_Receptacle_USB2.0_16P", "USB-C",
         "Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal", "USB4105-GF-A", "GCT",
         notes="service port: 5 V power, USB Serial/JTAG console and flashing (no PD, PWR-9)")
USBLC6 = S("Power_Protection:USBLC6-2SC6", "USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6", "USBLC6-2SC6",
           "STMicroelectronics", alt="Nexperia PRTR5V0U2X (SOT-143B, footprint change)", notes="ESD on D+ / D- and VBUS")

# ---------------------------------------------------------------------- connectors
TB = "Connector_Phoenix_MC:PhoenixContact_MC_1,5_%d-G-3.81_1x%02d_P3.81mm_Horizontal"


def TERM(n, val, notes=""):
    """Pluggable 3.81 mm terminal (D-34) on the industry-standard MC 1,5 G-3.81 footprint, without screw flange (lowest cost).
    Header and plug always from one maker."""
    return S("Connector:Screw_Terminal_01x%02d" % n, val, TB % (n, n),
             "TBP02R1-381-%02dBE + TBP02P1-381-%02dBE" % (n, n), "Same Sky",
             alt="Phoenix Contact MC 1,5/%d-G-3,81 + MC 1,5/%d-ST-3,81 / Degson 15EDGRC-3.81-%02dP + 15EDGK-3.81-%02dP" % (n, n, n, n),
             notes=("header + plug, priced as a pair; check the drawing against the footprint before layout; " + notes).rstrip("; "))


MICROFIT = S("Connector_Generic:Conn_01x04", "STACK BUS",
             "Connector_Molex:Molex_Micro-Fit_3.0_43650-0400_1x04_P3.00mm_Horizontal", "43650-0400", "Molex",
             alt="Wurth WR-MPC3 662004231322 class (check footprint)",
             notes="pin 1 BUS_V, 2 GND, 3 A, 4 B (02_Specifications 1.2)")
BATSOCK = S("Connector_Generic:Conn_02x04_Odd_Even", "BATTERY", "Connector_PinSocket_2.54mm:PinSocket_2x04_P2.54mm_Vertical",
            "SSW-104-01-G-D", "Samtec", alt="Wurth 61300821821 (same footprint, 0.11 mm lower)",
            notes="battery-board socket, gold contacts, pin map 02_Specifications 3.2")
I2CPORT = S("Connector_Generic:Conn_01x04", "I2C PORT", "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal",
            "SM04B-SRSS-TB(LF)(SN)", "JST", alt="any JST SH 1.0 mm 4-pin right-angle, same footprint",
            notes="I2C accessory port, Qwiic / STEMMA QT order: 1 GND, 2 3V3, 3 SDA, 4 SCL (02_Specifications 3.4)")
TERMSW = S("Switch:SW_DIP_x02", "TERM", "Button_Switch_THT:SW_DIP_SPSTx02_Slide_9.78x7.26mm_W7.62mm_P2.54mm", "DS01-254-S-02BE",
           "Same Sky", alt="CTS 206-2ST / any standard 2-way DIP switch, 2.54 mm pitch, 7.62 mm rows, at least 25 mA switching",
           notes="bus termination (owner, 2026-12-30: standard 2-way DIP switch, levers on top): lever 1 = RS-485, lever 2 = CAN; "
                 "set both OFF in production")
HOLE = S("Mechanical:MountingHole_Pad", "M3", "MountingHole:MountingHole_3.2mm_M3_Pad_Via",
         notes="battery-board standoff (standoffs ship with the battery board)", in_bom=False)

# ---------------------------------------------------------------------- user interface
SW = S("Switch:SW_Push", "SW", "Button_Switch_SMD:SW_SPST_PTS645Sx43SMTR92", "PTS645SM43SMTR92 LFS", "C&K",
       alt="C&K PTS645SM50SMTR92 LFS / PTS645SM70SMTR92 LFS (taller, same terminals) / Aratas (ex-Omron) B3FS-1000P",
       notes="6 x 6 mm SMD tactile")
LED_G = S("Device:LED", "green", "LED_SMD:LED_0603_1608Metric", "LTST-C191KGKT", "Lite-On",
          alt="Wurth 150060GS75000 / Kingbright APT1608SGC", notes="0603 green")
LED_RGB = S("LED:WS2812B-2020", "RGB STATUS", "LED_SMD:LED_WS2812B-2020_PLCC4_2.0x2.0mm", "WS2812B-2020-V6", "Worldsemi",
            alt="Worldsemi WS2812B-2020 (older version, same pads, 0.6 mA when dark, -25 C)",
            notes="RGB status LED 2 x 2 mm, one data line, 12 mA per colour at full brightness, below 1 uA when dark, -40 to 85 C; "
                  "pins per datasheet V1.2: 1 DO, 2 GND, 3 DI, 4 VDD; moisture sensitive: bake before reflow if the bag was open")
# ---------------------------------------------------------------------- field IO
TVS_IO = S("Device:D_TVS", "SMAJ33CA", "Diode_SMD:D_SMA", "SMAJ33CA", "Littelfuse", alt="Vishay SMAJ33CA-E3/61 (drop-in)",
           notes="400 W bidirectional, 33 V working: one per input terminal")
OUTDRV = S("UC:DRV8844", "DRV8844", "Package_SO:HTSSOP-28-1EP_4.4x9.7mm_P0.65mm_EP3.4x9.5mm_Mask2.4x6.17mm_ThermalVias", "DRV8844PWPR",
           "Texas Instruments", alt="none with the same pinout; same task: TI DRV8955PPWPR, ST STSPIN948",
           notes="four push-pull outputs, 8-60 V, 0.24 ohm per switch (0.39 max at 85 C), trips at 3 A or more; check the thermal pad "
                 "size on the datasheet drawing before layout")
PMON = S("Sensor_Energy:PAC1954x-x4MX", "PAC1954", "Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.1x1.1mm", "PAC1954T-E/4MX", "Microchip",
         alt="none with the same pinout", notes="4-channel voltage and current monitor, 16 bit, 0-32 V, I2C address 0x10; two spare open-drain pins")
SHUNT = S("Device:R", "0.03", "Resistor_SMD:R_1206_3216Metric", "ERJ-8BWFR030V", "Panasonic", alt="Vishay WSL1206R0300FEA (drop-in, 0.25 W)",
          notes="current sense, 1 %, 3.3 A full scale; Kelvin connection")
CLAMP = S("Device:D_Schottky_Dual_CommonAnode_KKA", "BAS40-06", SOT23, "BAS40-06,215", "Nexperia", alt="Diodes BAS40-06-7-F / Infineon BAS40-06 (drop-in)",
          notes="keeps two monitor pins near 0 V when the output swings below ground")
PFET8 = S("UC:PMOS_SO8", "SI4401DDY", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "SI4401DDY-T1-GE3", "Vishay", alt="onsemi FDS4685 (drop-in)",
          notes="40 V, 15 mohm: blocks a reversed 24 V supply")
ZEN12 = S("Device:D_Zener", "12V", "Diode_SMD:D_SOD-123", "BZT52C12-7-F", "Diodes Inc", alt="onsemi MMSZ5242B (drop-in)", notes="gate protection")
LED_R = S("Device:LED", "red", "LED_SMD:LED_0603_1608Metric", "LTST-C191KRKT", "Lite-On", alt="Wurth 150060RS75000 / Kingbright APT1608SRCPRV", notes="0603 red")

# ---------------------------------------------------------------------- relays
RELAY = S("Relay:FINDER-34.51", "HF41F/5-ZS", "Relay_THT:Relay_SPDT_Finder_34.51_Vertical", "HF41F/5-ZS", "Hongfa",
          alt="Finder 34.51.7.005.0010 / Panasonic APF30205 / TE V23092-A1005-A301 (slim 5 mm class; check the footprint)",
          notes="changeover, 6 A at 250 VAC and 30 VDC, 5 V 34 mA coil, 28 x 5 x 15 mm; 4 kV coil to contact")
RFUSE = S("Device:Fuse", "T6.3A", "Fuse:Fuseholder_Clip-5x20mm_Keystone_3517_Inline_P23.11x6.76mm_D1.70mm_Horizontal",
          "021506.3MXP + 2 x 3517", "Littelfuse + Keystone", alt="any 5 x 20 mm T6.3A H 250 V ceramic fuse",
          notes="replaceable, in the common contact (SAF-2)")
D4148 = S("Diode:1N4148W", "1N4148W", "Diode_SMD:D_SOD-123", "1N4148W-7-F", "Diodes Inc", alt="Nexperia BAS16H / onsemi MMSD4148 (drop-in)", notes="coil kick-back")
PFETR = S("Transistor_FET:BSS84", "DMG2305UX", SOT23, "DMG2305UX-13", "Diodes Inc", alt="Nexperia PMV48XP / AOS AO3401A (drop-in)", notes="20 V P-channel, coil switch")
NFETR = S("Transistor_FET:BSS138", "DMG2302UK", SOT23, "DMG2302UK-7", "Diodes Inc", alt="Nexperia PMV16XN / AOS AO3400A (drop-in)", notes="20 V N-channel, full on at 2.5 V gate")


def TERM508(val, notes=""):
    """Pluggable 5.08 mm terminal, 300 V class, on the industry-standard MSTB 2,5 footprint (relay contacts)."""
    return S("Connector:Screw_Terminal_01x03", val, "Connector_Phoenix_MSTB:PhoenixContact_MSTBA_2,5_3-G-5,08_1x03_P5.08mm_Horizontal",
             "TBP01R1-508-03BE + TBP01P1-508-03BE", "Same Sky", alt="Phoenix Contact MSTBA 2,5/3-G-5,08 + MSTB 2,5/3-ST-5,08",
             notes=("header + plug, priced as a pair; check the drawing against the footprint before layout; " + notes).rstrip("; "))


def TERM508_2(val, notes=""):
    """Two-pole version of TERM508 (isolated inputs)."""
    return S("Connector:Screw_Terminal_01x02", val, "Connector_Phoenix_MSTB:PhoenixContact_MSTBA_2,5_2-G-5,08_1x02_P5.08mm_Horizontal",
             "TBP01R1-508-02BE + TBP01P1-508-02BE", "Same Sky", alt="Phoenix Contact MSTBA 2,5/2-G-5,08 + MSTB 2,5/2-ST-5,08",
             notes=("header + plug, priced as a pair; check the drawing against the footprint before layout; " + notes).rstrip("; "))


# ---------------------------------------------------------------------- isolated inputs, 5-300 V AC or DC
def RSURGE_2K2(notes=""):
    """2.2 k 1206 anti-surge thick film, 0.66 W, 500 V: one in each input line."""
    return S("Device:R", "2.2k", FPR["1206"], "ERJ-P08F2201V", "Panasonic", "Vishay CRCW12062K20FKEAHP (pulse-proof, drop-in)",
             notes=("0.66 W, 500 V; " + notes).rstrip("; "))


BRIDGE = S("Diode_Bridge:MB8S", "MB10S", "Package_SO:OnSemi_751EP_SOIC-4_3.9x4.725mm_P2.54mm", "MB10S", "onsemi",
           alt="Diodes MB10S-13 / MCC MB10S-TP (same MBS package; check the footprint)", notes="1000 V, 0.5 A bridge: the input takes AC and DC in either direction")
TVS440 = S("Device:D_Zener", "SMAJ440A", "Diode_SMD:D_SMA", "SMAJ440A", "Littelfuse", alt="Bourns SMAJ440A / Vishay SMAJ440A (drop-in)",
           notes="440 V working, breakdown 492-543 V: keeps Q below 600 V in a 1 kV surge")
DEPL = S("Transistor_FET_Other:Q_NMOS_Depletion_GSD", "BSS126", SOT23, "BSS126H6327XTSA2", "Infineon",
         alt="Microchip LND150K1-G (500 V, same pinout; needs a lower clamp voltage, test first)",
         notes="600 V depletion MOSFET as constant-current source: 0.45 to 0.8 mA whatever the input voltage")
OPTO = S("Isolator:LTV-817S", "VOL618A-3", "UC:Vishay_LSOP-4_7.5x4.1mm_P2.54mm", "VOL618A-3X001T", "Vishay",
         alt="Vishay VOL618A-3T (same, without VDE marking) / VOL617A-3X001T (less gain at low current, test first)",
         notes="5 kV isolation, 8 mm creepage and clearance, gain 100-200 % at 1 mA; pins 1 anode, 2 cathode, 3 emitter, 4 collector")


# ---------------------------------------------------------------------- serial ports
THVD = S("Interface_UART:THVD1420D", "THVD1420DR", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "THVD1420DR",
         "Texas Instruments", alt="ST ST3485EBDR (same pinout)",
         notes="3.3 V RS-485, 12 Mbit/s, 1/8 unit load, open / short / idle bus fail-safe, +/-12 kV IEC contact ESD, +/-16 V bus abs. max.")
SM712 = S("Diode:SM712_SOT23", "SM712", SOT23, "CDSOT23-SM712", "Bourns", alt="Semtech SM712.TCT / Littelfuse SM712-02HTG (drop-in)",
          notes="-7 V / +12 V RS-485 TVS")
PTC50 = S("Device:Polyfuse", "50mA", "Fuse:Fuse_1206_3216Metric", "MF-NSMF005/60X-2", "Bourns",
          alt="Littelfuse 1206L005/60 (check hold current)", notes="60 V, 50 mA hold; footprint to check (1206)")
CANX = S("UC:TCAN1044AV", "TCAN1044AVDRQ1", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "TCAN1044AVDRQ1", "Texas Instruments",
         alt="NXP TJA1044GT/3 / Microchip MCP2562-E/SN (same pinout; check that bus and RXD stay open with VIO off)",
         notes="CAN FD transceiver with separate logic supply VIO: 5 V on VCC, +/-58 V bus fault protection; VIO off = bus and "
               "RXD high impedance; AEC-Q100; pins per datasheet: 1 TXD, 2 GND, 3 VCC, 4 RXD, 5 VIO, 6 CANL, 7 CANH, 8 STB")
ESDCAN = S("Device:D_TVS_Dual_AAC", "ESD2CAN36", SOT23, "ESD2CAN36DBZRQ1", "Texas Instruments",
           alt="second source to find (36 V working, below 5 pF, SOT-23)",
           notes="CAN bus ESD, 36 V working so the port survives 24 V, 2.8 pF")
PFET = S("Transistor_FET:BSS84", "BSS84", SOT23, "BSS84,215", "Nexperia", alt="onsemi BSS84LT1G / Diodes BSS84-7-F (drop-in)",
         notes="switches the logic supply of the CAN transceiver (below 1 mA)")
# ---------------------------------------------------------------------- inputs
def R01(val, notes=""):
    """0.1 % 25 ppm thin film, 0603."""
    return S("Device:R", val, FPR["0603"], "RT0603BRD07%sL" % rcode(val), "Yageo",
             "Panasonic ERA-3AEB / Vishay TNPW0603 (same value, 0.1 %)", notes=("0.1 % 25 ppm; " + notes).rstrip("; "))


BC847 = S("Transistor_BJT:BC847", "BC847B", SOT23, "BC847B,215", "Nexperia", alt="onsemi BC847BLT1G / Diodes BC847B-7-F (drop-in)")

