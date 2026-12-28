"""Track blink: loads a file that spans tracks 1 to 17 from a .d64 on the USB stick. Run in /ledpatch/test."""
import shutil, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent)]
from emu_test import kb
from emu_power import run


def d64():
    spt = lambda t: 21 if t < 18 else 19 if t < 25 else 18 if t < 31 else 17
    off = lambda t, s: (sum(map(spt, range(1, t))) + s) * 256
    d = bytearray(off(36, 0)); order = [(t, s) for t in range(1, 18) for s in range(0, 21, 5)]
    prg = b"\x01\x08\x0b\x08\x0a\x00\x99\x22\x48\x49\x22\x00\x00\x00" + bytes(254 * len(order))
    for i, (t, s) in enumerate(order):
        n = order[i + 1] if i + 1 < len(order) else (0, 255)
        d[off(t, s):off(t, s) + 256] = bytes(n) + prg[i * 254:i * 254 + 254]
    b = off(18, 0); d[b:b + 4] = bytes([18, 1, 65, 0]); d[b + 0x90:b + 0xAB] = b"TEST".ljust(27, b"\xa0"); d[b + 0xA5:b + 0xA7] = b"2A"
    e = off(18, 1); d[e:e + 5] = bytes([0, 255, 0x82, 1, 0]); d[e + 5:e + 21] = b"TRACKS".ljust(16, b"\xa0"); d[e + 30] = len(order)
    return bytes(d)


stick = Path("w/tstick"); shutil.rmtree(stick, ignore_errors=True); stick.mkdir(parents=True); (stick / "tracks.d64").write_bytes(d64())
go = Path("launch.inc").read_text().splitlines(); go = go[:go.index("screen")]; go[0] = "wait 17000"
script = lambda n: go + ["screen", "key return", "wait 45000", f"png tr{n}.png"]
c = dict(LedStrip_Auto_SID_Mode="Disabled", Strip_Intensity=16, Power_LED_Brightness=31, Power_LED_Mode="Custom", Power_LED_Output_1="On", Power_LED_Color_1="Red", Power_LED_Output_2="Drive A Act", Power_LED_Color_2="Green", Power_LED_Track_Blink_Color="Blue"); black = {**c, "Power_LED_Track_Blink_Color": "Black (Off)"}
jobs = {}
with ThreadPoolExecutor(7) as ex:
    for m, p, b in (("Splash", "Single Color", "Drive A"), ("Splash", "Single Color", "Off"), ("Splash", "Single Color", "Drive B"), ("Rainbow", "Left to Right", "Drive A + B"), ("Fixed Color", "Single Color", "Drive A"), ("Programmatic", "Single Color", "Drive A")):
        n = len(jobs); jobs[m, b] = ex.submit(run, f"tr{n}", "patched", kb(LedStrip_Mode=m, LedStrip_Pattern=p, Power_LED_Track_Blink=b, **c), script(n), ["--usb-dir", str(stick) + ",ro", "--usb-dir-work", f"w/tu{n}"])
    jobs["Splash", "black"] = ex.submit(run, "trblack", "patched", kb(LedStrip_Mode="Splash", Power_LED_Track_Blink="Drive A", **black), script(9), ["--usb-dir", str(stick) + ",ro", "--usb-dir-work", "w/tu9"])
for k, j in jobs.items():
    s = [x for x in j.result() if x[0] > 17]; name = lambda c: "RGB"[c.index(max(c))] if sum(c) else "-"
    ev = [(round(t, 2), name(c), round((s[i + 1][0] if i + 1 < len(s) else t) - t, 2)) for i, (t, c) in enumerate(s)]
    bl = [e for e in ev if e[1] == ("-" if k[1] == "black" else "B")]
    print(k, "blinks", len(bl), "length", sorted({e[2] for e in bl})[:3], "..", sorted({e[2] for e in bl})[-2:], "first:", ev[:8])
