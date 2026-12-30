"""Thin wrapper around KiCad's libngspice: run(netlist, command, [vectors]) -> {vector: [values]}.

Set NGSPICE_LIB to a libngspice.so.0, or leave KiCad running (its AppImage mount is found by itself).
"""
import ctypes
import glob
import os

_c = [os.environ.get("NGSPICE_LIB", "")] + glob.glob("/tmp/.mount_kicad*/shared/lib/libngspice.so.0") + \
     glob.glob("/usr/lib/*/libngspice.so.0")
_c = [p for p in _c if p and os.path.exists(p)]
if not _c:
    raise SystemExit("libngspice not found: start KiCad or set NGSPICE_LIB")
lib = ctypes.CDLL(_c[0], mode=ctypes.RTLD_GLOBAL)
CH = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)
EX = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int, ctypes.c_bool, ctypes.c_bool, ctypes.c_int, ctypes.c_void_p)
log = []
_ch = CH(lambda s, i, u: (log.append(s.decode(errors="replace")), 0)[1])
_st = CH(lambda s, i, u: 0)
_ex = EX(lambda s, a, b, i, u: 0)


class VI(ctypes.Structure):
    _fields_ = [("name", ctypes.c_char_p), ("type", ctypes.c_int), ("flags", ctypes.c_short),
                ("re", ctypes.POINTER(ctypes.c_double)), ("co", ctypes.c_void_p), ("n", ctypes.c_int)]


lib.ngGet_Vec_Info.restype = ctypes.POINTER(VI)
lib.ngSpice_Init(_ch, _st, _ex, None, None, None, None)


def run(net, cmd, vecs):
    lines = net.strip().splitlines() + [".end"]
    arr = (ctypes.c_char_p * (len(lines) + 1))(*[l.encode() for l in lines], None)
    lib.ngSpice_Command(b"destroy all")
    lib.ngSpice_Command(b"remcirc")
    log.clear()
    if lib.ngSpice_Circ(arr):
        raise RuntimeError("\n".join(log[-20:]))
    lib.ngSpice_Command(cmd.lower().encode())        # ngspice stores names in lower case
    out = {}
    for v in vecs:
        p = lib.ngGet_Vec_Info(v.encode())
        if not p:
            raise RuntimeError("no vector %s\n%s" % (v, "\n".join(log[-20:])))
        out[v] = [p.contents.re[i] for i in range(p.contents.n)]
    return out
