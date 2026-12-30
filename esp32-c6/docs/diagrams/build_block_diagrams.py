#!/usr/bin/env python3
"""Wi-Fi + BLE module block diagrams.

Style rule (owner, 2026-12-25): the main PCB is ONE outer rectangle with its
sub-blocks inside it (like an MCU architecture block); everything not on the
PCB (power supply, battery module, stack, field devices, cloud, PC) sits
outside, and arrows cross the PCB edge where a connector is. The antenna is
a built-in sub-block on the PCB.

Usage:  python3 build_block_diagrams.py   (writes the three SVGs, paths below)
"""
from pathlib import Path
from html import escape

DOCS = Path(__file__).resolve().parent.parent

FILL = {"pw": "#fdebd0", "mcu": "#d6eaf8", "io": "#d5f5e3", "iso": "#e8daef",
        "bus": "#fcf3cf", "rf": "#d1f2eb", "ext": "#f2f3f4", "misc": "#ebedef"}


class Svg:
    def __init__(self, w, h):
        self.w, self.h, self.o = w, h, []

    def box(self, x, y, w, h, lines, kind, title_size=14, size=11.5, dash=False, rx=7):
        d = ' stroke-dasharray="6 4"' if dash else ""
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{FILL[kind]}" stroke="#444" stroke-width="1.4"{d}/>')
        ty = y + 20
        for i, t in enumerate(lines):
            if i == 0:
                self.o.append(f'<text x="{x + 10}" y="{ty}" font-size="{title_size}" font-weight="bold">{escape(t)}</text>')
                ty += size + 7
            else:
                self.o.append(f'<text x="{x + 10}" y="{ty}" font-size="{size}" fill="#333">{escape(t)}</text>')
                ty += size + 4

    def path(self, pts, both=False, dash=False, label=None, lx=None, ly=None):
        d = "M" + " L".join(f"{x},{y}" for x, y in pts)
        m = ' marker-end="url(#a)"' + (' marker-start="url(#a)"' if both else "")
        ds = ' stroke-dasharray="5 4"' if dash else ""
        self.o.append(f'<path d="{d}" fill="none" stroke="#444" stroke-width="1.4"{m}{ds}/>')
        if label:
            self.o.append(f'<text x="{lx}" y="{ly}" font-size="10.5" fill="#555">{escape(label)}</text>')

    def text(self, x, y, t, size=12, bold=False, fill="#1d2731", anchor="start"):
        b = ' font-weight="bold"' if bold else ""
        self.o.append(f'<text x="{x}" y="{y}" font-size="{size}"{b} fill="{fill}" text-anchor="{anchor}">{escape(t)}</text>')

    def svg(self):
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
                f'font-family="Helvetica, Arial, sans-serif">'
                '<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
                'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#444"/></marker></defs>'
                f'<rect width="{self.w}" height="{self.h}" fill="#fff"/>')
        return head + "".join(self.o) + "</svg>\n"


def build(v):
    L = lambda k, d: v.get("labels", {}).get(k, d)
    cust = v.get("customer", False)
    bottom = v["bottom"]
    n = len(bottom)
    bw, gap = v.get("bw", 145), 12
    inner_w = n * bw + (n - 1) * gap
    px, py = 290, 50                      # PCB rectangle
    pw = max(670, inner_w + 40)
    ix = px + 20                          # inner left
    ir = px + pw - 20                     # inner right
    mid_extra = v.get("mid_extra", False)
    row_y = 495 if mid_extra else 470
    ph = row_y + 95 + 25 - py
    rx = px + pw + 70                     # right external column
    W, H = rx + 210, py + ph + 115
    s = Svg(W, H)

    # ---- title
    s.text(20, 28, v["title"], 18, True)

    # ---- PCB rectangle
    s.o.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="12" fill="#fbfcfd" stroke="#1d2731" stroke-width="2.4"/>')
    s.text(px + 14, py + 22, v["pcb"], 13, True, "#1d2731")

    # ---- inner blocks
    col_r = ir - 150                      # right sub-column (antenna, USB)
    s.box(ix, py + 40, 275, 115, v["power"], "pw")
    s.box(col_r - 150, py + 40, 300, 70, v["stack"], "bus")
    s.box(ix, py + 175, 140, 70, v["batt"], "pw")
    if not cust:
        s.box(ix, py + 260, 140, 55, v["i2c"], "misc")
    mx, my, mw, mh = ix + 160, py + 175, col_r - 20 - (ix + 160), 160
    s.box(mx, my, mw, mh, v["mcu"], "mcu", title_size=15)
    s.box(col_r, py + 175, 150, 75, v["ant"], "rf")
    s.box(col_r, py + 265, 150, 50, v["usb"], "misc")
    if mid_extra:
        s.box(ix, py + 330, 140, 55, v["expander"], "misc")
        s.box(col_r, py + 330, 150, 55, v["watchdog"], "pw")

    # ---- bottom row of IO blocks
    bx0 = px + (pw - inner_w) / 2
    centers = []
    for i, (kind, lines) in enumerate(bottom):
        x = bx0 + i * (bw + gap)
        s.box(x, row_y, bw, 95, lines, kind, title_size=13, size=11)
        centers.append(x + bw / 2)

    # ---- external blocks
    s.box(20, py + 40, 205, 115, v["ext_dc"], "ext")
    s.box(20, py + 180, 205, 95, v["ext_batt"], "ext", dash=True)
    if not cust:
        s.box(20, py + 295, 205, 50, v["ext_disp"], "ext", dash=True)
    s.box(rx, py + 40, 200, 70, v["ext_stack"], "ext")
    s.box(rx, py + 130, 200, 70, v["ext_cloud"], "ext")
    s.box(rx, py + 210, 200, 70, v["ext_local"], "ext")
    s.box(rx, py + 290, 200, 50, v["ext_pc"], "ext")
    if v.get("ext_field24"):
        s.box(20, py + 365, 205, 70, v["ext_field24"], "ext")
    fy = py + ph + 30
    s.box(px, fy, pw, 50, [v["field"]], "ext", title_size=13)

    # ---- connections
    s.path([(225, py + 97), (ix, py + 97)], label=L("dc", "DC IN"), lx=232, ly=py + 91)
    s.path([(225, py + 228), (ix, py + 210)], both=True, label=L("batt", "5 V · I²C"), lx=230, ly=py + 214)
    s.path([(ix + 70, py + 175), (ix + 70, py + 155)], both=True)
    if not cust:
        s.path([(225, py + 320), (ix, py + 290)], both=True)
        s.path([(ix + 140, py + 288), (mx, py + 288)], both=True)
    if v.get("ext_field24"):
        s.path([(225, py + 400), (ix - 10, py + 400), (ix - 10, py + 140), (ix, py + 140)],
               label="field 24 V", lx=230, ly=py + 394)
    if mid_extra:
        s.path([(ix + 140, py + 357), (mx, py + 357)], both=True)
        s.path([(mx + mw, py + 357), (col_r, py + 357)], label="kick", lx=mx + mw + 4, ly=py + 351)
    s.path([(ix + 150, py + 155), (ix + 150, my)], label=L("3v3", "3V3"), lx=ix + 156, ly=py + 170)
    s.path([(rx, py + 75), (col_r + 150, py + 75)], both=True, label=L("bus", "4-pin bus"), lx=col_r + 160, ly=py + 68)
    s.path([(col_r - 150, py + 95), (ix + 275, py + 95)], both=True, label=L("busv", "BUS_V"), lx=ix + 283, ly=py + 89)
    s.path([(col_r - 60, py + 110), (col_r - 60, my)], both=True, label=L("uart", "UART"), lx=col_r - 54, ly=py + 150)
    s.path([(mx + mw, py + 212), (col_r, py + 212)])
    s.path([(col_r + 150, py + 200), (rx, py + 165)], both=True, dash=True, label="Wi-Fi", lx=col_r + 170, ly=py + 176)
    s.path([(col_r + 150, py + 225), (rx, py + 245)], both=True, dash=True, label="BLE · Wi-Fi", lx=col_r + 158, ly=py + 256)
    s.path([(mx + mw, py + 290), (col_r, py + 290)], both=True)
    s.path([(col_r + 150, py + 300), (rx, py + 315)], both=True)
    # internal IO bus
    by = row_y - 25
    s.o.append(f'<path d="M{mx + mw / 2},{my + mh} L{mx + mw / 2},{by}" fill="none" stroke="#444" stroke-width="1.4"/>')
    s.o.append(f'<path d="M{centers[0]},{by} L{centers[-1]},{by}" fill="none" stroke="#444" stroke-width="1.4"/>')
    s.text(mx + mw / 2 + 6, by - 6, v["iobus"], 10.5, fill="#555")
    for c in centers:
        s.path([(c, by), (c, row_y)], both=True)
        s.path([(c, row_y + 95), (c, fy)], both=True)
    if not cust:
        s.text(px + pw - 12, py + ph - 8, "terminals on the PCB edge", 10.5, fill="#555", anchor="end")
    return s.svg()


COMMON_EXT = dict(
    ext_stack=["Stack neighbours", "Other UC modules", "4-pin bus, both sides"],
    ext_pc=["PC / USB 5 V", "Set-up, power"],
    ext_disp=["Display (option)", "I²C"],
)

MARKETING = dict(
    customer=True,
    labels={"dc": "", "batt": "", "3v3": "", "bus": "", "busv": "", "uart": ""},
    title="Wi-Fi + Bluetooth IO module — architecture",
    pcb="Wi-Fi + Bluetooth IO module",
    power=["Power input", "5–32 V DC, USB-C or stack", "Protected against reverse", "polarity, surge and overload"],
    stack=["Stack connector", "Links to other Universal", "Controller modules"],
    batt=["Battery backup", "connector"],
    i2c=[""],
    mcu=["Processor and radio", "Wi-Fi 6 · Bluetooth LE 5", "Thread · Matter", "Secure boot · encryption", "Over-the-air updates", "Data logging"],
    ant=["Built-in antenna", "Wi-Fi · Bluetooth", "Thread"],
    usb=["USB-C port", "Set-up and service"],
    iobus="",
    bw=138,
    bottom=[("io", ["2 × input", "5–24 V DC", "Pulse counting", "Protected"]),
            ("iso", ["2 × isolated input", "5–300 V AC or DC", "On/off"]),
            ("io", ["4 × output", "9–30 V DC, up to 2 A", "Short-circuit protected", "Current measured"]),
            ("io", ["2 × relay (option)", "6 A changeover", "230 V AC / 30 V DC", "Fused"]),
            ("bus", ["RS-485", "Modbus RTU", "Protected"]),
            ("bus", ["CAN", "J1939 · CANopen", "or 2 × analog input", "0–10 V"])],
    ext_dc=["Power supply adapter", "5–32 V DC", "12 V adapter (option)", "or 24 V plant supply"],
    ext_batt=["Battery module (option)", "Rechargeable backup", "on power loss"],
    ext_stack=["Other modules", "Universal Controller", "stack"],
    ext_cloud=["Cloud", "Secure connection", "over Wi-Fi"],
    ext_local=["Local client", "Phone app over Bluetooth", "Matter / Thread systems"],
    ext_pc=["PC", "Set-up and service"],
    ext_disp=[""],
    field="Field devices: sensors and switches · mains signals · valves, lamps, motors · Modbus meters and drives · CAN devices",
)

LOW_COST = dict(
    COMMON_EXT,
    ext_dc=["Power supply adapter", "5–32 V DC input", "12 V 18 W adapter (option)", "or plant 24 V DC supply"],
    ext_cloud=["Cloud", "MQTT / HTTPS over TLS", "via Wi-Fi 6 access point"],
    ext_local=["Local client", "Phone app (BLE set-up)", "Matter / Thread, LAN apps"],
    title="Wi-Fi + BLE module, low-cost version — block diagram",
    pcb="Main PCB · 2-layer",
    power=["Power stage", "LMR51420 buck → 5 V → LDO → 3.3 V", "Rev. polarity · PTC · TVS · diode OR", "DC IN 5–32 V · USB-C · BUS_V"],
    stack=["Stack-bus port", "ST3485EB RS-485 · ESD", "2 × Micro-Fit 4-pin"],
    batt=["Battery socket", "2 × 4: 5 V + I²C"],
    i2c=["I²C port", "JST SH 4-pin"],
    mcu=["ESP32-C6-WROOM-1-N8", "Wi-Fi 6 · BLE 5 · Thread / Matter", "UART ×2 · TWAI · I²C · GPIO · ADC", "Secure boot · flash encryption", "Hardware watchdogs", "8 MB flash: OTA + log"],
    ant=["PCB antenna", "On the WROOM-1", "≥ 5 m Wi-Fi · ≥ 20 m BLE"],
    usb=["USB-C", "Serial / JTAG + 5 V"],
    iobus="GPIO · UART0 · TWAI",
    bottom=[("io", ["4 × DI 24 V", "LTV-217 opto · TVS", "surge R · rev. diode"]),
            ("io", ["4 × DO 24 V", "ZXMS6004FF", "short-circuit", "protected"]),
            ("iso", ["RS-485, isolated", "CA-IS2092W", "SM712 · PTC · 120 Ω"]),
            ("iso", ["CAN, isolated", "CA-IS2062A", "ESD · 120 Ω"])],
    ext_batt=["Battery + charger board", "18650 cell (PWR-2)", "Backup on power loss", "Plugs into the socket"],
    field="Field terminals 3.81 mm: DI (4 + COM) · DO (4 + 0 V) · RS-485 (A, B, GND) · CAN (H, L, GND)",
)

FULL_IO = dict(
    LOW_COST,
    title="Wi-Fi + BLE module (full IO) — block diagram",
    pcb="Main PCB · 4-layer",
    power=["Power stage", "LMR51420 → 5V0 → LDO → 3V3", "5V_RLY switched (OUT_EN · WDT_OK)", "Field 24 V → high-side outputs"],
    stack=["Stack-bus port", "THVD1420 RS-485 · ESD", "2 × Micro-Fit 4-pin"],
    mcu=["ESP32-C6-WROOM-1-N8", "Wi-Fi 6 · BLE 5 · Thread / Matter", "UART ×2 · TWAI · I²C · ADC ×4", "Secure boot · flash encryption", "8 MB flash: OTA + log"],
    ant=["PCB antenna", "On the WROOM-1", "U.FL → SMA option (W-1)"],
    expander=["PCA9555 expander", "DI · DO · relays"],
    watchdog=["Watchdog", "TPS3431: DO + relays off"],
    mid_extra=True,
    bw=118,
    iobus="I²C expander · ADC · UART0 · TWAI",
    bottom=[("io", ["6 × DI 24 V", "Opto, own", "common"]),
            ("io", ["4 × DO 24 V", "TPS4H160B", "protected"]),
            ("io", ["4 × AI", "0–10 V /", "4–20 mA"]),
            ("io", ["2 × relay", "10 A SPDT", "fused"]),
            ("iso", ["RS-485", "isolated", "CA-IS2092W"]),
            ("iso", ["CAN", "isolated", "CA-IS2062A"])],
    ext_field24=["Field 24 V supply", "Feeds the outputs only"],
    field="Field terminals: 6 DI · 4 DO · 4 AI · 2 relays (300 V) · RS-485 · CAN",
)

if __name__ == "__main__":
    for v, out in ((FULL_IO, DOCS / "block-diagram.svg"),
                   (LOW_COST, DOCS / "low-cost" / "block-diagram.svg"),
                   (MARKETING, DOCS / "marketing" / "block-diagram.svg")):
        out.write_text(build(v), encoding="utf-8")
        print("wrote", out)
