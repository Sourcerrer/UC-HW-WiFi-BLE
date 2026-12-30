"""Wi-Fi + BLE module, ESP32-C6 design - one schematic file, one board (esp32-c6/wifi-ble-esp32c6.kicad_sch).

Each function is a framed, wired block. Run from anywhere:
    python3 esp32-c6/tools/schgen/wifi_ble.py <KiCad share/kicad/symbols dir>
Regenerating overwrites the sheet: edit this generator, or take the sheet over in KiCad and stop regenerating.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.abspath(os.path.join(HERE, "..", ".."))           # esp32-c6/: design folder and KiCad project folder
REPO = os.path.abspath(os.path.join(DESIGN, ".."))                # UC-HW-WiFi-BLE; lib/ is shared by every design
sys.path.insert(0, HERE)

import mksym                                                          # noqa: E402
from schgen import Design                                             # noqa: E402
from symlib import SymLib                                             # noqa: E402
from draw import Block, G                                             # noqa: E402
from pack import make_page                                            # noqa: E402
from parts import (R, C, RSURGE_4K7, RSURGE_56, WROOM, SCHOTTKY, PTC750, TVS33CA, TVS33A, BUCK, L10, LDO, USBC,    # noqa: E402
                   USBLC6, TERM, MICROFIT, BATSOCK, I2CPORT, TERMSW, HOLE, SW, LED_G, LED_RGB, LED_R, TVS_IO, OUTDRV, PMON, SHUNT, CLAMP, PFET8, ZEN12, THVD, SM712, PTC50,
                   CANX, ESDCAN, PFET, RELAY, RFUSE, D4148, PFETR, NFETR, TERM508, R01, BC847,
                   TERM508_2, RSURGE_2K2, BRIDGE, TVS440, DEPL, OPTO)

UCLIB = os.path.join(REPO, "lib", "symbols", "UC.kicad_sym")
IO = "bidirectional"

# ---------------------------------------------------------------------- UC library symbols (from the datasheet pin tables)
WROOM_PINS = {"1": ("GND", "power_in"), "2": ("3V3", "power_in"), "3": ("EN", "input"), "4": ("IO4", IO),
              "5": ("IO5", IO), "6": ("IO6", IO), "7": ("IO7", IO), "8": ("IO0", IO), "9": ("IO1", IO), "10": ("IO8", IO),
              "11": ("IO10", IO), "12": ("IO11", IO), "13": ("IO12", IO), "14": ("IO13", IO), "15": ("IO9", IO),
              "16": ("IO18", IO), "17": ("IO19", IO), "18": ("IO20", IO), "19": ("IO21", IO), "20": ("IO22", IO),
              "21": ("IO23", IO), "22": ("NC", "no_connect"), "23": ("IO15", IO), "24": ("RXD0/IO17", IO),
              "25": ("TXD0/IO16", IO), "26": ("IO3", IO), "27": ("IO2", IO), "28": ("GND", "power_in"),
              "29": ("GND", "power_in")}
TCAN_PINS = {"1": ("TXD", "input"), "2": ("GND", "power_in"), "3": ("VCC", "power_in"), "4": ("RXD", "output"),
             "5": ("VIO", "power_in"), "6": ("CANL", IO), "7": ("CANH", IO), "8": ("STB", "input")}
DRV_PINS = {"1": ("CP1", "passive"), "2": ("CP2", "passive"), "3": ("VCP", "passive"), "4": ("VM", "power_in"), "11": ("VM", "power_in"),
            "5": ("OUT1", "output"), "7": ("OUT2", "output"), "8": ("OUT3", "output"), "10": ("OUT4", "output"),
            "6": ("SRC12", "passive"), "9": ("SRC34", "passive"), "12": ("NC", "no_connect"), "13": ("NC", "no_connect"),
            "14": ("VNEG", "power_in"), "28": ("VNEG", "power_in"), "29": ("PAD", "power_in"), "15": ("V3P3OUT", "passive"),
            "16": ("~{RESET}", "input"), "17": ("~{SLEEP}", "input"), "18": ("~{FAULT}", "open_collector"), "19": ("LGND", "power_in"),
            "20": ("EN4", "input"), "21": ("IN4", "input"), "22": ("EN3", "input"), "23": ("IN3", "input"), "24": ("EN2", "input"),
            "25": ("IN2", "input"), "26": ("EN1", "input"), "27": ("IN1", "input")}

mksym.merge([
    mksym.build("ESP32-C6-WROOM-1", WROOM_PINS, {
        "left": ["3", None, "8", "9", "27", "26", "4", "5", "6", "7", "10", "15", "11", "12"],
        "right": ["13", "14", "23", "25", "24", "16", "17", "18", "19", "20", "21", None, None, "22"],
        "top": [None, None, None, "2"], "bottom": [None, None, "1", "28", "29"]},
        footprint="UC:Espressif_ESP32-C6-WROOM-1",
        datasheet="https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf",
        desc="ESP32-C6-WROOM-1 Wi-Fi 6 / BLE 5 / 802.15.4 module, PCB antenna; pins per datasheet v1.4 table 3-1 "
             "(29 = EPAD GND)", fields={"MPN": "ESP32-C6-WROOM-1-N8", "Manufacturer": "Espressif"}),
    mksym.build("TCAN1044AV", TCAN_PINS, {"left": [None, "1", "4", None, "8"], "right": [None, "7", "6"],
                                          "top": [None, "5", None, "3"], "bottom": [None, None, "2"]},
                footprint="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", datasheet="https://www.ti.com/lit/ds/symlink/tcan1044a-q1.pdf",
                desc="CAN FD transceiver with VIO logic supply, 5 V, +/-58 V bus fault protection, standby; SOIC-8",
                fields={"MPN": "TCAN1044AVDRQ1", "Manufacturer": "Texas Instruments"}),
    mksym.build("DRV8844", DRV_PINS, {
        "left": ["27", "25", "23", "21", None, "26", "24", "22", "20", "17", None, "16", None, "18", None, "15", None, None],
        "right": ["1", None, None, "2", None, "3", None, "5", None, "7", None, "8", None, "10", None, "12", "13"],
        "top": [None, None, "4", "11"], "bottom": ["19", "6", "9", "14", "28", "29"]},
        footprint="Package_SO:HTSSOP-28-1EP_4.4x9.7mm_P0.65mm_EP3.4x9.5mm_Mask2.4x6.17mm_ThermalVias",
        datasheet="https://www.ti.com/lit/gpn/drv8844",
        desc="Quad half-bridge (push-pull) driver, 8-60 V, 2.5 A; pins per datasheet SLVSBA2E table 4-1 (29 = PowerPAD, VNEG)",
        fields={"MPN": "DRV8844PWPR", "Manufacturer": "Texas Instruments"}),
    mksym.build("PMOS_SO8", {"1": ("S", "passive"), "2": ("S", "passive"), "3": ("S", "passive"), "4": ("G", "input"),
                             "5": ("D", "passive"), "6": ("D", "passive"), "7": ("D", "passive"), "8": ("D", "passive")},
                {"left": ["5", "6", "7", "8", None], "right": ["1", "2", "3"], "bottom": [None, None, "4"]}, ref="Q",
                footprint="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", datasheet="https://www.vishay.com/docs/68942/si4401dd.pdf",
                desc="P-channel MOSFET, SO-8 (1-3 source, 4 gate, 5-8 drain)", fields={}),
], UCLIB)

SYMDIRS = sys.argv[1:] + [os.path.join(REPO, "lib", "symbols")]
D = Design("wifi-ble-esp32c6", SymLib(SYMDIRS), root_uuid="3c9f6a2e-8d14-4f7b-a2c5-6e1b9d0f4a83")
D.repo_name = "UC-HW-WiFi-BLE (esp32-c6)"
D.date = "2026-12-30"
D.rev = "A (draft)"

# ---------------------------------------------------------------------- pin map (WROOM-1 pad, net, ESP32-C6 function)
PINS = [
    ("8", "DI1", "IO0 counter or input"), ("9", "DI2", "IO1 counter or input"), ("27", "DI3", "IO2 isolated input"),
    ("26", "DI4", "IO3 isolated input"), ("4", "OUT_EN", "IO4 enables outputs and relays (strap)"),
    ("5", "CAN_TX", "IO5 TWAI TX, or AI2 on ADC1_CH5 (strap)"), ("6", "CAN_RX", "IO6 TWAI RX, or AI1 on ADC1_CH6"),
    ("10", "LED_DATA", "IO8 RGB status LED, data (strap)"), ("15", "BOOT", "IO9 (strap; low = CAN, high = analog)"),
    ("7", "DO1", "IO7"), ("11", "DO2", "IO10"), ("12", "DO3", "IO11"), ("16", "DO4", "IO18"),
    ("25", "RS485_TX", "IO16 U0TXD"), ("24", "RS485_RX", "IO17 U0RXD"), ("19", "RS485_DE", "IO21"),
    ("17", "SB_TX", "IO19 UART1 TX"), ("18", "SB_RX", "IO20 UART1 RX"), ("23", "SB_DE", "IO15 (strap)"),
    ("20", "I2C_SDA", "IO22 I2C SDA"), ("21", "I2C_SCL", "IO23 I2C SCL"),
    ("13", "USB_DN", "IO12 USB D-"), ("14", "USB_DP", "IO13 USB D+"),
]
FUNC = {n: f for _, n, f in PINS}


def mcu(*nets):
    return "CONNECTS TO THE RADIO MODULE: " + ", ".join("%s %s" % (n, FUNC[n].split()[0]) for n in nets)


def unfitted(spec):
    """Pads on the board, part fitted only when ordered."""
    return dict(spec, dnp=True)


def named(spec, val):
    """Same part, another value text (buttons, terminals)."""
    return dict(spec, val=val)


def conn_fields(b, c):
    """Reference above and value below the pin column of a connector (keeps them off the pin numbers)."""
    ys = [b.P(c, p["num"])[1] for p in c.pins()]
    c.field_at = {"Reference": (0, min(ys) - c.y - 3.81, None), "Value": (0, max(ys) - c.y + 3.81, None)}
    return c


def lab_up(b, net, p, n=1):
    b.lab(net, b.w(p, (p[0], p[1] - n * G)), "u")


def lab_dn(b, net, p, n=1):
    b.lab(net, b.w(p, (p[0], p[1] + n * G)), "d")


def pull(b, net, ref, x, y, val="10k", rail="+3V3", note="", dnp=False):
    """Stand-alone pull-up (rail given) or pull-down (rail=None) with the net label on its free end."""
    r = b.add(R(val, notes=note, dnp=dnp), ref, x, y)
    if rail:
        b.rail(rail, b.P(r, "1"), "u")
        lab_dn(b, net, b.P(r, "2"))
    else:
        lab_up(b, net, b.P(r, "1"))
        b.gnd(b.P(r, "2"))
    return r


def to_gnd(b, spec, ref, net, x, y, rot=0, top="1", bot="2", gnd="GND"):
    """Vertical two-pin part: net label on the top pin, ground below."""
    c = b.add_at(spec, ref, top, (x, y), rot=rot)
    lab_up(b, net, b.P(c, top))
    b.gnd(b.P(c, bot), "d", gnd)
    return c


def fields_above(c):
    """Reference and value stacked above a part whose bottom pin drops to a ground symbol (TVS arrays)."""
    c.field_at = {"Reference": (0, -6.35, None), "Value": (0, -3.81, None)}
    return c


def join_gnd(b, c, pins, n=1, name="GND"):
    """Short stubs from several ground pins, joined, one ground symbol."""
    pts = [b.stub(c, p, n) for p in pins]
    pts.sort()
    b.w(pts[0], pts[-1])
    b.gnd(pts[len(pts) // 2], "d", name)


# ====================================================================== radio module
def radio(D):
    b = Block(D, "radio", "Radio module ESP32-C6-WROOM-1 - reset and boot buttons, RGB status LED, decoupling")
    u = b.add(WROOM, "U1", 76.2, 60.96)
    u.field_at = {"Value": (6.35, 26.67, "left"), "Reference": (3.81, -22.86, "left")}
    for pad, net, _ in PINS:
        b.pin_lab(u, pad, net, 2)
    b.pin_lab(u, "3", "EN", 2)
    b.pin_rail(u, "2", "+3V3", 1)
    join_gnd(b, u, ("1", "28", "29"))
    b.nc(u, "22")
    b.decap(C("22u", "0805", notes="Espressif: 22 uF + 0.1 uF at the 3V3 pin"), "C1", 45.72, 20.32)
    b.decap(C("100n"), "C2", 55.88, 20.32)
    # reset: 10 k + 1 uF (Espressif EN delay)
    y0 = 106.68
    pull(b, "EN", "R1", 20.32, y0, note="EN pull-up; with C3 the Espressif power-up delay")
    to_gnd(b, C("1u", "0603", notes="EN delay"), "C3", "EN", 33.02, y0 - 3.81)
    # boot: IO9 high = boot from flash; held low at reset = download mode (USB)
    sr = b.add_at(named(SW, "RESET"), "SW2", "1", (45.72, y0 - 3.81), rot=270)
    lab_up(b, "EN", b.P(sr, "1"))
    b.gnd(b.P(sr, "2"))
    pull(b, "BOOT", "R2", 66.04, y0, note="IO9 strap high: boot from flash; also keeps CAN off")
    rb = b.add_at(R("1k", notes="limits the current if SW1 is pressed while IO9 drives high"), "R3", "1", (78.74, y0 - 10.16))
    lab_up(b, "BOOT", b.P(rb, "1"))
    sw = b.add_at(named(SW, "BOOT"), "SW1", "1", b.P(rb, "2"), rot=270)
    b.gnd(b.P(sw, "2"))
    # RGB status LED: one data line from IO8, 5 V supply (needs 2.75 V for a high level, the ESP32 gives about 3.3 V)
    pull(b, "LED_DATA", "R4", 101.6, y0, note="IO8 strap high for USB download mode")
    b.lab("LED_DATA", (116.84, y0), "l")
    _, a = b.series(R("330", notes="damps the LED data line"), "R5", (116.84, y0), gap=2 * G)
    led = b.add_at(LED_RGB, "LED1", "3", (a[0] + 2 * G, y0))
    b.w(a, b.P(led, "3"))
    b.rail("+5V", b.P(led, "4"), "u")
    b.gnd(b.P(led, "2"))
    b.nc(led, "1")
    b.decap(C("100n", notes="at the RGB LED"), "C4", a[0] + 14 * G, y0 - 3.81, rail="+5V")
    b.explain('HOW IT WORKS',
              'U1 is the pre-certified ESP32-C6-WROOM-1-N8 (Wi-Fi 6, BLE 5, 802.15.4 for Thread / Matter; 8 MB flash; PCB antenna).',
              'Place it with the antenna at the board edge and keep copper, terminals and screws out of the keep-out of datasheet section 11.',
              'Reset: SW2 pulls EN low, the module restarts and all outputs go off; R1 / C3 delay EN at power-up. Boot: IO9 high (R2) boots from',
              'flash; hold SW1 and press SW2 for download mode over USB (USB Serial/JTAG on IO12 / IO13, no USB-UART chip).',
              'After boot IO9 selects the CAN port: low = CAN, high = two analog inputs; R3 keeps a press of SW1 harmless then.',
              'LED1 is an RGB LED with one data line (IO8); colour and brightness are set in firmware: about 1 mA at 10 % of one colour, 36 mA at full',
              'white, below 1 uA when dark. It keeps its last colour while the chip is in reset, so firmware sets it first thing after boot.',
              'R4 holds IO8 high at reset, as USB download mode needs. Boot pins of the ESP32-C6: only IO8 and IO9 choose the boot mode.',
              'Both are high in every reset (10 k, nothing on the board pulls them down but SW1). Firmware must never hold IO9 low through a reset',
              '(no GPIO hold on IO9). IO2 is a boot pin on the ESP32-C3, not on the C6. IO4, IO5 and IO15 are straps only',
              'for SDIO boot and the JTAG eFuse, both unused. IO18 - IO23 have a pull-up of about 45 k while the chip is in reset: the',
              'pull-down on RS485_DE is 4.7 k to beat it; DO4 may rise then, but OUT_EN keeps all outputs open. UART0 (IO16 / IO17) drives the field RS-485: its driver stays off at boot,',
              'so the ROM boot log never reaches the bus.',
              '', 'PIN MAP (pad, net, function) - all 23 GPIO used:')
    for i in range(0, len(PINS), 4):
        b.explain("   " + " | ".join("%s %s %s" % p for p in PINS[i:i + 4]))
    return b.finish()


# ====================================================================== power input
def power_input(D):
    b = Block(D, "power_input", "Power input - DC IN 5-32 V, BUS_V (stack) and USB-C 5 V, one Schottky each onto VIN_SYS")
    y = 20.32
    j = conn_fields(b, b.add_at(TERM(2, "DC IN 5-32V", "pin 1 = 0 V, pin 2 = +"), "J1", "2", (15.24, y), rot=180))
    p1 = b.P(j, "1")
    b.gnd(b.w(p1, (p1[0] + 2 * G, p1[1]), (p1[0] + 2 * G, p1[1] + 2 * G)))
    _, a = b.series(PTC750, "F1", b.P(j, "2"), gap=3 * G)
    xt = a[0] + 3 * G
    b.shunt(TVS33CA, "D1", (xt, y), top="A2", bot="A1", rot=90)
    xn = xt + 3 * G                                   # protected DC IN node
    xd = xt + 6 * G
    d2 = b.add_at(SCHOTTKY, "D2", "A", (xd, y), rot=180)
    b.w(a, b.P(d2, "A"))
    k = b.P(d2, "K")
    xe = k[0] + 10 * G
    b.w(k, (xe, y))
    b.shunt(TVS33A, "D4", (k[0] + 3 * G, y), top="K", bot="A", rot=270)
    b.flag((k[0] + 6 * G, y), "u")
    b.rail("BUS_V", (xe, y), "u")
    # VIN_SYS: DC IN through D3 (one diode drop), BUS_V through D5, USB through D6
    xs = xd + 16 * G
    y2, y3, y4 = y + 7 * G, y + 13 * G, y + 19 * G
    b.w((xn, y), (xn, y2))
    d3 = b.add_at(SCHOTTKY, "D3", "A", (xd, y2), rot=180)
    b.w((xn, y2), b.P(d3, "A"))
    b.w(b.P(d3, "K"), (xs, y2))
    b.rail("BUS_V", (xd - 4 * G, y3), "u")
    d5 = b.add_at(SCHOTTKY, "D5", "A", (xd, y3), rot=180)
    b.w((xd - 4 * G, y3), b.P(d5, "A"))
    b.w(b.P(d5, "K"), (xs, y3))
    b.lab("VBUS_USB", (xd - 4 * G, y4), "l")
    d6 = b.add_at(SCHOTTKY, "D6", "A", (xd, y4), rot=180)
    b.w((xd - 4 * G, y4), b.P(d6, "A"))
    b.w(b.P(d6, "K"), (xs, y4))
    b.w((xs, y2), (xs, y4))
    b.rail("VIN_SYS", (xs, y2), "u")
    b.w((xs, y3), (xs + 3 * G, y3))
    b.flag((xs + 3 * G, y3), "u")
    b.gnd((5.08, y + 22 * G))
    b.flag((5.08, y + 22 * G), "u")
    b.explain('HOW IT WORKS (02_Specifications 4.2)',
              'DC IN 5-32 V (J1) -> F1 PTC 0.75 A -> D1 bidirectional TVS -> D2 -> BUS_V: the module feeds the stack. D3 takes DC IN to',
              'VIN_SYS through one diode, so a 5 V input is not dropped twice (D2 then D5). BUS_V from the stack -> D5 -> VIN_SYS;',
              'D4 clamps BUS_V. USB-C 5 V -> D6 -> VIN_SYS only: USB powers this module, never the stack (PWR-5).',
              'A reversed DC IN is blocked by D2 / D3 and does not make D1 conduct. F1 also limits what this module can pass to the',
              'stack to 0.75 A: put the adapter on a module with a larger fuse when a big stack hangs off it (open point).')
    return b.finish()


# ====================================================================== 5 V buck, 3.3 V LDO, input monitor, PWR LED
def power_rails(D):
    b = Block(D, "power_rails", "5 V buck (LMR51420X, 500 kHz) - 3.3 V LDO (TLV757P) - PWR LED")
    ux, uy = 81.28, 30.48
    u = b.add(BUCK, "U1", ux, uy)
    u.field_at = {"Value": (-2.54, 10.16, "right")}
    vin = b.P(u, "VIN")
    x_in0 = vin[0] - 50.8
    b.w(vin, (x_in0, vin[1]))
    b.rail("VIN_SYS", (x_in0, vin[1]), "u")
    for i, (ref, spec) in enumerate((("C1", C("47u", "CP6x7", notes="input bulk, damps hot-plug ringing")),
                                     ("C2", C("10u", "1206")), ("C3", C("10u", "1206")),
                                     ("C4", C("100n", notes="at the VIN pin")))):
        b.shunt(spec, ref, (x_in0 + (3 + 3 * i) * G, vin[1]))
    en = b.P(u, "EN")
    b.w((en[0] - G, vin[1]), (en[0] - G, en[1]), en)
    b.gnd(b.P(u, "GND"))
    cb, sw, fb = b.P(u, "CB"), b.P(u, "SW"), b.P(u, "FB")
    c5 = b.add_at(C("100n", notes="bootstrap"), "C5", "2", (cb[0] + 2 * G, cb[1]))
    c5.field_at = {"Reference": (-2.54, -3.81, "right"), "Value": (-2.54, -1.27, "right")}
    b.w(cb, b.P(c5, "2"))
    c5t = b.P(c5, "1")
    b.w(c5t, (c5t[0] + 2 * G, c5t[1]), (c5t[0] + 2 * G, sw[1]))
    l1 = b.add_at(L10, "L1", "1", (sw[0] + 6 * G, sw[1]), rot=90)
    l1.field_at = {"Reference": (0, -5.08, None), "Value": (0, -2.54, None)}
    b.w(sw, b.P(l1, "1"))
    out = b.P(l1, "2")
    x_fb = out[0] + 3 * G
    r1 = b.add_at(R("100k", notes="TI table value"), "R1", "1", (x_fb, out[1]))
    r2 = b.add_at(R("13.7k", notes="5 V = 0.6 V x (1 + 100k / 13.7k) = 4.98 V (VREF 0.6 V)"), "R2", "1", b.P(r1, "2"))
    b.gnd(b.P(r2, "2"))
    fbn = b.P(r1, "2")
    b.w(fb, (x_fb - G, fb[1]), (x_fb - G, fbn[1]), fbn)
    x_end = x_fb + 13 * G
    b.w(out, (x_end, out[1]))
    for i, ref in enumerate(("C6", "C7")):
        b.shunt(C("22u", "1206", notes="TI table: 2 x 22 uF at 500 kHz, 5 V" if not i else ""), ref,
                (x_fb + (5 + 3 * i) * G, out[1]))
    b.rail("+5V", (x_end, out[1]), "u")
    b.flag((x_end - G, out[1]), "u")
    # LDO
    lx, ly = ux + 5 * G, uy + 30.48
    u2 = b.add(LDO, "U2", lx, ly)
    u2.field_at = {"Reference": (-5.08, -7.62, "left bottom"), "Value": (-5.08, -5.08, "left bottom")}
    pin = b.P(u2, "IN")
    xi = pin[0] - 8 * G
    b.rail("+5V", (xi, pin[1]), "u")
    b.w((xi, pin[1]), pin)
    pe = b.P(u2, "EN")
    b.w((pin[0] - G, pin[1]), (pin[0] - G, pe[1]), pe)
    b.shunt(C("10u", "0805"), "C8", (xi + 3 * G, pin[1]))
    po = b.P(u2, "OUT")
    xo = po[0] + 6 * G
    b.w(po, (xo, po[1]))
    b.shunt(C("10u", "0805"), "C9", (po[0] + 3 * G, po[1]))
    b.rail("+3V3", (xo, po[1]), "u")
    b.nc(u2, "NC")
    b.gnd(b.P(u2, "GND"))
    # PWR LED from +5V (also lit on the battery board, which holds +5V up)
    r = b.add(R("1k", notes="about 2-3 mA from +5V"), "R3", 50.8, ly - 5.08)
    b.rail("+5V", b.P(r, "1"), "u")
    led = b.add_at(named(LED_G, "PWR"), "LED1", "A", b.P(r, "2"), rot=90)
    b.gnd(b.P(led, "K"))
    b.explain('HOW IT WORKS',
              'U1 buck: VIN_SYS (4.5-32 V) -> +5V, 2 A, 500 kHz with 10 uH and 2 x 22 uF (TI table). EN is tied to VIN: the internal UVLO',
              '(3.9 V typ, 4.5 V max) starts it, so it also runs from USB (VIN_SYS about 4.55 V) - a divider would not start there.',
              'At a 5 V input +5V sits at about 4.4 V (dropout). C5 bootstraps the high-side switch. U2 LDO: +5V -> +3V3, 1 A;',
              'keep the 3V3 load near 0.25 A (LDO heat at 85 C, 02_Specifications S-5). The PWR LED runs from +5V, so it stays lit',
              'on the battery board.')
    return b.finish()


# ====================================================================== USB-C
def usb_c(D):
    b = Block(D, "usb_c", "USB-C service port - 5 V power, USB Serial/JTAG console and flashing (no PD)")
    j = b.add(USBC, "J1", 30.48, 45.72)
    j.field_at = {"Value": (2.54, -17.78, "left bottom")}
    b.lab("VBUS_USB", b.w(b.P(j, "A4"), (b.P(j, "A4")[0] + 6 * G, b.P(j, "A4")[1])), "r")
    b.pin_lab(j, "A5", "CC1", 2)
    b.pin_lab(j, "B5", "CC2", 6)
    for i, (net, ref) in enumerate((("CC1", "R1"), ("CC2", "R2"))):
        pull(b, net, ref, 76.2 + i * 6 * G, 81.28, val="5.1k", rail=None, note="Rd: sink, plain 5 V" if not i else "")
    dn = [b.stub(j, p, 2) for p in ("A7", "B7")]
    b.w(dn[0], dn[1])
    b.lab("USB_DN", b.w(dn[1], (dn[1][0] + 2 * G, dn[1][1])), "r")
    dp = [b.stub(j, p, 2) for p in ("A6", "B6")]
    b.w(dp[0], dp[1])
    b.lab("USB_DP", b.w(dp[0], (dp[0][0] + 2 * G, dp[0][1])), "r")
    for p in ("A8", "B8"):
        b.nc(j, p)
    b.gnd(b.P(j, "A1"))
    b.gnd(b.stub(j, "SH", 1))
    u = b.add(USBLC6, "U1", 99.06, 50.8)
    u.field_at = {"Reference": (-1.27, -6.35, "right bottom"), "Value": (2.54, 10.16, "left")}
    b.pin_lab(u, "1", "USB_DN", 2)
    b.pin_lab(u, "6", "USB_DN", 2)
    b.pin_lab(u, "3", "USB_DP", 2)
    b.pin_lab(u, "4", "USB_DP", 2)
    b.pin_lab(u, "5", "VBUS_USB", 2)
    b.gnd(b.P(u, "2"))
    b.explain('HOW IT WORKS',
              'J1 USB-C: 5.1 k on CC1 / CC2 asks for plain 5 V (no PD, PWR-9). VBUS -> D6 (power input) -> VIN_SYS powers this module only.',
              'D+ / D- go straight to the ESP32-C6 USB Serial/JTAG (IO13 / IO12): console, flashing and debugging, no USB-UART chip.',
              'U1 clamps ESD on D+ / D- and VBUS (flow-through: route the pair through its pads). The shell goes to ground.',
              'Note: the VIN_SYS bulk behind D6 (about 70 uF) is above the USB 2.0 10 uF inrush figure: fine for a service port, check in test.',
              '', mcu("USB_DN", "USB_DP"))
    return b.finish()


# ====================================================================== battery socket and I2C port
def battery(D):
    b = Block(D, "battery", "Battery-board socket (02_Specifications 3) and I2C accessory port (display) - fitted only when ordered")
    j = b.add(unfitted(BATSOCK), "J1", 30.48, 25.4)
    b.rail("+5V", b.stub(j, "1", 2), "u")
    b.rail("+5V", b.stub(j, "2", 2), "u")
    b.rail("GND", b.stub(j, "3", 2), "l")
    b.rail("GND", b.stub(j, "4", 2), "r")
    for pin, net, dx in (("5", "I2C_SDA", -G), ("6", "I2C_SCL", G)):
        p = b.P(j, pin)
        b.lab(net, b.w(p, (p[0] + dx, p[1]), (p[0] + dx, p[1] + 4 * G)), "d")
    for p in ("7", "8"):
        b.nc(j, p)
    q = conn_fields(b, b.add(unfitted(I2CPORT), "J2", 96.52, 25.4))
    p1, p2 = b.P(q, "1"), b.P(q, "2")
    b.gnd(b.w(p1, (p1[0] - 2 * G, p1[1]), (p1[0] - 2 * G, p1[1] - 2 * G)), "u")
    b.rail("+3V3", b.w(p2, (p2[0] - 5 * G, p2[1]), (p2[0] - 5 * G, p1[1] - 3 * G)), "u")
    b.pin_lab(q, "3", "I2C_SDA", 2)
    b.pin_lab(q, "4", "I2C_SCL", 2)
    for i, (net, ref, note) in enumerate((("I2C_SDA", "R1", "I2C pull-up (one pair for the bus)"), ("I2C_SCL", "R2", ""))):
        pull(b, net, ref, 53.34 + i * 5 * G, 30.48, val="4.7k", note=note)
    for i in range(1, 5):
        h = b.add(HOLE, "H%d" % i, 10.16 + i * 10.16, 50.8)
        b.gnd(b.P(h, "1"))
    b.explain('HOW IT WORKS', 'J1 and J2 are left out of the standard build; the pads stay. R1 / R2 pull up the I2C bus of the output monitor. The optional battery board plugs onto J1 (4 M3 standoffs H1-H4). Pins 1 / 2 = +5V both ways: the host 5 V feeds',
              'the charger; on loss of input the board holds +5V up from the cell (BQ25601 boost). The buck output is then held up with its',
              'input gone: the high-side body diode back-feeds VIN_SYS, and D2 / D3 / D5 / D6 stop it reaching the inputs.',
              'I2C on J1 pins 5 / 6 reaches the charger. J2 brings the same bus out for a small I2C display (accessory): Qwiic / STEMMA QT',
              'order, JST SH 1.0 mm. R1 / R2 are the only pull-ups on the bus. BAT_INT_N and BAT_DET_N (pins 7 / 8) are not connected:',
              'no free GPIO, firmware polls the charger over I2C.', '', mcu("I2C_SDA", "I2C_SCL"))
    return b.finish()


# ====================================================================== stack bus
def stack_bus(D):
    b = Block(D, "stack_bus", "Stack bus - 2 x Micro-Fit 3.0, non-isolated RS-485 (02_Specifications 1)")
    u = b.add(THVD, "U1", 45.72, 30.48)
    u.field_at = {"Value": (-2.54, 17.78, "right")}
    b.pin_lab(u, "1", "SB_RX", 5)
    b.rail("GND", b.stub(u, "2", 1), "l")
    b.pin_lab(u, "3", "SB_DE", 5)
    b.pin_lab(u, "4", "SB_TX", 5)
    b.pin_lab(u, "6", "SB_A", 2)
    b.pin_lab(u, "7", "SB_B", 2)
    b.pin_rail(u, "8", "+3V3")
    b.gnd(b.P(u, "5"))
    b.decap(C("100n"), "C1", 25.4, 10.16)
    pull(b, "SB_DE", "R1", 20.32, 63.5, rail=None, note="driver off in reset (IO15 strap low)")
    tv = fields_above(b.add(SM712, "D1", 81.28, 53.34))
    b.pin_lab(tv, "1", "SB_A", 1)
    b.pin_lab(tv, "2", "SB_B", 1)
    b.gnd(b.P(tv, "3"))
    for i, ref in enumerate(("J1", "J2")):
        j = conn_fields(b, b.add(MICROFIT, ref, 116.84 + i * 40.64, 30.48))
        b.rail("BUS_V", b.stub(j, "1", 2), "u")
        g2 = b.stub(j, "2", 7)
        b.gnd(b.w(g2, (g2[0], g2[1] + 4 * G)))
        b.pin_lab(j, "3", "SB_A", 2)
        b.pin_lab(j, "4", "SB_B", 2)
    b.explain('HOW IT WORKS', 'Non-isolated RS-485 between modules on UART1, DE on IO15 (R1 keeps the driver off in reset).',
              '~RE is tied low: the receiver always listens, so the node hears its own frames (collision check).',
              'J1 and J2 pass BUS_V, GND, A, B straight through, so modules stack in any order. D1 clamps surges on the pair.',
              'Only modules connect here, never field devices (owner, 2026-12-28). Token passing, encrypted (02_Specifications 1.4, 1.5).',
              'No termination on this module (02_Specifications S-1).', '', mcu("SB_TX", "SB_RX", "SB_DE"))
    return b.finish()


# ====================================================================== RS-485
def term_right(b, c):
    """Terminal block: reference above the pins, value to the right of the body (clear of the pin-3 ground symbol)."""
    ys = [b.P(c, p["num"])[1] for p in c.pins()]
    c.field_at = {"Reference": (0, min(ys) - c.y - 3.81, None), "Value": (3.81, 0, "left")}
    return c


def rs485(D):
    b = Block(D, "rs485", "Field RS-485 (protocol set by configuration) - THVD1420 3.3 V, PTCs, TVS; termination by switch")
    ux, uy = 45.72, 30.48
    u = b.add(THVD, "U1", ux, uy)
    u.field_at = {"Value": (-2.54, 17.78, "right")}
    b.pin_lab(u, "1", "RS485_RX", 5)
    de, re = b.stub(u, "3", 1), b.stub(u, "2", 1)
    b.w(de, re)
    b.lab("RS485_DE", b.w(de, (de[0] - 4 * G, de[1])), "l")
    b.pin_lab(u, "4", "RS485_TX", 5)
    b.pin_lab(u, "6", "485_A", 2)
    b.pin_lab(u, "7", "485_B", 2)
    b.pin_rail(u, "8", "+3V3")
    b.gnd(b.P(u, "5"))
    b.decap(C("100n"), "C1", 25.4, 10.16)
    # bus side: PTCs towards the terminal, TVS and termination behind them
    xp = ux + 24 * G
    for net, ref, out, dy, gap in (("485_A", "F1", "RS485_A", -4 * G, G), ("485_B", "F2", "RS485_B", -2 * G, 5 * G)):
        p = (xp, uy + dy)
        b.lab(net, p, "l")
        _, e2 = b.series(PTC50, ref, p, gap=gap)
        b.lab(out, b.w(e2, (xp + 12 * G, e2[1])), "r")
    tv = fields_above(b.add(SM712, "D1", ux + 28 * G, uy + 4 * G))
    b.pin_lab(tv, "1", "485_A", 1)
    b.pin_lab(tv, "2", "485_B", 1)
    b.gnd(b.P(tv, "3"))
    t = term_right(b, b.add_at(TERM(3, "A B GND"), "J1", "1", (ux + 54 * G, uy - 10 * G)))
    b.pin_lab(t, "1", "RS485_A", 2)
    b.pin_lab(t, "2", "RS485_B", 2)
    b.gnd(b.stub(t, "3", 2), "d")
    pull(b, "RS485_DE", "R2", 20.32, 63.5, val="4.7k", rail=None, note="driver off and receiver on in reset: beats the 45 k reset pull-up of IO21")
    pull(b, "RS485_RX", "R3", 30.48, 63.5, note="RO goes high-Z while ~RE is high (sending): keeps UART RX idle")
    b.explain('HOW IT WORKS',
              'U1 is a 3.3 V RS-485 transceiver (TI THVD1420, the same part as the stack bus), +/-12 kV IEC contact ESD. Field devices only.',
              'Not isolated: terminal pin 3 is the module ground, the reference for the other devices on the bus.',
              'DE and ~RE tied (one GPIO): receiver on unless sending; R3 holds RX high while the receiver is off; R2 keeps the driver',
              'off in reset, so the ROM boot log on UART0 never reaches the bus. F1 / F2 (60 V PTC) towards the terminal, D1 (SM712)',
              'and the switched 120 R termination (next block) behind them: a 24 V miswire trips the PTCs instead of burning U1.',
              'Idle, open or shorted bus reads as idle (fail-safe receiver).',
              '', mcu("RS485_TX", "RS485_RX", "RS485_DE"))
    return b.finish()


# ====================================================================== bus terminations
def termination(D):
    b = Block(D, "termination", "Bus termination switch - lever 1 RS-485, lever 2 CAN, set from outside the enclosure")
    sw = b.add(TERMSW, "SW1", 40.64, 40.64)
    sw.field_at = {"Reference": (0, -7.62, None), "Value": (0, 7.62, None)}
    p1, p2, p3, p4 = (b.P(sw, n) for n in "1234")
    b.lab("485_A", b.w(p1, (p1[0] - 2 * G, p1[1]), (p1[0] - 2 * G, p1[1] - 3 * G), (p1[0] - 4 * G, p1[1] - 3 * G)), "l")
    b.lab("CAN_H", b.w(p2, (p2[0] - 2 * G, p2[1]), (p2[0] - 2 * G, p2[1] + 3 * G), (p2[0] - 4 * G, p2[1] + 3 * G)), "l")
    # 2 x 56 R, 2 W each: 24 V across a bus is 0.2 A, and a cold PTC may not trip (tools/resistor_power.py)
    e = b.w(p4, (p4[0] + 2 * G, p4[1]), (p4[0] + 2 * G, p4[1] - 3 * G))
    for ref, note in (("R1", "RS-485 termination, half of 120 R"), ("R2", "")):
        c, e = b.series(RSURGE_56(notes=note), ref, e, gap=3 * G)
        c.field_at = {"Reference": (0, -5.08, None), "Value": (0, -2.54, None)}
    b.lab("485_B", b.w(e, (e[0] + 2 * G, e[1])), "r")
    e = b.w(p3, (p3[0] + 2 * G, p3[1]), (p3[0] + 2 * G, p3[1] + 3 * G))
    for spec, ref in ((PTC50, "F1"), (RSURGE_56(notes="CAN termination, half of 120 R"), "R3"), (RSURGE_56(), "R4")):
        c, e = b.series(spec, ref, e, gap=3 * G)
        c.field_at = {"Reference": (0, 2.54, None), "Value": (0, 5.08, None)}
    b.lab("CAN_L", b.w(e, (e[0] + 2 * G, e[1])), "r")
    b.explain('HOW IT WORKS', 'Switch a termination ON only on the module at the end of that bus. Set the CAN lever to OFF when the port is used for analog',
              'inputs: ON ties AI1 and AI2 together (wrong readings, no damage). The levers are on top: place SW1 near the RS-485 and CAN',
              'terminals, under an opening in the enclosure face above the board. Label: "TERM  RS-485 / CAN  ON", note "CAN off for analog".',
              'Current is below 45 mA in normal use. 24 V across a bus gives about 0.2 A until the PTC trips (about 1 s, below -20 C perhaps',
              'never): the 2 W resistors stand that. It is above the switch rating (100 mA carrying), so it must be tested on the first boards. Move the levers with the bus idle. The RS-485 PTCs are at its terminal; F1 protects the CAN branch.')
    return b.finish()


# ====================================================================== CAN or two analog inputs
def ai_row(b, k, bus, line, x, y):
    """Analog input k: bus pin -> 33.2 k / 3.65 k -> 100 nF -> 4.7 k -> the ESP32-C6 pin shared with the CAN transceiver."""
    n = 10 * k
    first = k == 1
    b.lab(bus, (x, y), "l")
    _, m = b.series(R01("33.2k", notes="10 V -> 0.99 V, 33 V -> 3.27 V" if first else ""), "R%d" % (n + 1), (x, y), gap=G)
    b.shunt(R01("3.65k", notes="divider bottom" if first else ""), "R%d" % (n + 2), (m[0] + 2 * G, y))
    b.shunt(C("100n", notes="ADC filter" if first else ""), "C%d" % (n + 1), (m[0] + 6 * G, y))
    _, e = b.series(R("4.7k", notes="keeps the filter off the CAN logic lines; limits fault current" if first else ""), "R%d" % (n + 3), m, gap=9 * G)
    b.lab(line, b.w(e, (e[0] + 2 * G, y)), "r")


def can(D):
    b = Block(D, "can", "CAN, or two 0-10 V analog inputs AI1 / AI2 - selected in firmware by IO9")
    ux, uy = 45.72, 30.48
    u = b.add(CANX, "U1", ux, uy)
    u.field_at = {"Reference": (-10.16, -8.89, "right"), "Value": (-2.54, 13.97, "right")}
    b.pin_lab(u, "1", "CAN_TX", 3)
    b.pin_lab(u, "4", "CAN_RX", 3)
    b.rail("GND", b.stub(u, "8", 1), "l")
    b.pin_lab(u, "7", "CAN_H", 2)
    b.pin_lab(u, "6", "CAN_L", 2)
    b.pin_rail(u, "5", "VIO_CAN", 1)
    b.pin_rail(u, "3", "+5V", 3)
    b.gnd(b.P(u, "2"))
    b.decap(C("100n", notes="at VCC"), "C1", 83.82, 15.24, rail="+5V")
    # logic supply switch: IO9 low = VIO on = CAN
    q = b.add(PFET, "Q1", -15.24, 25.4, mirror="x")
    q.field_at = {"Reference": (5.08, -1.27, "left"), "Value": (5.08, 1.27, "left")}
    b.rail("+3V3", b.P(q, "S"), "u")
    g = b.P(q, "G")
    b.lab("BOOT", b.w(g, (g[0] - 2 * G, g[1])), "l")
    d = b.w(b.P(q, "D"), (b.P(q, "D")[0], b.P(q, "D")[1] + G))
    b.w(d, (d[0] + 11 * G, d[1]))
    b.shunt(C("100n", notes="at VIO"), "C2", (d[0] + 5 * G, d[1]))
    b.shunt(R("2.2k", notes="empties VIO in 0.2 ms after a reset, so the bus is released at once"), "R1", (d[0] + 9 * G, d[1]))
    b.rail("VIO_CAN", (d[0] + 11 * G, d[1]), "u")
    b.flag(d, "d")
    # bus side
    tv = fields_above(b.add(ESDCAN, "D1", ux + 28 * G, uy + 4 * G))
    b.pin_lab(tv, "1", "CAN_H", 1)
    b.pin_lab(tv, "2", "CAN_L", 1)
    b.gnd(b.P(tv, "3"))
    t = term_right(b, b.add_at(TERM(3, "CAN-H/AI1 CAN-L/AI2 GND"), "J1", "1", (ux + 46 * G, uy)))
    b.pin_lab(t, "1", "CAN_H", 2)
    b.pin_lab(t, "2", "CAN_L", 2)
    b.gnd(b.stub(t, "3", 2), "d")
    y2 = uy + 17 * G
    ai_row(b, 1, "CAN_H", "CAN_RX", -10.16, y2)
    ai_row(b, 2, "CAN_L", "CAN_TX", 91.44, y2)
    b.explain('HOW IT WORKS - firmware selects the use of this port with IO9 (BOOT); nothing to re-solder',
              'CAN (IO9 low): Q1 powers the logic side of U1 (TI TCAN1044AV). CAN 2.0 up to 1 Mbit/s from the radio module TWAI. Firmware sets',
              'CAN_TX high before it pulls IO9 low. VCC is +5V: CAN needs at least 6 V at the supply input, and does not run from USB.',
              'Analog (IO9 high, also at power-up and in reset): U1 has no logic supply and leaves the bus pins and CAN_RX open. AI1 = terminal pin 1,',
              'AI2 = pin 2, 0-10 V, about 37 k input resistance; 10 V reads 0.99 V, ADC range 0-1.0 V, calibrate in production. Leakage of U1 can',
              'move the reading by up to 0.8 %. A 4-20 mA sensor needs a 500 R resistor across the terminal. CAN termination OFF for analog.',
              'Protection: U1 stands +/-58 V on the bus, D1 clamps ESD; 33 V on an analog input gives 3.27 V at the pin, -24 V draws 0.2 mA from it.',
              'Not isolated: terminal pin 3 is the module ground.', '', mcu("CAN_TX", "CAN_RX", "BOOT"))
    return b.finish()


# ====================================================================== digital inputs
def di_row(b, k, x, y):
    """One digital input: clamp, pulse-proof load to COM, 100 k / 22 k -> NPN, LED in its collector."""
    n = 10 * k
    first = k == 1

    def at(c, r):
        return (x + c * G, y + r * G)

    b.lab("DI%d_IN" % k, at(0, 0), "l")
    b.w(at(0, 0), at(13, 0))
    b.shunt(TVS_IO, "D%d" % (n + 1), at(2, 0), top="A2", bot="A1", rot=90)
    rl = b.add_at(RSURGE_4K7(notes="load for sensors and contacts: 5 mA at 24 V" if first else ""), "R%d" % n, "1", at(8, 0))
    lab_dn(b, "DI_COM", b.P(rl, "2"))
    r1 = b.add_at(R("100k", notes="input switches at about 3.5 V" if first else ""), "R%d" % (n + 1), "1", at(13, 0), rot=90)
    q = b.add_at(BC847, "Q%d" % (n + 1), "B", at(24, 0))
    q.field_at = {"Reference": (5.08, -1.27, "left"), "Value": (5.08, 1.27, "left")}
    b.w(b.P(r1, "2"), b.P(q, "B"))
    b.shunt(R("22k", notes="keeps the base above -6 V with -33 V on the input" if first else ""), "R%d" % (n + 2), at(17, 0))
    b.shunt(C("100p", notes="keeps the radio's own field out of the base" if first else ""), "C%d" % (n + 1), at(20.5, 0))
    b.gnd(b.P(q, "E"))
    c = b.P(q, "C")
    b.pullup(R("47k", notes="input ON reads low" if first else ""), "R%d" % (n + 3), at(30, -2))
    r5 = b.add_at(R("2.2k", notes="LED about 0.5 mA, the same from 5 V to 24 V" if first else ""), "R%d" % (n + 4), "2", at(34, -2))
    led = b.add_at(named(LED_G, "DI%d" % k), "LED%d" % (n + 1), "K", b.P(r5, "1"), rot=90)
    b.rail("+3V3", b.P(led, "A"), "u")
    b.lab("DI%d" % k, b.w(c, at(38, -2)), "r")


def digital_inputs(D):
    b = Block(D, "digital_inputs", "Digital inputs DI1-DI2 - 5-24 V, each can count pulses, LED per input")
    t = term_right(b, b.add(TERM(3, "DI1 DI2 COM"), "J1", 20.32, 45.72))
    for i in (1, 2):
        b.pin_lab(t, str(i), "DI%d_IN" % i, 2)
    b.pin_lab(t, "3", "DI_COM", 2)
    dc = b.add(TVS_IO, "D1", 20.32, 81.28, rot=90)
    lab_up(b, "DI_COM", b.P(dc, "A2"))
    b.gnd(b.P(dc, "A1"))
    for k in (1, 2):
        di_row(b, k, 63.5, 40.64 + (k - 1) * 45.72)
    b.explain('HOW IT WORKS (one channel; both are the same circuit)',
              '5 V to 24 V: above 4.5 V is ON, below 1.5 V is OFF (switches at about 3.5 V). Q11 does the switching and the input ON reads low.',
              'The LED hangs in the collector of Q11, not in series with the input: equally bright at 5 V and at 24 V. Pulses up to 20 kHz; the',
              'ESP32-C6 counts both in hardware (or one encoder). An input can also wake the module from sleep.',
              'COM sets the sensor type: COM to 0 V for PNP sensors and contacts to +; COM to + for NPN sensors, open collectors and contacts to 0 V.',
              'Every input stands 33 V, reversed too (D11). Not isolated: the reference is the module 0 V.',
              '', mcu("DI1", "DI2"))
    return b.finish()


# ====================================================================== isolated inputs
def iso_row(b, k, x, y):
    """One isolated input: series resistors, bridge, clamp, constant-current MOSFET, optocoupler, then the DI1/DI2 output stage."""
    n = 10 * (k - 2)
    first = k == 3

    def at(c, r):
        return (x + c * G, y + r * G)

    t = term_right(b, b.add_at(TERM508_2("DI%d 5-300V" % k), "J%d" % (k - 2), "1", at(0, -3), mirror="y"))
    t.field_at = {"Reference": (0, -5.08, None), "Value": (0, 7.62, None)}
    bx = 12
    r1, e1 = b.series(RSURGE_2K2("one in each line: limits a surge" if first else ""), "R%d" % (n + 1), at(0, -3), gap=3 * G)
    br = b.add_at(BRIDGE, "D%d" % (n + 1), "3", at(bx, -3))
    br.field_at = {"Reference": (6.35, -6.35, "left"), "Value": (6.35, -3.81, "left")}
    b.w(e1, at(bx, -3))
    p2 = b.P(t, "2")
    r2 = b.add_at(RSURGE_2K2(), "R%d" % (n + 2), "1", at(3, 3), rot=90)
    b.w(p2, (p2[0] + G, p2[1]), at(1, 3), at(3, 3))
    b.w(b.P(r2, "2"), at(bx, 3))
    # rectified side: + on row 0, return on row 9
    b.w(b.P(br, "2"), at(bx - 3, 9), at(33, 9))
    b.w(b.P(br, "1"), at(28, 0))
    d = b.add_at(TVS440, "D%d" % (n + 2), "K", at(19, 0), rot=270)
    b.w(b.P(d, "A"), at(19, 9))
    q = b.add_at(DEPL, "Q%d" % (n + 1), "D", at(28, 0))
    q.field_at = {"Reference": (5.08, -1.27, "left"), "Value": (5.08, 1.27, "left")}
    b.w(b.P(q, "S"), at(28, 4))
    b.add_at(R("3.3k", notes="sets the current: gate voltage / 3.3 k" if first else ""), "R%d" % (n + 3), "1", at(28, 4))
    g = b.P(q, "G")
    b.w(g, (g[0], at(0, 7)[1]), at(28, 7), at(33, 7))
    u = b.add_at(OPTO, "U%d" % (k - 2), "1", at(33, 7))
    u.field_at = {"Reference": (0, -7.62, None), "Value": (0, 6.35, None)}
    # logic side
    c4, e3 = b.P(u, "4"), b.P(u, "3")
    b.pullup(R("10k", notes="limits the optocoupler current to 0.3 mA" if first else ""), "R%d" % (n + 4), (c4[0] + G, c4[1]), to="+3V3")
    b.w(c4, (c4[0] + G, c4[1]))
    qx = (e3[0] + 11 * G, e3[1])
    b.w(e3, qx)
    b.shunt(R("22k", notes="takes the leakage of a hot optocoupler" if first else ""), "R%d" % (n + 5), (e3[0] + 4 * G, e3[1]))
    b.shunt(C("100p", notes="keeps the radio's own field out of the base" if first else ""), "C%d" % (n + 1), (e3[0] + 7.5 * G, e3[1]))
    q = b.add_at(BC847, "Q%d" % (n + 2), "B", qx)
    q.field_at = {"Reference": (5.08, -1.27, "left"), "Value": (5.08, 1.27, "left")}
    b.gnd(b.P(q, "E"))
    c = b.P(q, "C")
    b.pullup(R("47k", notes="input ON reads low" if first else ""), "R%d" % (n + 6), (qx[0] + 6 * G, c[1]))
    r5 = b.add_at(R("2.2k", notes="LED about 0.5 mA at any input voltage" if first else ""), "R%d" % (n + 7), "2", (qx[0] + 10 * G, c[1]))
    led = b.add_at(named(LED_G, "DI%d" % k), "LED%d" % (n + 1), "K", b.P(r5, "1"), rot=90)
    b.rail("+3V3", b.P(led, "A"), "u")
    b.lab("DI%d" % k, b.w(c, (qx[0] + 14 * G, c[1])), "r")


def isolated_inputs(D):
    b = Block(D, "isolated_inputs", "Isolated inputs DI3-DI4 - on/off, 5-300 V AC or DC, each isolated from the module and from the other")
    for k in (3, 4):
        iso_row(b, k, 25.4, 45.72 + (k - 3) * 63.5)
    b.explain('HOW IT WORKS (one channel; both are the same circuit)',
              '5 V to 300 V, AC or DC, either way round. The bridge D11 makes one polarity; Q11 lets through about 0.3 mA at 5 V and 0.45 to 0.8 mA from 10 V to 300 V,',
              'so the input never gets hot. That current lights the optocoupler U1; Q12 switches the ESP32 pin and the LED, as on DI1 and DI2. Input ON reads low.',
              'ON above 4.5 V, OFF below 1 V (switches between 1.4 and 3.6 V over temperature and parts). AC: the pin pulses at twice the mains frequency; firmware calls it ON when it saw a low in the last 20 ms.',
              'For on/off signals up to 100 Hz, not for fast counting. It does not measure the voltage.',
              'Very sensitive: a long open cable beside a mains cable, a lamp or an RC element across the contact can read as ON. Then put a load resistor across the input.',
              'Surge: 1 kV between the two wires (calculated). 2 kV and more to the module is held by the 8 mm distance and the optocoupler (5 kV).',
              'SAFETY - MAINS VOLTAGE: at least 8 mm creepage and clearance from J1 / J2, R, D, Q11 to everything else and between the two channels; no copper',
              'below U1 / U2, no ground plane under the input side. Terminals apart from the low-voltage terminals. Label "300 V". Feed mains signals from a fused circuit.',
              '', mcu("DI3", "DI4"))
    return b.finish()


# ====================================================================== digital outputs
def do_row(b, k, x, y):
    """One output: shunt, monitor taps, ESD capacitor, LED on the terminal side."""
    n = 10 * k
    first = k == 1
    b.lab("DRV_OUT%d" % k, (x, y), "l")
    rs, e = b.series(SHUNT, "R%d" % (n + 1), (x, y), gap=4 * G)
    rs.field_at = {"Reference": (0, -5.08, None), "Value": (0, -2.54, None)}
    for xs, net, ref in ((x + 2 * G, "SNS%dP" % k, n + 2), (e[0] + 2 * G, "SNS%dN" % k, n + 3)):
        r = b.shunt(R("1k", notes="limits the current into the monitor pins; the datasheet allows 1 k without error" if first else ""),
                    "R%d" % ref, (xs, y), to=None)
        lab_dn(b, net, b.P(r, "2"))
    b.shunt(C("10n 100V", "0603", notes="ESD at the terminal" if first else ""), "C%d" % (n + 1), (e[0] + 6 * G, y))
    r = b.shunt(R("22k", notes="LED about 1 mA at 24 V" if first else ""), "R%d" % (n + 4), (e[0] + 11 * G, y), to=None)
    led = b.add_at(named(LED_G, "DO%d" % k), "LED%d" % (n + 1), "A", b.P(r, "2"), rot=90)
    b.gnd(b.P(led, "K"))
    b.lab("DO%d_OUT" % k, b.w(e, (e[0] + 14 * G, y)), "r")


def digital_outputs(D):
    b = Block(D, "digital_outputs", "Digital outputs DO1-DO4 - push-pull, 9-30 V, up to 2 A, each output monitored over I2C")
    # driver
    u = b.add(OUTDRV, "U1", 63.5, 55.88)
    for pin, k in (("27", 1), ("25", 2), ("23", 3), ("21", 4)):
        b.pin_lab(u, pin, "DO%d" % k, 2)
    en = [b.stub(u, p, 2) for p in ("26", "24", "22", "20", "17")]
    b.w(en[0], en[-1])
    b.rail("+3V3", b.w(en[2], (en[2][0] - 2 * G, en[2][1])), "l")
    b.pin_lab(u, "16", "OUT_EN", 2)
    f = b.stub(u, "18", 2)
    b.lab("DRV_FAULT_N", f, "l")
    v = b.stub(u, "15", 3)
    b.shunt(C("470n", "0603", notes="datasheet: 0.47 uF"), "C1", v)
    p1, p2 = b.stub(u, "1", 3), b.stub(u, "2", 3)
    b.add_at(C("10n 100V", "0603", notes="charge pump"), "C2", "1", p1)
    assert b.P(b.sheet.comps[-1], "2") == p2
    _, q = b.series(C("100n", notes="charge pump store"), "C3", b.P(u, "3"), gap=4 * G)
    b.rail("VS_DO", q, "r")
    for pin, k in (("5", 1), ("7", 2), ("8", 3), ("10", 4)):
        b.pin_lab(u, pin, "DRV_OUT%d" % k, 2)
    t1, t2 = b.stub(u, "4", 1), b.stub(u, "11", 1)
    b.w(t1, t2)
    b.rail("VS_DO", t1, "u")
    join_gnd(b, u, ("19", "6", "9", "14", "28", "29"))
    # enable pull-down, fault LED
    pull(b, "OUT_EN", "R1", 15.24, 111.76, val="4.7k", rail=None, note="outputs open and relays off in reset, at boot and after a watchdog reset")
    r = b.add(R("1k", notes="fault LED about 1.3 mA"), "R2", 35.56, 111.76)
    b.rail("+3V3", b.P(r, "1"), "u")
    led = b.add_at(named(LED_R, "FAULT"), "LED1", "A", b.P(r, "2"), rot=90)
    lab_dn(b, "DRV_FAULT_N", b.P(led, "K"))
    # four outputs and the terminal
    for k in range(1, 5):
        do_row(b, k, 127.0 + ((k - 1) % 2) * 88.9, 22.86 + ((k - 1) // 2) * 38.1)
    t = term_right(b, b.add(TERM(6, "DO1-DO4 0V +24V"), "J1", 309.88, 40.64))
    for i in range(1, 5):
        b.pin_lab(t, str(i), "DO%d_OUT" % i, 2)
    b.rail("GND", b.stub(t, "5", 8), "l")
    b.pin_lab(t, "6", "24V_OUT_IN", 2)
    # load supply: reverse protection, surge clamp, storage
    x, y = 68.58, 111.76
    m = b.add(PFET8, "Q1", x + 12 * G, y)
    d = [b.P(m, p) for p in "5678"]
    b.w((d[0][0] - G, d[0][1]), (d[0][0] - G, d[3][1]))
    for p in d:
        b.w(p, (p[0] - G, p[1]))
    b.lab("24V_OUT_IN", b.w((d[0][0] - G, d[0][1]), (x, d[0][1])), "l")
    s_ = [b.P(m, p) for p in "123"]
    for p in s_:
        b.w(p, (p[0] + G, p[1]))
    b.w((s_[0][0] + G, s_[0][1]), (s_[0][0] + G, s_[2][1]))
    ys = s_[0][1]
    xs = s_[0][0] + G
    g = b.P(m, "4")
    gy = g[1] + G
    b.w(g, (g[0], gy))
    b.shunt(R("100k", notes="turns Q1 on"), "R3", (g[0], gy))
    z = b.add_at(ZEN12, "D1", "K", (xs + 4 * G, ys + G), rot=270)
    b.w((xs, ys), (xs + 30 * G, ys))
    b.w((xs + 4 * G, ys), b.P(z, "K"))
    b.w(b.P(z, "A"), (xs + 4 * G, gy), (g[0], gy))
    b.shunt(TVS33A, "D2", (xs + 9 * G, ys), top="K", bot="A", rot=270)
    b.shunt(C("47u", "CP6x7", notes="load supply storage"), "C4", (xs + 14 * G, ys))
    b.shunt(C("47u", "CP6x7"), "C5", (xs + 18 * G, ys))
    b.shunt(C("10u", "1206", notes="at the VM pins of U1 (datasheet: 10 uF)"), "C6", (xs + 22 * G, ys))
    b.shunt(C("100n", notes="at the second VM pin"), "C7", (xs + 26 * G, ys))
    b.flag((xs + 28 * G, ys), "u")
    b.rail("VS_DO", (xs + 30 * G, ys), "u")
    # monitor
    pm = b.add(PMON, "U2", 218.44, 121.92)
    for k, (p, n_) in enumerate((("11", "12"), ("13", "14"), ("8", "7"), ("10", "9")), 1):
        b.pin_lab(pm, p, "SNS%dP" % k, 2)
        b.pin_lab(pm, n_, "SNS%dN" % k, 2)
    b.pin_lab(pm, "4", "I2C_SCL", 2)
    b.pin_lab(pm, "5", "I2C_SDA", 2)
    b.pin_rail(pm, "16", "+3V3", 5)
    b.pin_lab(pm, "1", "RLY1_N", 2)
    b.pin_lab(pm, "15", "RLY2_N", 2)
    b.rail("GND", b.stub(pm, "6", 2), "r")
    b.pin_rail(pm, "2", "+3V3", 1)
    join_gnd(b, pm, ("3", "17"))
    b.decap(C("100n", notes="at the monitor"), "C8", 248.92, 139.7)
    for k in range(1, 5):
        c = b.add(CLAMP, "D%d" % (k + 2), 271.78 + ((k - 1) % 2) * 48.26, 104.14 + ((k - 1) // 2) * 27.94)
        b.pin_lab(c, "1", "SNS%dP" % k, 1)
        b.pin_lab(c, "2", "SNS%dN" % k, 1)
        b.pin_rail(c, "3", "GND", 0)
    b.explain('HOW IT WORKS',
              'U1 (TI DRV8844) drives each output to the load supply or to 0 V, so one output can source or sink, and two outputs together can run a DC motor',
              'both ways. The load supply (9-30 V) comes in on J1 pin 6, separate from the module supply; it needs an external fuse of 6 A or less.',
              'Enable: OUT_EN (IO4) low = all four outputs open and both relays off. That is the state in reset, at boot and after a watchdog reset. Firmware',
              'sets DO1-DO4 and the relay lines first, then raises OUT_EN. DOx high = output at the load supply, DOx low = output at 0 V.',
              'Load: 2 A on one output, about 1.1 A on all four at once at 60 C air (chip heat, calculated with TI board figures; check on the first board).',
              'Short circuit: U1 cuts the shorted output within about 5 us (3 A or more) and keeps it off; the red LED lights. A low pulse on OUT_EN clears it.',
              'Inductive loads: the current dies out through the low-side switch, no energy is burnt in a clamp. Capacitive loads above about 0.5 uF trip the',
              'protection at switch-on: firmware repeats short OUT_EN pulses until the load is charged (100 uF in about 0.1 s, calculated, to be tested).',
              'Diagnosis: U2 (PAC1954, I2C 0x10) reads voltage and current of every output, 3.3 A full scale, both directions: open load, short, overload,',
              'missing supply. The clamps D3 to D6 and the 1 k resistors protect its pins (-0.3 to 40 V). Its two spare pins switch the relays.',
              'Layout: Kelvin taps at the shunts; thermal pad of U1 on a large ground area with vias; C6 / C7 close to the VM pins.',
              '', mcu("DO1", "DO2", "DO3", "DO4", "OUT_EN", "I2C_SDA", "I2C_SCL"))
    return b.finish()


# ====================================================================== relays
def relay_row(b, k, x, y):
    n = 10 * k
    first = k == 1
    rel = b.add(RELAY, "K%d" % k, x, y)
    rel.field_at = {"Reference": (13.97, -2.54, "left"), "Value": (13.97, 1.27, "left")}
    a1, a2 = b.P(rel, "A1"), b.P(rel, "A2")
    q = b.add_at(PFETR, "Q%d" % (n + 1), "3", (a1[0], a1[1] - 2 * G), mirror="x")
    q.field_at = {"Reference": (5.08, -1.27, "left"), "Value": (5.08, 1.27, "left")}
    b.w(b.P(q, "3"), a1)
    b.rail("+5V", b.P(q, "2"), "u")
    g = b.P(q, "1")
    b.w((g[0] - 6 * G, g[1]), g)
    b.pullup(R("10k", notes="relay off until firmware pulls the line low" if first else ""), "R%d" % (n + 1), (g[0] - 3 * G, g[1]), to="+5V")
    b.lab("RLY%d_N" % k, (g[0] - 6 * G, g[1]), "l")
    top, bot = a1[1] - G, a2[1] + G
    b.w(a2, (a2[0], bot))
    d = b.add_at(D4148, "D%d" % (n + 1), "K", (a1[0] - 4 * G, a1[1] + 1.5 * G), rot=270)
    d.field_at = {"Reference": (-1.9, 6.35, "right"), "Value": (-1.9, 8.89, "right")}
    b.w((a1[0], top), (a1[0] - 8 * G, top))
    b.w((a1[0] - 4 * G, top), b.P(d, "K"))
    b.w(b.P(d, "A"), (a1[0] - 4 * G, bot))
    r = b.add_at(R("2.2k", notes="relay LED about 1.4 mA" if first else ""), "R%d" % (n + 2), "1", (a1[0] - 8 * G, top))
    led = b.add_at(named(LED_G, "RL%d" % k), "LED%d" % (n + 1), "A", b.P(r, "2"), rot=90)
    b.w(b.P(led, "K"), (a1[0] - 8 * G, bot), (a2[0], bot))
    lab_dn(b, "RLY_RET", (a2[0], bot))
    nc, no, com = b.P(rel, "12"), b.P(rel, "14"), b.P(rel, "11")
    xt = x + 27 * G
    t = term_right(b, b.add_at(TERM508("RELAY %d NC NO COM" % k), "J%d" % k, "1", (xt, y - G)))
    b.w(nc, (nc[0], y - 6 * G), (xt - 3 * G, y - 6 * G), (xt - 3 * G, b.P(t, "1")[1]), b.P(t, "1"))
    b.w(no, (no[0], y - 4 * G), (xt - 5 * G, y - 4 * G), (xt - 5 * G, b.P(t, "2")[1]), b.P(t, "2"))
    yc = y + 5 * G
    _, fe = b.series(RFUSE, "F%d" % k, (com[0], yc), gap=6 * G)
    b.w(com, (com[0], yc))
    b.w(fe, (xt - 3 * G, yc), (xt - 3 * G, b.P(t, "3")[1]), b.P(t, "3"))


def relays(D):
    b = Block(D, "relays", "Relays RL1-RL2 - potential-free changeover contacts, 6 A at 230 VAC or 30 VDC, fused - FITTED ONLY WHEN ORDERED")
    for k in (1, 2):
        relay_row(b, k, 53.34 + (k - 1) * 121.92, 45.72)
    q = b.add(NFETR, "Q1", 292.1, 40.64)
    b.lab("OUT_EN", b.w(b.P(q, "1"), (b.P(q, "1")[0] - 2 * G, b.P(q, "1")[1])), "l")
    lab_up(b, "RLY_RET", b.P(q, "3"))
    b.gnd(b.P(q, "2"))
    b.decap(C("10u", "0805", notes="coil supply"), "C1", 314.96, 40.64, rail="+5V")
    b.explain('HOW IT WORKS',
              'A relay is on only when two things agree: its RLYx_N line is low (spare pin of the output monitor PAC1954, set over I2C) and OUT_EN (IO4) is high (Q1).',
              'OUT_EN falls in every reset, so a crashed or restarting module always drops both relays. At power-up the lines are open and both relays are off.',
              'Coil 5 V, 34 mA each; D11 / D21 take the kick-back; the LED shows the coil. At a 5 V module supply +5V is only about 4.4 V: use 6 V or more for relays in heat.',
              'Contacts: 6 A resistive at 230 VAC or 30 VDC, isolated from all electronics (relay 4 kV). F1 / F2 are replaceable 5 x 20 mm fuses. Motors, valves and',
              'contactors need an RC element (AC) or a diode (DC) at the load. NOT for more than 30 VDC.',
              'STANDARD BUILD: this block is not fitted. Only R11 and R21 stay: they keep the two monitor pins (SLOW, GPIO) at a defined level.',
              'SAFETY - MAINS VOLTAGE: at least 8 mm creepage and clearance between contacts, fuses, J1 / J2 and everything else, a slot under the relays between coil',
              'and contacts, no copper of other nets below, contact tracks for 6 A (SAF-2). Terminals J1 / J2 apart from the low-voltage terminals. Label "230 V".',
              '', mcu("OUT_EN"))
    for c in b.sheet.comps:                                            # fitted only when ordered (owner, 2026-12-30: "do the changes")
        if not c.lib_id.startswith("power:") and c.ref not in ("R11", "R21"):
            c.dnp = True
    return b.finish()


# ====================================================================== page
blocks = [radio(D), power_input(D), power_rails(D), usb_c(D), battery(D), stack_bus(D), rs485(D), can(D),
          termination(D), digital_inputs(D), isolated_inputs(D), digital_outputs(D), relays(D)]
for blk in blocks:                                                     # the BOM groups parts by schematic block
    for c_ in blk.comps:
        if not c_.lib_id.startswith("power:"):
            c_.fields = dict(c_.fields, Block=blk.name)
page, _ = make_page(D, "wifi-ble-esp32c6", "Wi-Fi + BLE module - ESP32-C6 design",
                    blocks, 100)
refs, dup = D.write(DESIGN, page)
print("page (mm): %dx%d" % (page.page_w, page.page_h))
print("references:", len([r for r in refs if not r.startswith("#")]))
bad = {r: v for r, v in dup.items() if len({(p, u) for (_, p, u) in v}) != len(v)}
if bad:
    print("DUPLICATE REFERENCES:", sorted(bad)[:30])
