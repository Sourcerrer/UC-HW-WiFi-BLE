"""UC footprints from manufacturer land patterns. Run: python3 mkfp.py  -> lib/footprints/UC.pretty/"""
import os
import uuid

from sexpr import Q, dump

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "lib", "footprints", "UC.pretty"))   # repo-level lib/, shared by every design


def U():
    return ["uuid", Q(str(uuid.uuid4()))]


def txt_prop(name, val, x, y, layer, hide=False, size=1.0):
    p = ["property", Q(name), Q(val), ["at", x, y, 0], ["layer", Q(layer)]]
    if hide:
        p.append(["hide", "yes"])
    p += [U(), ["effects", ["font", ["size", size, size], ["thickness", 0.15]]]]
    return p


def line(x1, y1, x2, y2, layer, w):
    return ["fp_line", ["start", x1, y1], ["end", x2, y2], ["stroke", ["width", w], ["type", "solid"]],
            ["layer", Q(layer)], U()]


def rect(x1, y1, x2, y2, layer, w):
    return ["fp_rect", ["start", x1, y1], ["end", x2, y2], ["stroke", ["width", w], ["type", "solid"]],
            ["fill", "no"], ["layer", Q(layer)], U()]


def smd(num, x, y, w, h, layers=("F.Cu", "F.Mask", "F.Paste"), rr=0.25, shape="roundrect"):
    p = ["pad", Q(num), "smd", shape, ["at", round(x, 4), round(y, 4)], ["size", w, h],
         ["layers"] + [Q(l) for l in layers]]
    if shape == "roundrect":
        p.append(["roundrect_rratio", rr])
    p.append(U())
    return p


def tht(num, x, y, size, drill, shape="circle"):
    return ["pad", Q(num), "thru_hole", shape, ["at", round(x, 4), round(y, 4)], ["size", size, size],
            ["drill", drill], ["layers", Q("*.Cu"), Q("*.Mask")], ["remove_unused_layers", "no"], U()]


def footprint(name, descr, tags, items, attr="smd", ref_y=-3.5, val_y=3.5):
    fp = ["footprint", Q(name), ["version", 20241229], ["generator", Q("uc_mkfp")], ["generator_version", Q("1.0")],
          ["layer", Q("F.Cu")], ["descr", Q(descr)], ["tags", Q(tags)],
          txt_prop("Reference", "REF**", 0, ref_y, "F.SilkS"),
          txt_prop("Value", name, 0, val_y, "F.Fab"),
          txt_prop("Footprint", "", 0, 0, "F.Fab", hide=True),
          txt_prop("Datasheet", "", 0, 0, "F.Fab", hide=True),
          txt_prop("Description", "", 0, 0, "F.Fab", hide=True),
          ["attr", attr]]
    fp += items
    fp.append(["fp_text", "user", Q("${REFERENCE}"), ["at", 0, 0, 0], ["layer", Q("F.Fab")], U(),
               ["effects", ["font", ["size", 0.6, 0.6], ["thickness", 0.09]]]])
    fp.append(["embedded_fonts", "no"])
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + ".kicad_mod")
    open(path, "w", encoding="utf-8").write(dump(fp) + "\n")
    return path
