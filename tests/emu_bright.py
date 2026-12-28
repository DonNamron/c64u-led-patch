"""Rainbow Sparkle starts with a 60 ms flash in the official firmware as well.
Separate power LED brightness: LED 70 against its setting, and the keys against the same settings without it. Run in /ledpatch/test."""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent)]
from emu_test import run, kb
from emu_power import run as power, after
nl = dict(LedStrip_Auto_SID_Mode="Disabled")
red = dict(Power_LED_Mode="Custom", Power_LED_Output_1="On", Power_LED_Color_1="Red", Power_LED_Output_2="Off")
MODES = [("Off", 0), ("Fixed Color", 0), ("SID Music", 0), ("Rainbow", 1), ("Rainbow", 4), ("Rainbow Sparkle", 0), ("Splash", 0), ("Programmatic", 0)]
PAT = ["Single Color", "Left to Right", "Right to Left", "Outward", "Circular"]
menu = ["button", "wait 1200"] + ["key down", "wait 200"] * 7 + ["key return", "wait 900"] + ["key down", "wait 200"] * 16
peak = lambda f: max(max(c) for c in f["keyboard"][:70])
bad = 0
def say(ok, *t):
    global bad; bad += not ok; print("ok  " if ok else "FAIL", *t)
with ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 8) as ex:
    P = {(m, p, k, b): ex.submit(power, f"br{m[:3]}{len(m)}{p}_{k}_{b}", "patched", kb(LedStrip_Mode=m, LedStrip_Pattern=PAT[p], Strip_Intensity=k, Power_LED_Brightness=b, **red, **nl), ["wait 19000"])
         for m, p in MODES for k, b in ((5, 31), (31, 4), (16, 0))}
    boot = ["wait 1000"] + ["leds json", "wait 150"] * 130
    K = {(m, p, c): ex.submit(run, f"bk{m[:3]}{len(m)}{p}{c}", "patched", kb(LedStrip_Mode=m, LedStrip_Pattern=PAT[p], Strip_Intensity=6, **nl, **(dict(red, Power_LED_Brightness=31) if c else {})),
         boot + (["hold h", "wait 300", "leds json", "release h"] if m == "Splash" else [])) for m, p in MODES for c in (0, 1)}
    T = ex.submit(run, "toggle", "patched", kb(LedStrip_Mode="Rainbow", LedStrip_Pattern=PAT[1], Strip_Intensity=6, **nl),
        ["wait 20000"] + menu + ["leds json", "key return", "wait 700", "screen", "key down", "wait 200", "key return"] + ["wait 60", "leds json"] * 60 + ["screen"])
for (m, p, k, b), f in P.items():
    got = after(f.result(), 18); want = min(255, 255 * b // 31)
    if m == "Programmatic": want = min(want, 255 * k // 31)
    say(all(abs(c[0] - want) <= 10 and c[1] == c[2] == 0 for c in got), f"{m}/{PAT[p]} keys {k} LED {b}: want red {want}, got", sorted({c[0] for c in got}))
for m, p in MODES:
    a, b = (K[m, p, c].result() for c in (0, 1))
    pa, pb = [peak(f) for f in a], [peak(f) for f in b]
    say((m == "Rainbow Sparkle" or max(pb) <= max(pa) + 3) and abs(pa[-1] - pb[-1]) <= 3, f"{m}/{PAT[p]} keys at 6 from power-on: brightest {max(pa)} normal, {max(pb)} with LED at 31; at the end {pa[-1]} {pb[-1]}")
t = [peak(f) for f in T.result()]
say(max(t) <= t[0] + 3 and min(t) >= t[0] - 6, "switched to Custom live in Rainbow: keys", t[0], "then", min(t), "to", max(t))
lock = ["wait 19000", "leds json", "shiftlock", "wait 600", "leds json", "shiftlock", "wait 600", "leds json"]
with ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 8) as ex:
    S = {(m, c): ex.submit(run, f"sl{m[:3]}{len(m)}{c}", "patched", kb(LedStrip_Mode=m, Strip_Intensity=6, **nl, **(dict(red, Power_LED_Brightness=31) if c else {})), lock) for m, p in MODES if p != 4 and m != "Programmatic" for c in (0, 1)} # there the official firmware refreshes no light
for m in dict.fromkeys(m for m, _ in S):
    a, b = ([f["keyboard"][70] for f in S[m, c].result()] for c in (0, 1))
    say(all(abs(x - y) <= 3 for p, q in zip(a, b) for x, y in zip(p, q)), m, "SHIFT LOCK light off/on/off: normal", a, "LED at 31", b)
print("failed:", bad)
