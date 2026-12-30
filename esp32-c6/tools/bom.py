"""Wi-Fi + BLE module BOM, built from the schematic.

    kicad-cli sch export netlist --format kicadxml -o net.xml esp32-c6/wifi-ble-esp32c6.kicad_sch
    python3 esp32-c6/tools/bom.py net.xml          (needs openpyxl and google-chrome)
Inputs:  the netlist (parts, references, block, not-fitted flag) and bom-src/prices.csv (INR per unit at 100 units, local and
         online price with source; keyed by MPN, wildcards such as RC0603FR-07* allowed).
Writes:  bom-src/wifi-ble-full-bom.csv, bom/V<VERSION>/wifi-ble-assembly-bom.* (by block, with references) and
         bom/V<VERSION>/wifi-ble-bom.* (purchase list, one line per part), each as Excel and PDF.
"""
import csv
import datetime
import fnmatch
import html
import os
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

VERSION = "0.2"
PREPARED_BY = "Anup Thakar"
TODAY = datetime.date.today().isoformat()
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SRC, OUT = os.path.join(ROOT, "bom-src"), os.path.join(ROOT, "bom", "V" + VERSION)
BLOCKS = [("radio", "Radio module, buttons, RGB status LED"), ("power_input", "Power input"), ("power_rails", "Power supply 5 V and 3.3 V"),
          ("usb_c", "USB-C"), ("stack_bus", "Module bus"), ("rs485", "Field RS-485"), ("can", "CAN / analog inputs"),
          ("termination", "Bus termination switch"), ("digital_inputs", "Digital inputs"), ("isolated_inputs", "Isolated inputs, 5-300 V"), ("digital_outputs", "Digital outputs, push-pull, with I2C monitor"), ("relays", "Pull-ups at the monitor (relays not fitted)"), ("battery", "I2C bus pull-ups")]
MODULE = [("PCB-WIFI-2L", "PCB"), ("ENCL-45", "Enclosure"), ("LABELS", "Labels"), ("PACK", "Packaging")]
OPTIONS = [("JUMPER-STACK", "Stack jumper")]

prices = list(csv.DictReader(open(os.path.join(SRC, "prices.csv"), newline="", encoding="utf-8")))


def price(mpn):
    for p in prices:
        if p["MPN"] == mpn or ("*" in p["MPN"] and fnmatch.fnmatch(mpn, p["MPN"])):
            return p
    raise SystemExit("no price in bom-src/prices.csv for " + mpn)


def natural(r):
    return [int(x) if x.isdigit() else x for x in re.findall(r"\d+|\D+", r)]


def line(mpn, value, refs, qty, mfr="", alt=""):
    p = price(mpn)
    loc = float(p["Local_INR_100"])
    return {"mpn": mpn, "value": value, "refs": ", ".join(sorted(refs, key=natural)), "qty": qty, "mfr": mfr, "alt": alt,
            "desc": p["Description"], "loc": loc, "onl": float(p["Online_INR_100"] or loc), "no_online": not p["Online_INR_100"],
            "src": "Local: %s%s. Online: %s" % (p["Local_Source"], " (ESTIMATE)" if "ESTIMATE" in p["Notes"] else "", p["Online_Source"] or "none, local price used")}


parts = []
for c in ET.parse(sys.argv[1]).getroot().find("components"):
    f = {x.get("name"): x.text or "" for x in c.iter("field")}
    if f.get("MPN"):
        parts.append({"ref": c.get("ref"), "value": c.findtext("value"), "mpn": f["MPN"], "mfr": f.get("Manufacturer", ""),
                      "alt": f.get("MPN_Alt", ""), "block": f["Block"], "dnp": any(x.get("name") == "dnp" for x in c.findall("property"))})
fitted, optional = [p for p in parts if not p["dnp"]], [p for p in parts if p["dnp"]]
assert {p["block"] for p in fitted} <= {b for b, _ in BLOCKS}, "block missing in BLOCKS"


def group(ps):
    g = {}
    for p in ps:
        g.setdefault(p["mpn"], []).append(p)
    out = []
    for mpn, v in g.items():
        vals = sorted({p["value"] for p in v})
        same = len(vals) == 1 and not mpn.startswith("LTST")
        out.append(line(mpn, vals[0] if same else "", [p["ref"] for p in v], len(v), v[0]["mfr"], v[0]["alt"]))
    return sorted(out, key=lambda x: natural(x["refs"]))


by_block = [(n, group([p for p in fitted if p["block"] == b])) for b, n in BLOCKS]
module = [line(m, n, [], 1) for m, n in MODULE]
opts = group(optional) + [line(m, n, [], 1) for m, n in OPTIONS]


def tot(items):
    return sum(x["qty"] * x["loc"] for x in items), sum(x["qty"] * x["onl"] for x in items)


T_EL, T_MOD = tot(group(fitted)), tot(module)
COLS = {"asm": [("sr", "Sr", "r", 8), ("refs", "Ref des", "", 48), ("desc", "Description", "", 78), ("value", "Value", "", 24), ("mfr", "Manufacturer", "", 28),
                ("mpn", "Part number", "", 40), ("alt", "Alternates", "", 47), ("qty", "Qty", "r", 8)],
        "pur": [("sr", "Sr", "r", 7), ("desc", "Description", "", 57), ("mfr", "Manufacturer", "", 22), ("mpn", "Part number", "", 35), ("alt", "Alternates", "", 40),
                ("qty", "Qty", "r", 7), ("loc", "Local INR", "r", 13), ("eloc", "Local total", "r", 14), ("onl", "Online INR", "r", 14), ("eonl", "Online total", "r", 15),
                ("src", "Price source", "", 57)]}
XW = {"sr": 5, "refs": 30, "desc": 48, "value": 14, "mfr": 18, "mpn": 30, "alt": 40, "qty": 6, "loc": 10, "eloc": 11, "onl": 11, "eonl": 12, "src": 60}
CSS = """@page { size: A4 landscape; margin: 8mm; }
body { font-family: "DejaVu Sans", Arial, sans-serif; font-size: 6.5pt; margin: 0; color: #111; }
h1 { font-size: 11pt; margin: 0 0 1mm 0; } p.sub { margin: 0 0 1.5mm 0; color: #444; }
table { border-collapse: collapse; table-layout: fixed; width: 281mm; }
thead { display: table-header-group; } tr { page-break-inside: avoid; }
th { background: #1f3a68; color: #fff; text-align: left; padding: 0.6mm 1mm; }
td { padding: 0.3mm 1mm; border-bottom: 0.2mm solid #ddd; vertical-align: top; overflow-wrap: anywhere; }
td.r, th.r { text-align: right; white-space: nowrap; }
tr.sec td { background: #e8eef7; font-weight: bold; padding-top: 0.5mm; }
tr.sub td { font-weight: bold; border-top: 0.3mm solid #888; }
tr.total td { font-weight: bold; font-size: 8pt; border-top: 0.5mm solid #111; background: #f3f3f3; }"""


def fmt(x):
    return "{:,.2f}".format(x)


def write(base, title, sub, cols, sections, totals):
    """sections: (name, items). totals: (name, [section numbers]) summed; empty for the assembly BOM."""
    cost, n, L = bool(totals), len(cols), {k: get_column_letter(i + 1) for i, (k, *_) in enumerate(cols)}
    wb = Workbook()
    ws = wb.active
    ws.title = title.split(" - ")[1][:31]
    wb.properties.title, wb.properties.creator = "%s - BOM version %s" % (title, VERSION), PREPARED_BY
    for t in ("%s - BOM version %s - %s" % (title, VERSION, TODAY), "Prepared by: " + PREPARED_BY, sub):
        ws.append([t])
    ws["A1"].font, ws["A2"].font = Font(bold=True, size=13), Font(bold=True)
    ws.append([c[1] for c in cols])
    for c in ws[4]:
        c.font, c.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F3A68")
    ws.freeze_panes = "A5"
    rows, sr, sub_row = [], 0, []

    def band(color, big=False):
        for c in ws[ws.max_row][:n]:
            c.font, c.fill = Font(bold=True, size=11 if big else 10), PatternFill("solid", fgColor=color)

    def foot(cls, name, a, b):
        i = [k for k, *_ in cols].index("eloc")
        rows.append('<tr class="%s"><td colspan="%d">%s</td><td class="r">%s</td><td></td><td class="r">%s</td><td></td></tr>' % (cls, i, html.escape(name), fmt(a), fmt(b)))

    for name, items in sections:
        ws.append([name])
        band("E8EEF7")
        rows.append('<tr class="sec"><td colspan="%d">%s</td></tr>' % (n, html.escape(name)))
        first = ws.max_row + 1
        for x in items:
            sr += 1
            d = dict(x, sr=sr, eloc=x["qty"] * x["loc"], eonl=x["qty"] * x["onl"])
            ws.append([d[k] for k, *_ in cols])
            r = ws.max_row
            if cost:
                for e, u in (("eloc", "loc"), ("eonl", "onl")):
                    ws["%s%d" % (L[e], r)] = "=%s%d*%s%d" % (L["qty"], r, L[u], r)
            rows.append("<tr>" + "".join('<td class="%s">%s</td>' % (a, html.escape(fmt(d[k]) if k in ("loc", "eloc", "onl", "eonl") else str(d[k]))) for k, _, a, _ in cols) + "</tr>")
        if cost:
            ws.append(["Subtotal " + name])
            r = ws.max_row
            for e in ("eloc", "eonl"):
                ws["%s%d" % (L[e], r)] = "=SUM(%s%d:%s%d)" % (L[e], first, L[e], r - 1)
            band("FFFFFF")
            for c in ws[r][:n]:
                c.border = Border(top=Side("thin"))
            sub_row.append(r)
            foot("sub", "Subtotal " + name, *tot(items))
    for name, idx in totals:
        ws.append([name])
        r = ws.max_row
        for e in ("eloc", "eonl"):
            ws["%s%d" % (L[e], r)] = "=" + "+".join("%s%d" % (L[e], sub_row[i]) for i in idx)
        band("F3F3F3", True)
        s = [tot(sections[i][1]) for i in idx]
        foot("total", name, sum(a for a, _ in s), sum(b for _, b in s))
    for row in ws.iter_rows(min_row=5):
        for c in row:
            c.alignment = Alignment(vertical="top", wrap_text=c.column > 1)
            if c.column_letter in [L.get(k) for k in ("loc", "eloc", "onl", "eonl")]:
                c.number_format = "#,##0.00"
    for k in L:
        ws.column_dimensions[L[k]].width = XW[k]
    ws.page_setup.paperSize, ws.page_setup.orientation = ws.PAPERSIZE_A4, "landscape"
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight, ws.sheet_properties.pageSetUpPr.fitToPage = 1, 0, True
    ws.print_title_rows = "4:4"
    wb.save(os.path.join(OUT, base + ".xlsx"))
    page = ('<!DOCTYPE html><html><head><meta charset="utf-8"><title>%s</title><style>%s</style></head><body><h1>%s - BOM version %s - %s</h1>'
            '<p class="sub"><b>Prepared by:</b> %s</p><p class="sub">%s</p><table><colgroup>%s</colgroup><thead><tr>%s</tr></thead>%s</table></body></html>'
            % (html.escape(title), CSS, html.escape(title), VERSION, TODAY, PREPARED_BY, html.escape(sub), "".join('<col style="width:%dmm">' % c[3] for c in cols),
               "".join('<th class="%s">%s</th>' % (a, t) for _, t, a, _ in cols), "\n".join(rows)))
    h = os.path.join(tempfile.mkdtemp(), base + ".html")
    open(h, "w", encoding="utf-8").write(page)
    subprocess.run(["google-chrome", "--headless", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf=" + os.path.join(OUT, base + ".pdf"), "file://" + h],
                   check=True, capture_output=True, timeout=50)


os.makedirs(OUT, exist_ok=True)
with open(os.path.join(SRC, "wifi-ble-full-bom.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["Block", "Refs", "Value", "Description", "Manufacturer", "MPN", "Qty", "Local_INR_100", "Local_Ext", "Online_INR_100", "Online_Ext", "Alternates", "Price_Source"])
    for name, items in by_block + [("Module items", module), ("Not in the total", opts)]:
        for x in items:
            w.writerow([name, x["refs"], x["value"], x["desc"], x["mfr"], x["mpn"], x["qty"], x["loc"], "%.2f" % (x["qty"] * x["loc"]), x["onl"],
                        "%.2f" % (x["qty"] * x["onl"]), x["alt"], x["src"]])
        w.writerow(["SUBTOTAL " + name, "", "", "", "", "", "", "", "%.2f" % tot(items)[0], "", "%.2f" % tot(items)[1]])
    w.writerow(["TOTAL electronics", "", "", "", "", "", "", "", "%.2f" % T_EL[0], "", "%.2f" % T_EL[1]])
    w.writerow(["TOTAL module", "", "", "", "", "", "", "", "%.2f" % (T_EL[0] + T_MOD[0]), "", "%.2f" % (T_EL[1] + T_MOD[1])])

write("wifi-ble-assembly-bom", "UC-WIFI-BLE - Assembly BOM", "For the board assembly: every fitted component with its reference designators, by schematic block. "
      "The last section lists the parts that stay unfitted in the standard build. Generated from the schematic.", COLS["asm"],
      by_block + [("NOT FITTED in the standard build", group(optional))], [])
write("wifi-ble-bom", "UC-WIFI-BLE - Bill of materials", "For purchasing: INR per unit at 100 modules, excl. GST and freight. Local = owner quotes, LCSC and estimates; "
      "Online = franchised and catalogue distributors, quantity break nearest 100. Generated from the schematic and bom-src/prices.csv.", COLS["pur"],
      [("A. Electronics and connectors", group(fitted)), ("B. PCB, enclosure, labels, packaging", module), ("C. Only when ordered (not in the totals)", opts)],
      [("TOTAL electronics and connectors (A)", [0]), ("TOTAL module (A + B)", [0, 1])])
for name, items in by_block:
    print("  %-46s %8.0f %8.0f" % ((name,) + tot(items)))
print("  %-46s %8.0f %8.0f" % (("ELECTRONICS (local, online)",) + T_EL))
print("  %-46s %8.0f %8.0f" % (("Module items",) + T_MOD))
print("  %-46s %8.0f %8.0f" % ("MODULE", T_EL[0] + T_MOD[0], T_EL[1] + T_MOD[1]))
