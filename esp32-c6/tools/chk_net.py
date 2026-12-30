"""Check the exported netlist against the intended circuit.
    kicad-cli sch export netlist --format kicadxml -o net.xml wifi-ble-esp32c6.kicad_sch && python3 tools/chk_net.py net.xml
"""
import sys
import xml.etree.ElementTree as ET

t = ET.parse(sys.argv[1]).getroot()
val = {c.get("ref"): c.findtext("value") for c in t.find("components")}
net = {n.get("name").lstrip("/"): {(x.get("ref"), x.get("pin")) for x in n.findall("node")} for n in t.find("nets")}
where = {node: n for n, s in net.items() for node in s}
bad = 0


def expect(cond, msg):
    global bad
    if not cond:
        bad += 1
        print("  WRONG:", msg)


def on(n):
    """Sorted (value, pin) list of a net."""
    return sorted((val[r], p) for r, p in net[n])


def is_net(n, want, msg):
    expect(on(n) == sorted(want), "%s: %s" % (msg, on(n)))


def far(n, v, pins="12"):
    """Nets on the other side of every two-pin part of value v on net n."""
    return [where[(r, pins[1] if p == pins[0] else pins[0])] for r, p in sorted(net[n]) if val[r] == v]


W = "ESP32-C6-WROOM-1-N8"
PAD = {"DI1": "8", "DI2": "9", "DI3": "27", "DI4": "26", "OUT_EN": "4", "CAN_TX": "5", "CAN_RX": "6", "LED_DATA": "10",
       "BOOT": "15", "DO1": "7", "DO2": "11", "DO3": "12", "DO4": "16", "RS485_TX": "25", "RS485_RX": "24", "RS485_DE": "19",
       "SB_TX": "17", "SB_RX": "18", "SB_DE": "23", "I2C_SDA": "20", "I2C_SCL": "21", "USB_DN": "13", "USB_DP": "14"}
for n, p in PAD.items():
    expect((W, p) in on(n), "%s on module pad %s" % (n, p))

# digital inputs
for k in (1, 2):
    a = "DI%d_IN" % k
    is_net(a, [("SMAJ33CA", "2" if ("SMAJ33CA", "2") in on(a) else "1"), ("4.7k", "1"), ("100k", "1"), ("DI1 DI2 COM", str(k))], a)
    expect(far(a, "SMAJ33CA") == ["GND"] and far(a, "4.7k") == ["DI_COM"], a + " clamp to GND, load to COM")
    b = far(a, "100k")[0]
    is_net(b, [("100k", "2"), ("22k", "1"), ("100p", "1"), ("BC847B", "1")], a + " base")
    q = [r for r, _ in net[b] if val[r] == "BC847B"][0]
    expect(where[(q, "2")] == "GND" and where[(q, "3")] == "DI%d" % k, a + " transistor")
    is_net("DI%d" % k, [(W, PAD["DI%d" % k]), ("BC847B", "3"), ("47k", "2"), ("2.2k", "2")], "DI%d" % k)
    led = far("DI%d" % k, "2.2k")[0]
    is_net(led, [("2.2k", "1"), ("DI%d" % k, "1")], "DI%d LED cathode" % k)
    expect(far(led, "DI%d" % k) == ["+3V3"] and far("DI%d" % k, "47k") == ["+3V3"], "DI%d LED and pull-up rail" % k)

# isolated inputs: walk from the terminal to the ESP32 pin
field = set()
for k in (3, 4):
    m = "DI%d isolated " % k
    j = [r for r in val if val[r] == "DI%d 5-300V" % k][0]
    ac = []
    for pin in "12":
        n = where[(j, pin)]
        is_net(n, [("DI%d 5-300V" % k, pin), ("2.2k", "1")], m + "line " + pin)
        ac.append(far(n, "2.2k")[0])
        field |= {n, ac[-1]}
    br = [r for r, p in net[ac[0]] if val[r] == "MB10S"][0]
    is_net(ac[0], [("2.2k", "2"), ("MB10S", "3")], m + "bridge AC 1")
    is_net(ac[1], [("2.2k", "2"), ("MB10S", "4")], m + "bridge AC 2")
    plus, ret = where[(br, "1")], where[(br, "2")]
    is_net(plus, [("MB10S", "1"), ("SMAJ440A", "1"), ("BSS126", "3")], m + "plus: clamp cathode, MOSFET drain")
    is_net(ret, [("MB10S", "2"), ("SMAJ440A", "2"), ("VOL618A-3", "2")], m + "return: clamp anode, LED cathode")
    q = [r for r, p in net[plus] if val[r] == "BSS126"][0]
    src, gate = where[(q, "2")], where[(q, "1")]
    is_net(src, [("BSS126", "2"), ("3.3k", "1")], m + "source")
    is_net(gate, [("BSS126", "1"), ("3.3k", "2"), ("VOL618A-3", "1")], m + "gate, resistor end, LED anode")
    field |= {plus, ret, src, gate}
    u = [r for r, p in net[gate] if val[r] == "VOL618A-3"][0]
    is_net(where[(u, "4")], [("VOL618A-3", "4"), ("10k", "2")], m + "collector")
    expect(far(where[(u, "4")], "10k") == ["+3V3"], m + "collector supply")
    e = where[(u, "3")]
    is_net(e, [("VOL618A-3", "3"), ("22k", "1"), ("100p", "1"), ("BC847B", "1")], m + "emitter")
    expect(far(e, "22k") == ["GND"] and far(e, "100p") == ["GND"], m + "emitter to ground")
    q = [r for r, _ in net[e] if val[r] == "BC847B"][0]
    expect(where[(q, "2")] == "GND" and where[(q, "3")] == "DI%d" % k, m + "transistor")
    is_net("DI%d" % k, [(W, PAD["DI%d" % k]), ("BC847B", "3"), ("47k", "2"), ("2.2k", "2")], "DI%d" % k)
    led = far("DI%d" % k, "2.2k")[0]
    expect(far(led, "DI%d" % k) == ["+3V3"] and far("DI%d" % k, "47k") == ["+3V3"], m + "LED and pull-up rail")
expect(len(field) == 16, "isolated inputs: 8 separate nets per channel, none shared")
expect(not field & {"GND", "+3V3", "+5V", "BUS_V"}, "isolated inputs: no link to the module supplies")

# CAN / analog
for bus, line, term in (("CAN_H", "CAN_RX", "1"), ("CAN_L", "CAN_TX", "2")):
    m = far(bus, "33.2k")[0]
    is_net(m, [("33.2k", "2"), ("3.65k", "1"), ("100n", "1"), ("4.7k", "1")], bus + " divider")
    expect(far(m, "3.65k") == ["GND"] and far(m, "100n") == ["GND"] and far(m, "4.7k") == [line], bus + " -> " + line)
is_net("CAN_TX", [(W, "5"), ("TCAN1044AVDRQ1", "1"), ("4.7k", "2")], "CAN_TX")
is_net("CAN_RX", [(W, "6"), ("TCAN1044AVDRQ1", "4"), ("4.7k", "2")], "CAN_RX")
is_net("CAN_H", [("TCAN1044AVDRQ1", "7"), ("ESD2CAN36", "1"), ("CAN-H/AI1 CAN-L/AI2 GND", "1"), ("33.2k", "1"), ("TERM", "2")], "CAN_H")
is_net("CAN_L", [("TCAN1044AVDRQ1", "6"), ("ESD2CAN36", "2"), ("CAN-H/AI1 CAN-L/AI2 GND", "2"), ("33.2k", "1"), ("56", "2")], "CAN_L")
u = [r for r in val if val[r] == "TCAN1044AVDRQ1"][0]
expect([where[(u, p)] for p in "2358"] == ["GND", "+5V", "VIO_CAN", "GND"], "CAN transceiver supplies, STB low")
q = [r for r in val if val[r] == "BSS84"][0]
expect([where[(q, p)] for p in "123"] == ["BOOT", "+3V3", "VIO_CAN"], "VIO switch")
is_net("VIO_CAN", [("BSS84", "3"), ("TCAN1044AVDRQ1", "5"), ("100n", "1"), ("2.2k", "1")], "VIO_CAN")

# termination: lever 1 = contacts 1-4 (RS-485), lever 2 = contacts 2-3 (CAN)
sw = [r for r in val if val[r] == "TERM"][0]
expect(where[(sw, "1")] == "485_A", "lever 1 on 485_A")
m = far(where[(sw, "4")], "56")[0]
expect([x for x in far(m, "56") if x != where[(sw, "4")]] == ["485_B"], "RS-485 termination ends on 485_B")
p = far(where[(sw, "3")], "50mA")[0]
m = far(p, "56")[0]
expect([x for x in far(m, "56") if x != p] == ["CAN_L"], "CAN termination: PTC, 2 x 56 R, CAN_L")
expect(sorted(far("RS485_A", "50mA") + far("RS485_B", "50mA")) == ["485_A", "485_B"], "PTCs between terminal and clamp")
expect(("SM712", "1") in on("485_A") and ("SM712", "2") in on("485_B"), "RS-485 clamp behind the PTCs")

# outputs: DRV8844 + PAC1954
u, m = [r for r in val if val[r] == "DRV8844"][0], [r for r in val if val[r] == "PAC1954"][0]
for p, n in {"27": "DO1", "25": "DO2", "23": "DO3", "21": "DO4", "26": "+3V3", "24": "+3V3", "22": "+3V3", "20": "+3V3", "17": "+3V3", "16": "OUT_EN",
             "4": "VS_DO", "11": "VS_DO", "6": "GND", "9": "GND", "14": "GND", "28": "GND", "29": "GND", "19": "GND"}.items():
    expect(where[(u, p)] == n, "DRV8844 pin %s on %s" % (p, n))
is_net("OUT_EN", [(W, "4"), ("DRV8844", "16"), ("4.7k", "1"), ("DMG2302UK", "1")], "OUT_EN")
expect(far("OUT_EN", "4.7k") == ["GND"], "OUT_EN pull-down")
expect(far(where[(u, "1")], "10n 100V") == [where[(u, "2")]] and far(where[(u, "3")], "100n") == ["VS_DO"] and far(where[(u, "15")], "470n") == ["GND"], "charge pump and regulator capacitors")
SNS = {1: ("5", "11", "12"), 2: ("7", "13", "14"), 3: ("8", "8", "7"), 4: ("10", "10", "9")}    # DRV output, monitor + and - pins (datasheets)
for k, (o, sp, sn) in SNS.items():
    is_net("DO%d" % k, [(W, PAD["DO%d" % k]), ("DRV8844", {"1": "27", "2": "25", "3": "23", "4": "21"}[str(k)])], "DO%d" % k)
    is_net("DRV_OUT%d" % k, [("DRV8844", o), ("0.03", "1"), ("1k", "1")], "DRV_OUT%d" % k)
    is_net("DO%d_OUT" % k, [("0.03", "2"), ("1k", "1"), ("10n 100V", "1"), ("22k", "1"), ("DO1-DO4 0V +24V", str(k))], "DO%d_OUT" % k)
    for net_, pin, clamp, src in (("SNS%dP" % k, sp, "1", "DRV_OUT%d" % k), ("SNS%dN" % k, sn, "2", "DO%d_OUT" % k)):
        is_net(net_, [("PAC1954", pin), ("1k", "2"), ("BAS40-06", clamp)], net_)
        expect(far(net_, "1k") == [src], net_ + " source")
for r in val:
    if val[r] == "BAS40-06":
        expect(where[(r, "3")] == "GND", "clamp anode")
for p, n in {"2": "+3V3", "3": "GND", "4": "I2C_SCL", "5": "I2C_SDA", "6": "GND", "16": "+3V3", "1": "RLY1_N", "15": "RLY2_N"}.items():
    expect(where[(m, p)] == n, "PAC1954 pin %s on %s" % (p, n))
expect("+3V3" in far("I2C_SDA", "4.7k") and "+3V3" in far("I2C_SCL", "4.7k"), "I2C pull-ups")
q = [r for r in val if val[r] == "SI4401DDY"][0]
expect({where[(q, p)] for p in "5678"} == {"24V_OUT_IN"} and {where[(q, p)] for p in "123"} == {"VS_DO"}, "reverse protection: drain at the terminal")
expect(far(where[(q, "4")], "100k") == ["GND"] and far(where[(q, "4")], "12V") == ["VS_DO"], "reverse protection gate")
is_net("24V_OUT_IN", [("SI4401DDY", p) for p in "5678"] + [("DO1-DO4 0V +24V", "6")], "24V_OUT_IN")
expect(where[([r for r in val if val[r] == "DO1-DO4 0V +24V"][0], "5")] == "GND", "output terminal 0 V")

# relays: +5V - P-FET - coil - RLY_RET - N-FET - GND
q = [r for r in val if val[r] == "DMG2302UK"][0]
expect([where[(q, p)] for p in "123"] == ["OUT_EN", "GND", "RLY_RET"], "relay return switch")
mains = set()
for k in (1, 2):
    g = "RLY%d_N" % k
    is_net(g, [("PAC1954", {1: "1", 2: "15"}[k]), ("10k", "2"), ("DMG2305UX", "1")], g)
    expect(far(g, "10k") == ["+5V"], g + " pull-up")
    q = [r for r, p in net[g] if val[r] == "DMG2305UX"][0]
    c = where[(q, "3")]
    is_net(c, [("DMG2305UX", "3"), ("HF41F/5-ZS", "A1"), ("1N4148W", "1"), ("2.2k", "1")], "relay %d coil" % k)
    expect(where[(q, "2")] == "+5V", "relay P-FET source")
    kr = [r for r, p in net[c] if val[r] == "HF41F/5-ZS"][0]
    expect(where[(kr, "A2")] == "RLY_RET", "relay %d coil return" % k)
    T_ = "RELAY %d NC NO COM" % k
    is_net(where[(kr, "12")], [("HF41F/5-ZS", "12"), (T_, "1")], "NC")
    is_net(where[(kr, "14")], [("HF41F/5-ZS", "14"), (T_, "2")], "NO")
    f = where[(kr, "11")]
    is_net(f, [("HF41F/5-ZS", "11"), ("T6.3A", "1")], "COM to fuse")
    is_net(far(f, "T6.3A")[0], [("T6.3A", "2"), (T_, "3")], "fuse to terminal")
is_net("RLY_RET", [("HF41F/5-ZS", "A2"), ("1N4148W", "2"), ("RL1", "1"), ("RL2", "1"), ("HF41F/5-ZS", "A2"), ("1N4148W", "2"), ("DMG2302UK", "3")], "RLY_RET")

# boot pins of the ESP32-C6: IO8 and IO9 must be high in reset, IO4 / IO5 / IO15 are not boot pins
is_net("LED_DATA", [(W, "10"), ("10k", "2"), ("330", "1")], "IO8: only the pull-up and the LED input")
is_net("BOOT", [(W, "15"), ("10k", "2"), ("1k", "1"), ("BSS84", "1")], "IO9: only the pull-up, the button and a MOSFET gate")
b_ = [r for r in val if val[r] == "BOOT"][0]
expect(sorted((where[(b_, "1")] == far("BOOT", "1k")[0], where[(b_, "2")] == "GND")) == [True, True], "boot button")

# straps, status LED
expect("+3V3" in far("BOOT", "10k") and "+3V3" in far("LED_DATA", "10k") and "+3V3" in far("EN", "10k"), "strap pull-ups")
s = far("LED_DATA", "330")[0]
is_net(s, [("330", "2"), ("RGB STATUS", "3")], "RGB LED data in")
u = [r for r in val if val[r] == "RGB STATUS"][0]
expect(where[(u, "4")] == "+5V" and where[(u, "2")] == "GND", "RGB LED supply")
is_net("EN", [(W, "3"), ("10k", "2"), ("1u", "1"), ("RESET", "1")], "EN with the reset button")
u = [r for r in val if val[r] == "RESET"][0]
expect(where[(u, "2")] == "GND", "reset button to ground")

single = [n for n, s_ in net.items() if len(s_) == 1 and not n.startswith("unconnected")]
expect(not single, "single-pin nets: %s" % single)
expect(not [r for r in val if r.startswith("JP")], "solder jumpers left")
off = {c.get("ref") for c in t.find("components") if any(x.get("name") == "dnp" for x in c.iter("property"))}
blk = {c.get("ref"): next((f.text for f in c.iter("field") if f.get("name") == "Block"), "") for c in t.find("components")}
stay = sorted(val[r] for r in val if blk[r] == "relays" and r not in off)
expect(stay == ["10k", "10k"], "relay block: only the two monitor pull-ups fitted, found %s" % stay)
expect({blk[r] for r in off} == {"relays", "battery"}, "unfitted parts only in the relay and battery blocks")
dnp = sorted(c.get("ref") + " " + c.findtext("value") for c in t.find("components") if any(x.get("name") == "dnp" for x in c.iter("property")))
print("parts %d, not fitted: %s" % (len(val), ", ".join(dnp)))
print("problems:", bad)
sys.exit(bool(bad))
