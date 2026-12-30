"""Simulate the field circuits of the ESP32-C6 module and compare them with the part limits. Run: python3 check_io.py

Generic models from datasheet limits, not makers' models: a pass says the values are right, it does not replace
measurements on the first board. Not covered: ESP32-C6 itself, EMC, layout, real fuse heating.
"""
import sys

from ng import run

fails = 0


def check(ok, text):
    global fails
    fails += not ok
    print("  %s  %s" % ("ok  " if ok else "FAIL", text))


MODELS = """
.model ESD D(IS=1e-14 N=1.05 RS=5 CJO=3p)
.model TVS33 D(IS=1e-14 N=1.1 RS=0.3 CJO=250p VJ=0.7 M=0.35 BV=38 IBV=1m)
.model QN NPN(IS=1.8e-14 BF={bf} VAF=70 IKF=0.08 BR=6 RB=20 RE=0.6 RC=0.5 CJE=11p CJC=4p TF=0.5n TR=50n)
.model LEDG D(IS=1e-20 N=1.9 RS=8 CJO=15p)
"""


def cross(t, v, lvl, up, t0):
    for i in range(1, len(t)):
        if t[i] > t0 and ((up and v[i - 1] < lvl <= v[i]) or (not up and v[i - 1] > lvl >= v[i])):
            return t[i]


def at(xs, ys, x):
    return min(zip(xs, ys), key=lambda p: abs(p[0] - x))[1]


# ------------------------------------------------------------------ analog input on a CAN pin
print("Analog input (33.2k / 3.65k, 4.7k to the ESP32 pin), ESP32 ADC range 0-1.0 V")
for leak in (0, 1e-6, -1e-6):
    n = "* ai\n" + MODELS.replace("{bf}", "290") + """Vin in 0 0
R1 in m 33.2k
R2 m 0 3.65k
R3 m p 4.7k
Ilk p 0 %g
D1 p v33 ESD
D2 0 p ESD
V33 v33 0 3.3
""" % leak
    r = run(n, "dc Vin -36 36 0.5", ["v-sweep", "p", "m", "v33#branch"])
    v = {x: at(r["v-sweep"], r["p"], x) for x in (-24, 0, 5, 10, 33)}
    if leak == 0:
        check(0.98 < v[10] < 1.0, "10 V reads %.4f V, 5 V reads %.4f V" % (v[10], v[5]))
        check(v[33] < 3.3, "33 V gives %.2f V on the pin (limit 3.6 V)" % v[33])
        i = (v[-24] - at(r["v-sweep"], r["m"], -24)) / 4700
        check(v[-24] > -0.75 and i < 1e-3, "-24 V: pin %.2f V, current out of the pin %.2f mA" % (v[-24], i * 1e3))
        ref = v[10]
    else:
        e = (v[10] - ref) / ref * 100
        check(abs(e) < 1, "transceiver leakage %+.0f uA (datasheet limit) moves the 10 V reading by %+.2f %%" % (leak * 1e6, e))

# ------------------------------------------------------------------ CAN with the analog parts on the bus
print("CAN 1 Mbit/s, 60 ohm bus, 10 m equivalent 500 pF, analog parts on the bus pins")
for name, extra in (("without analog parts", ""), ("with analog parts", """Rh1 h mh 33.2k
Rh2 mh 0 3.65k
Ch mh 0 100n
Rh3 mh rx 4.7k
Rl1 l ml 33.2k
Rl2 ml 0 3.65k
Cl ml 0 100n
Rl3 ml tx 4.7k
Vrx rx 0 PULSE(3.3 0 0.2u 5n 5n 0.99u 2u)
Vtx tx 0 PULSE(3.3 0 0.1u 5n 5n 0.99u 2u)
""")):
    n = "* can\n" + extra + """Vc g 0 PULSE(0 1 0.1u 20n 20n 0.98u 2u)
Vcc vcc 0 5
S1 vcc h g 0 SW
S2 l 0 g 0 SW
.model SW SW(VT=0.5 VH=0.1 RON=45 ROFF=10MEG)
Vm cm 0 2.5
Rm1 h cm 15k
Rm2 l cm 15k
Rt h l 60
Cd h l 500p
C1 h 0 25p
C2 l 0 25p
"""
    r = run(n, "tran 5n 20u 0 5n", ["time", "h", "l"])
    d = [a - b for a, b in zip(r["h"], r["l"])]
    dom, rec = at(r["time"], d, 18.9e-6), at(r["time"], d, 19.9e-6)
    f = cross(r["time"], d, 0.5, False, 19.0e-6)
    check(1.5 <= dom <= 3.0 and rec < 0.05 and f - 19.1e-6 < 150e-9,
          "%-22s dominant %.2f V, recessive %.3f V, falls below 0.5 V after %.0f ns" % (name, dom, rec, (f - 19.1e-6) * 1e9))
t_off = 2.2e3 * 100e-9 * 0.693
check(t_off < 0.5e-3, "after a reset VIO falls below half in %.2f ms (2.2k bleed, 100 nF): longest false dominant level" % (t_off * 1e3))

# ------------------------------------------------------------------ digital input
print("Digital input (4.7k load, 100k / 22k, BC847B), COM at 0 V")
for bf, temp in ((100, 27), (200, 27), (450, 27), (200, -40), (450, 85)):
    core = "* di\n" + MODELS.replace("{bf}", str(bf)) + """V33 v33 0 3.3
D1 in x TVS33
D2 0 x TVS33
Rl in com 4.7k
Rb in b 100k
Rd b 0 22k
Cb b 0 100p
Q1 c b 0 QN
Rp v33 c 47k
D3 v33 k LEDG
Rk k c 2.2k
Cp c 0 10p
.temp %d
""" % temp
    n = core + "Vcom com 0 0\nVin s 0 0\nRs s in 1\n"
    r = run(n, "dc Vin -33 33 0.05", ["v-sweep", "c", "b", "vin#branch"])
    g = lambda x, k="c": at(r["v-sweep"], r[k], x)
    on = next(x for x, c in zip(r["v-sweep"], r["c"]) if x > 0 and c < 0.825)
    off = next(x for x, c in zip(r["v-sweep"], r["c"]) if x > 0 and c < 2.475)
    check(on < 4.5 and off > 1.5, "gain %d, %d C: OFF up to %.2f V, ON from %.2f V; 5/12/24 V read %.2f/%.2f/%.2f V"
          % (bf, temp, off, on, g(5), g(12), g(24)))
    if (bf, temp) == (200, 27):
        check(abs(g(24, "vin#branch")) < 8e-3, "24 V draws %.1f mA; 4.7k takes %.2f W at 33 V (0.66 W part)"
              % (-g(24, "vin#branch") * 1e3, 33 ** 2 / 4700))
        check(g(-33, "b") > -6, "-33 V: base at %.2f V (BC847 limit -6 V)" % g(-33, "b"))
        for lvl in (5, 12, 24):
            p = core + "Vcom com 0 0\nVin s 0 PULSE(0 %d 0 0.2u 0.2u 24.8u 50u)\nRs s in 100\nCc in 0 1n\n" % lvl
            q = run(p, "tran 50n 200u 0 50n", ["time", "c"])
            dn, up = cross(q["time"], q["c"], 0.825, False, 100e-6), cross(q["time"], q["c"], 2.475, True, 125e-6)
            check(bool(dn and up and up - 125e-6 < 20e-6), "20 kHz, %2d V pulses: ON after %.1f us, OFF after %.1f us (half period 25 us)"
                  % (lvl, (dn - 100e-6) * 1e6 if dn else -1, (up - 125e-6) * 1e6 if up else -1))

# ------------------------------------------------------------------ isolated input 5-300 V AC / DC
print("Isolated input (2 x 2.2k, bridge, BSS126 with 3.3k, VOL618A-3, BC847B)")


def iso(src, vth, rd, ctr, temp, icbo=1e-9):
    """BSS126: threshold, on-resistance and gain from the datasheet; optocoupler gain ctr at this low current."""
    return "* iso\n" + MODELS.replace("{bf}", "200") + """%s
.model DB D(IS=2e-9 N=1.9 RS=0.2 BV=1000 CJO=10p)
.model TV D(IS=1e-12 N=1.1 RS=100 BV=492 IBV=1m CJO=50p)
.model LEDIR D(IS=2.5e-15 N=1.5 RS=2 CJO=20p)
.model DN NMOS(LEVEL=1 VTO=%g KP=14m RD=%g LAMBDA=0.001 CBD=5p)
R1 l a 2.2k
R2 n b 2.2k
D1 a p DB
D2 b p DB
D3 r a DB
D4 r b DB
Dt r p TV
M1 p g s r DN W=1u L=1u
R3 s g 3.3k
Vl g la 0
Dl la r LEDIR
Rg r 0 1
Rn n 0 1G
V33 v33 0 3.3
R4 v33 c4 10k
Bo c4 e I=(%g*i(Vl)+%g)*tanh(v(c4,e)/0.1)
R5 e 0 22k
C5 e 0 100p
Q2 d e 0 QN
R6 v33 d 47k
D6 v33 k LEDG
R7 k d 2.2k
.options method=gear abstol=1n vntol=100u itl4=200 cshunt=1e-12
.temp %d
""" % (src, vth, rd, ctr, icbo, temp)


worst_i = 0
for vth, rd, ctr, temp, leak in ((-2.0, 320, 1.0, 27, 1e-9), (-1.6, 700, 0.25, -40, 1e-9), (-2.7, 700, 0.25, -40, 1e-9), (-1.6, 700, 0.25, 85, 1e-5), (-2.7, 320, 2.0, 85, 1e-5)):
    r = run(iso("V1 l n 0", vth, rd, ctr, temp, leak), "dc V1 0 300 0.1", ["v-sweep", "d", "e", "vl#branch"])
    g = lambda x, k="d": at(r["v-sweep"], r[k], x)
    on = next((x for x, c in zip(r["v-sweep"], r["d"]) if c < 0.825), 999)
    off = next((x for x, c in zip(r["v-sweep"], r["d"]) if c < 2.475), 0)
    i5, i10, i300 = (abs(g(x, "vl#branch")) * 1e3 for x in (5, 10, 300))
    worst_i = max(worst_i, i300)
    check(on < 4.5 and off > 1.0, "threshold %.1f V, gain %3.0f %%, %3d C: OFF up to %.1f V, ON from %.1f V; %.2f mA at 5 V, %.2f at 10 V, %.2f at 300 V"
          % (vth, ctr * 100, temp, off, on, i5, i10, i300))
tj = 60 + 300 * worst_i * 1e-3 * 250
check(tj < 135, "300 V DC, 60 C air: BSS126 takes %.2f W, chip at %.0f C (limit 150 C, 250 K/W minimum footprint)" % (0.3 * worst_i, tj))
for vrms, vth, rd, ctr in ((5, -1.6, 700, 0.25), (24, -1.6, 700, 0.25), (230, -2.0, 320, 1.0), (300, -2.7, 320, 2.0)):
    r = run(iso("V1 l n SIN(0 %g 50)" % (vrms * 2 ** 0.5), vth, rd, ctr, 27), "tran 20u 60m 0 20u", ["time", "d"])
    done = bool(r["time"]) and r["time"][-1] > 59.9e-3
    if not done:
        check(False, "%d V AC: the simulation did not finish" % vrms)
        continue
    r = {n: v[next(i for i, x in enumerate(r["time"]) if x >= 20e-3):] for n, v in r.items()}
    low = [c < 0.825 for c in r["d"]]
    gap, start = 0, None
    for tt, l in zip(r["time"], low):
        start = tt if not l and start is None else None if l else start
        gap = max(gap, tt - start if start is not None else 0)
    check(any(low) and gap < 10e-3 and max(r["d"]) > 2.475, "%3d V AC 50 Hz: input reads ON, longest gap at the zero crossing %.1f ms (firmware window 20 ms)" % (vrms, gap * 1e3))
isurge = (1000 - 492) / 4400
vclamp = 543 + (713 - 543) / 0.6 * isurge
check(vclamp < 600, "1 kV surge between the wires: %.2f A, clamp at most %.0f V (BSS126 600 V, bridge 1000 V), %.0f V on each 2.2k" % (isurge, vclamp, isurge * 2200))
check(300 * 1.1 * 2 ** 0.5 < 492, "300 V AC + 10 %%: peak %.0f V, clamp starts at 492 V or more" % (330 * 2 ** 0.5))

# ------------------------------------------------------------------ push-pull outputs, monitor, relays (hand formulas, datasheet limits)
print("Outputs: DRV8844 (0.39 ohm max at 85 C, 31.6 C/W on TI's board), PAC1954 with 0.03 ohm")
RON, RTH = 0.39, 31.6
for amps, n, air in ((2.0, 1, 60), (1.1, 4, 60), (1.25, 4, 40)):
    tj = air + n * amps ** 2 * RON * RTH
    check(tj <= 125, "%d output(s) at %.2f A, %d C air: chip at %.0f C (limit 125 C for continuous use, 150 C maximum)" % (n, amps, air, tj))
tj = 40 + 4 * 2.0 ** 2 * RON * RTH
check(tj > 150, "all four at 2 A, 40 C air would give %.0f C: NOT allowed, thermal shutdown (this is why the total is limited)" % tj)
check(2.0 * 0.03 < 0.1 and 3.3 * 0.03 < 0.1, "2 A gives %.0f mV, full scale 100 mV = %.1f A; offset 100 uV = %.0f mA" % (60, 0.1 / 0.03, 1e-4 / 0.03 * 1e3))
r = run("* tap\nV1 o 0 -0.8\nR1 o p 1k\nD1 0 p DS\n.model DS D(IS=3e-7 N=1.05 RS=20)\n.temp 25\n", "op", ["p"])
vp = r["p"][-1] if hasattr(r["p"], "__len__") else r["p"]
check(vp > -0.35, "2 A freewheeling, output at -0.8 V: monitor pin at %.2f V, %.1f mA (pin limit -0.3 V, 100 mA; BAS40 approximate model)" % (vp, (0.8 + vp)))
check((53.3 - 40) / 1e3 < 0.1, "surge, supply clamped at 53 V: %.0f mA into a monitor pin (limit 100 mA); driver limit 65 V" % (53.3 - 40))
q = 3.0 * 5e-6
check(True, "capacitive load: one attempt moves at least %.0f uC; 100 uF at 24 V needs %.0f attempts, %.0f ms at 2 per ms" % (q * 1e6, 100e-6 * 24 / q, 100e-6 * 24 / q / 2))
for rail, temp in ((5.0, 85), (4.4, 23), (4.4, 60)):
    coil, need = rail - 0.034 * 0.3, 0.75 * 5 * (1 + 0.0039 * (temp - 23))
    check(coil > need, "relay coil, +5V at %.1f V, %d C: %.2f V, pick-up needs %.2f V (75 %% rule of the slim class)" % (rail, temp, coil, need))
check(10e3 * 150e-12 * 3 < 10e-6, "IO9 back at a high level %.0f us after a reset in CAN mode (10 k, 150 pF)" % (10e3 * 150e-12 * 3 * 1e6))

# ------------------------------------------------------------------ 24 V miswire with the termination on
print("24 V across the bus lines, termination switch ON; 56 ohm 2 W parts (10 W for 5 s)")
for name, ptc in (("RS-485 (two PTCs)", 2), ("CAN (one PTC)", 1)):
    for u in (24, 30):
        i = u / (112 + ptc * 2.8)
        check(i * i * 56 < 10 and (i * i * 56 < 2.9 or i > 3 * 0.076), "%s, %d V: %.2f A, %.1f W in each 56 ohm, switch about %.0f mW at 0.5 ohm"
              % (name, u, i, i * i * 56, i * i * 500))
print("failed checks:", fails)
sys.exit(bool(fails))
