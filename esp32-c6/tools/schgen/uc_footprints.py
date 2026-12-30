"""UC library footprints for the ESP32-C6 design. Run once after a change:  python3 tools/schgen/uc_footprints.py [espressif .kicad_mod] [step]

- Espressif_ESP32-C6-WROOM-1: Espressif's own KiCad footprint (github.com/espressif/kicad-libraries), checked against
  the ESP32-C6-WROOM-1 datasheet v1.4, Figure 11-1 (28 pads 1.5 x 0.9 mm at 1.27 mm, columns 17.5 mm apart, pin 1
  7.49 mm below the top edge, 3 x 3 ground-pad array 3.3 mm centred 7.495 mm from the left edge and 12.29 mm from the
  bottom edge; antenna keep-out zone included). Only the name, description and 3D-model path are changed.
- Diodes_SOT-23F: Diodes Inc SOT23F suggested pad layout (ZXMS6004FF datasheet DS44696 rev 3-2, page 8):
  C 0.95, X 0.80, Y 1.11, Y1 3.00; pin 1 IN, 2 S, 3 D (top-view pinout, page 1).
Writes into the repo-level lib/ (footprints/UC.pretty, 3dmodels/), shared by every Wi-Fi + BLE design.
"""
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mkfp                                                           # noqa: E402
from mkfp import line, rect, smd, footprint                           # noqa: E402

LIB = os.path.abspath(os.path.join(HERE, "..", "..", "..", "lib"))


def wroom1(src, step):
    s = open(src, encoding="utf-8").read()
    s = s.replace('(footprint "ESP32-C6-WROOM-1"', '(footprint "Espressif_ESP32-C6-WROOM-1"', 1)
    s = re.sub(r'\(descr "[^"]*"\)',
               '(descr "Espressif ESP32-C6-WROOM-1 module, 18 x 25.5 mm, 28 pads + 3 x 3 ground pad, antenna keep-out. '
               'Espressif kicad-libraries footprint, checked against datasheet v1.4 Figure 11-1 (2026-12-27)")', s, count=1)
    s = re.sub(r'\(model "[^"]*"', '(model "${KIPRJMOD}/../lib/3dmodels/Espressif_ESP32-C6-WROOM-1.step"', s, count=1)
    out = os.path.join(LIB, "footprints", "UC.pretty", "Espressif_ESP32-C6-WROOM-1.kicad_mod")
    open(out, "w", encoding="utf-8").write(s)
    if step and os.path.exists(step):
        shutil.copyfile(step, os.path.join(LIB, "3dmodels", "Espressif_ESP32-C6-WROOM-1.step"))
    return out


def sot23f():
    c, x, y, y1 = 0.95, 0.80, 1.11, 3.00
    yc = round((y1 - y) / 2, 4)                       # pad centre 0.945 mm from the body centre line
    items = [smd("1", -c, yc, x, y), smd("2", c, yc, x, y), smd("3", 0, -yc, x, y)]
    bw, bh = 2.9 / 2, 1.65 / 2                         # body D 2.90 x E1 1.65 (typ)
    items.append(rect(-bw, -bh, bw, bh, "F.Fab", 0.1))
    items += [line(-bw - 0.1, -bh - 0.1, -0.55, -bh - 0.1, "F.SilkS", 0.12),
              line(0.55, -bh - 0.1, bw + 0.1, -bh - 0.1, "F.SilkS", 0.12),
              line(-bw - 0.1, -bh - 0.1, -bw - 0.1, 0.25, "F.SilkS", 0.12),
              line(bw + 0.1, -bh - 0.1, bw + 0.1, 0.25, "F.SilkS", 0.12),
              line(-1.75, 1.7, -1.75, 1.2, "F.SilkS", 0.12)]          # pin-1 mark
    items.append(rect(-1.85, -1.75, 1.85, 1.75, "F.CrtYd", 0.05))
    return footprint("Diodes_SOT-23F", "Diodes Inc SOT23F (flat-lead SOT-23), suggested pad layout C 0.95 X 0.80 "
                     "Y 1.11 Y1 3.00 (ZXMS6004FF datasheet DS44696 rev 3-2); pin 1 IN, 2 S, 3 D",
                     "SOT23F SOT-23F Diodes IntelliFET", items, ref_y=-2.6, val_y=2.6)


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else None
    step = sys.argv[2] if len(sys.argv) > 2 else None
    if src:
        print("wrote", wroom1(src, step))
    print("wrote", sot23f())
