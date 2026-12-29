"""The Splash mode's effects in the real firmware. Run in /ledpatch/test."""
import shutil, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent)]
from emu_test import run, kb
base = dict(LedStrip_Mode="Splash", LedStrip_Auto_SID_Mode="Enabled", Strip_Intensity=31, Fixed_Color="Blue")
TOP = list(range(54, 70)); SECOND = list(range(37, 53))  # DEL .. <-, CTRL .. RESTORE


def disk(kind):
    """An image with one long program that crosses the whole disk (and both sides)."""
    if kind == "d81":
        off = lambda t, s: ((t - 1) * 40 + s) * 256; size = off(81, 0)
        order = [(t, s) for t in range(1, 80, 6) if t != 37 for s in (0, 20)]; head, first = (40, 0), (40, 3)
    else:
        z = lambda t: 21 if t < 18 else 19 if t < 25 else 18 if t < 31 else 17
        spt = lambda t: z(t - 35 if t > 35 else t)
        off = lambda t, s: (sum(map(spt, range(1, t))) + s) * 256; size = off(71 if kind == "d71" else 36, 0)
        order = [(t, s) for t in (*range(1, 36, 4), *(range(37, 71, 4) if kind == "d71" else ())) if t not in (18, 53) for s in (0,)]; head, first = (18, 0), (18, 1)
    d = bytearray(size); prg = b"\x01\x08\x0b\x08\x0a\x00\x99\x22\x48\x49\x22\x00\x00\x00" + bytes(254 * len(order))
    for i, (t, s) in enumerate(order):
        n = order[i + 1] if i + 1 < len(order) else (0, 255)
        d[off(t, s):off(t, s) + 256] = bytes(n) + prg[i * 254:i * 254 + 254]
    b = off(*head)
    if kind == "d81":
        d[b:b + 3] = bytes([40, 3, 0x44]); d[b + 4:b + 0x1D] = b"TEST".ljust(25, b"\xa0"); d[b + 0x19:b + 0x1B] = b"3D"
        for s, n in ((1, (40, 2)), (2, (0, 255))): d[off(40, s):off(40, s) + 6] = bytes([*n, 0x44, 0xBB, 0x41, 0x42])
    else:
        d[b:b + 4] = bytes([18, 1, 65, 0x80 if kind == "d71" else 0]); d[b + 0x90:b + 0xAB] = b"TEST".ljust(27, b"\xa0"); d[b + 0xA5:b + 0xA7] = b"2A"
    e = off(*first); d[e:e + 5] = bytes([0, 255, 0x82, 1, 0]); d[e + 5:e + 21] = b"TRACKS".ljust(16, b"\xa0"); d[e + 30] = len(order)
    return bytes(d)


sample = lambda n, ms: [f"wait {ms}", "leds json"] * n
go = Path("launch.inc").read_text().splitlines(); go = go[:go.index("screen")]; go[0] = "wait 17000"
SID = ["wait 17000", "type fori=0to24:poke54272+i,0:next:poke54296,15:poke54278,240:poke54285,240", "wait 1500", "key return", "wait 2500",
       "type 1 poke54276,17:poke54283,17:fori=1to200:next:poke54276,16:poke54283,16", "wait 1500", "key return", "wait 700", "type 2 fori=1to200:next:goto1", "wait 900", "key return", "wait 700", "type run", "wait 300", "key return", "wait 1500"]
part = sys.argv[2] if len(sys.argv) > 2 else "all"  # or: drives
GLOWS = ("Main Color", "Thermal", "Plasma", "Spectrum", "Radar")
EASY = ("Matrix Rain", "Fire"); MORE = ("Falling Blocks", "Lightning Storm", "Raindrops", "Pong", "Fireflies", "Snake")
LIT = ("Ink (R)", "Color Wave (R)", "Squeeze (R)")
KEYS = ("Matrix Rain", "Falling Blocks", "Fireflies", "Pong", "Snake")
bad = 0


def say(ok, *t):
    global bad; bad += not ok; print("ok  " if ok else "FAIL", *t, flush=True)


with ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 8) as ex:
    sub = lambda n, script, extra=(), more="", flash="ready.bin", **k: ex.submit(run, "fx_" + n, "patched", kb(**{**base, **k}) + more, script, extra, flash)
    J = {}
    if part == "drives": base.update(Splash_Radius=4)
    two = ["wait 19000", "hold a", "wait 40", "hold l", "release a", "wait 20", "release l"] + sample(40, 20) + ["wait 600", "leds json"]
    for e in ("Splash (R)", "Supernova (R)", "Lightning (R)", "Off"): J[e.replace(" (R)", "")] = sub(e[:4], two, Splash_Key_Effect=e, Splash_Radius=8)
    for e in KEYS: J["key", e] = sub("key" + e[:4], ["wait 19000"] + sample(20, 100) + ["hold a", "wait 60", "release a"] + sample(20, 100), Splash_Key_Effect=e)
    for e in LIT: J["lit", e] = sub("lit" + e[:3], ["wait 19000"] + sample(3, 100) + ["hold g", "wait 700", "leds json", "release g", "wait 300", "leds json", "wait 6000", "leds json"], Splash_Key_Effect=e, Splash_Radius=3, Splash_Persistence="1 Second")
    for m in ("Gold", "Copper", "Steel", "Titanium", "Oil Slick"): J["metal", m] = sub("metal" + m[:3], ["wait 19000", "leds json"], Splash_Key_Effect="Ink (R)", Splash_Surface=m)
    J["music ink"] = sub("mink", SID + sample(60, 60), Splash_SID_Notes="RGB", Splash_SID_Style="Music Ink", Splash_Key_Effect="Off", Splash_Radius=3)
    for e in ("Splash (R)", "Supernova (R)", "Water (R)", "Lightning (R)", "Phosphor (R)", "Typing Speed (R)", "Ink (R)", "Off"): J["quiet", e] = sub("quiet" + e[:4], ["wait 19000"] + sample(3, 200), Splash_SID_Notes="Neon", Splash_SID_Style="Music Ink", Splash_Key_Effect=e, Fixed_Color="White")
    TWO = [x.replace("2 fori=1to200:next:goto1", "2 poke54322,17:fori=1to200:next:poke54322,16:goto1") for x in SID]; at = TWO.index("key return"); TWO[at + 2:at + 2] = ["type poke54324,240", "wait 700", "key return", "wait 700"]
    for n, scr in (("one SID", SID), ("two SIDs", TWO)): J["lights", n] = sub("lights" + n[:3], scr + sample(60, 60), more="[SID Addressing]\nUltiSID 2 Address=$D420\n", Splash_SID_Notes="RGB", Splash_SID_Style="Stage Lights", Splash_Key_Effect="Off")
    for k in (6, 31): J["dim", k] = sub(f"dim{k}", go + ["screen", "key return"] + sample(100, 90), ["--usb-dir", f"{(st := Path(f'w/fd_{k}')).mkdir(parents=True, exist_ok=True) or (st / 'tracks.d64').write_bytes(disk('d64')) and st},ro", "--usb-dir-work", f"w/fe_{k}"], flash="roms.bin", Splash_Key_Effect="Matrix Rain", Splash_Drive_Tracker="Drive A", Strip_Intensity=k)
    J["Water"] = sub("Water", ["wait 19000", "hold a", "wait 40", "release a"] + sample(150, 40), Splash_Key_Effect="Water (R)")
    for g in GLOWS: J["glow", g] = sub("glow" + g[:3], ["wait 19000", "hold g", "wait 60", "leds json", "wait 700", "leds json", "release g"] + sample(3, 500) + ["wait 2000", "leds json"], Splash_Key_Effect="Phosphor (R)", Splash_Glow_Type=g)
    for p in ("1/2 Second", "8 Seconds"): J["last", p] = sub("last" + p[0], ["wait 19000", "hold g", "wait 60", "release g", "leds json", "wait 900", "leds json", "wait 2000", "leds json"], Splash_Key_Effect="Phosphor (R)", Splash_Persistence=p, Splash_Glow_Type="Main Color")
    J["words"] = sub("words", ["wait 19000"] + [x for i in range(30) for x in (f"hold {'thequickbrownfox'[i % 16]}", "wait 80", f"release {'thequickbrownfox'[i % 16]}", "wait 120")] + ["leds json"], Splash_Key_Effect="Phosphor (R)")
    J["Speed"] = sub("Speed", ["wait 19000", "leds json"] + ["hold a", "wait 60", "leds json", "release a"] + ["hold a", "wait 40", "release a", "wait 40"] * 40 + ["leds json", "wait 8000", "leds json"], Splash_Key_Effect="Typing Speed (R)")
    for pal in ("RGB", "Neon", "Main Color"): J["SID", pal] = sub("SID" + pal[:3], SID + sample(60, 60), Splash_SID_Notes=pal, Splash_Radius=2)
    for r in (1, 17): J["wide", r] = sub(f"wide{r}", ["wait 19000", "hold g", "wait 60", "leds json"], Splash_Key_Effect="Phosphor (R)", Splash_Glow_Type="Thermal", Splash_Radius=r)
    for show in MORE: J["press", show] = sub("press" + show[:4], ["wait 17000", "hold a", "wait 60", "release a", "wait 9000", "leds json", "wait 2000"] + sample(100, 200) + ["hold a", "wait 60", "release a", "wait 1700", "leds json"], Splash_Idle_Show=show, Splash_Idle_Time="10 Seconds")
    for show in EASY:
        J["idle", show] = sub("idle" + show[:4], ["wait 17000", "hold a", "wait 60", "release a", "wait 9000", "leds json", "wait 3500"] + sample(20, 200) + ["hold a", "wait 60", "release a", "wait 1700", "leds json"], Splash_Idle_Show=show, Splash_Idle_Time="10 Seconds")
    ALL = dict(Splash_Key_Effect="Supernova (R)", Splash_Radius=17, Splash_SID_Notes="RGB", Splash_Drive_Tracker="Drive A + B", Splash_Idle_Show="Fire")
    for n, k in (("plain", {}), ("all", ALL), ("ink", dict(ALL, Splash_Key_Effect="Ink (R)", Splash_SID_Style="Music Ink")), ("sponge", dict(ALL, Splash_Key_Effect="Squeeze (R)", Splash_SID_Style="Stage Lights"))): J["work", n] = sub("work" + n, SID + [x for i in range(150) for x in (f"hold {'adgjl'[i % 5]}", "wait 40", f"release {'adgjl'[i % 5]}", "wait 40")] + ["leds json"], **k)
    for kind, typ in (("d64", "1541"), ("d81", "1581")):  # ue2emu has no 1571
        for style in ("Smooth", "Sharp"):
            st = Path(f"w/fs_{kind}{style}"); shutil.rmtree(st, ignore_errors=True); st.mkdir(parents=True); (st / f"tracks.{kind}").write_bytes(disk(kind))
            J["drive", kind, style] = sub(kind + style, go + ["screen", "key return"] + ([] if kind == "d64" else ["wait 1500", "key return"]) + sample(170, 150) + [f"png fx_{kind}.png"], ["--usb-dir", f"{st},ro", "--usb-dir-work", f"w/fu_{kind}{style}", *([] if kind == "d64" else ["--caps", "24000a26"])], flash="roms.bin",
                Splash_Key_Effect="Off", Splash_Drive_Tracker="Drive A", Splash_Tracker_Style=style)
F = {k: [f["keyboard"][:70] for f in j.result()] for k, j in J.items()}
lit = lambda f, over=0: [i for i, c in enumerate(f) if sum(c) > over]
white = lambda f: [i for i, c in enumerate(f) if min(c) > 60]
say(not any(white(f) for f in F["Splash"]) and max(len(lit(f)) for f in F["Splash"]) > 20, "Splash: no white,", max(len(lit(f)) for f in F["Splash"]), "keys at most")
say(any(white(f) for f in F["Supernova"]) and max(len(lit(f)) for f in F["Supernova"]) > 20 and not lit(F["Supernova"][-1]), "Supernova: white on", sorted({i for f in F["Supernova"] for i in white(f)}), "keys at most", max(len(lit(f)) for f in F["Supernova"]))
for e in KEYS:
    f = F["key", e]; n = [len(lit(g, 20)) for g in f]; used = {i for g in f for i in lit(g, 20)}
    say(min(n[20:]) > 0 and len({str(g) for g in f}) > 8 and (e not in ("Pong", "Snake", "Falling Blocks") or not used & set(range(5))), "Key Effect", e, "keys lit", n[::6], "used", len(used))
hue = lambda c: tuple(round(v / max(max(c), 1), 1) for v in c)
for e in LIT:
    f = F["lit", e]; far = [i for i in range(70) if i not in range(20, 48)]
    say(all(len(lit(g, 40)) == 70 for g in f) and hue(f[3][30]) != hue(f[2][30]) and hue(f[3][29 if e[0] != "S" else 27]) != hue(f[2][29]), e, "G at rest", f[2][30], "held", f[3][30], "two and three keys away", f[3][28], f[3][27], "6 s later", f[5][30])
print("surfaces, darkest to brightest key:", *(f"{k[1]} {min(f[0], key=sum)} {max(f[0], key=sum)}" for k, f in F.items() if k[0] == "metal"))
say(len({str(f[0]) for k, f in F.items() if k[0] == "metal"}) == 5 and all(len(lit(f[0], 30)) == 70 for k, f in F.items() if k[0] == "metal"), "Surface: five different ones, all keys lit")
for k, f in F.items():
    if k[0] == "quiet": say(all(len(lit(g, 0)) == (70 if k[1] == "Ink (R)" else 0) for g in f), "Music Ink without music,", k[1], "keys lit", [len(lit(g, 0)) for g in f])
f = F["music ink"]; say(all(len(lit(g, 40)) == 70 for g in f) and any(g[i][0] > 2 * g[i][2] for g in f for i in range(5, 70)), "Music Ink: lit, reddest key", max((g[i] for g in f for i in range(70)), key=lambda c: c[0] - c[2]))
for n in ("one SID", "two SIDs"):
    f = F["lights", n]; col = {ch: [round(sum(g[i][ch] * i_x for i_x, i in enumerate(list(range(37, 53)))) / max(1, sum(g[i][ch] for i in range(37, 53))), 1) for g in f if sum(g[i][ch] for i in range(37, 53)) > 200] for ch in (0, 1)}
    say(all(col.values()) and sum(col[0]) / len(col[0]) < sum(col[1]) / len(col[1]), "Stage Lights,", n, "red around column", col[0][::9], "green", col[1][::9])
seen = {k: [max((max(g[i]) for i in TOP if min(g[i]) > 0.9 * max(g[i])), default=0) for g in F["dim", k]] for k in (6, 31)}
rest = {k: max(max(g[i]) for g in F["dim", k] for i in range(5, 37)) for k in (6, 31)}
say(max(seen[6]) > 235 and sum(v > 235 for v in seen[6]) >= 15 and abs(rest[6] - 255 * 6 / 31) < 12 and rest[31] > 235, "Drive Tracker with the keyboard at 6 of 31: head", max(seen[6]), "in", sum(v > 235 for v in seen[6]), "of 100 frames, the other keys", rest[6], "; at 31 they are", rest[31])
say(len({i for f in F["Lightning"][:4] for i in lit(f, 60)}) >= 8, "Lightning: struck", sorted({i for f in F["Lightning"][:4] for i in lit(f, 60)}), "dark at the end", not lit(F["Lightning"][-1]))
say(not any(lit(f) for f in F["Off"]), "Off: dark")
say(len({i for f in F["Water"] for i in lit(f, 12)}) >= 50 and not lit(F["Water"][-1], 8), "Water: reached", len({i for f in F["Water"] for i in lit(f, 12)}), "keys, lit after 1.6 s:", len(lit(F["Water"][40], 8)), "at the end:", len(lit(F["Water"][-1], 8)))
top = lambda c: max(c)
HUE = {"Thermal": lambda a, b: min(a) > 200 and b[0] > b[1] and b[0] > 5 * b[2], "Plasma": lambda a, b: min(a) > 200 and b[2] >= b[0] > b[1], "Spectrum": lambda a, b: a[0] > 235 and not a[2] and b[2] > b[0], "Radar": lambda a, b: a[2] > 235 and a[0] > 140 and b[1] > 3 * b[2] and b[0] < b[1], "Main Color": lambda a, b: a[2] > 235 and not a[0] + a[1] + b[0] + b[1]}
for g in GLOWS:
    f = F["glow", g]; n = [top(x[30]) for x in f]; ring = lit(f[1])
    say(HUE[g](f[1][30], f[3][30]) and n[1] >= n[0] and n[1] > 235 and n[1] > n[2] > n[3] > n[4] > 0 == n[5] and not lit(f[5]) and {10, 11, 29, 30, 31, 42, 43} <= set(ring) and len(ring) == 7 and max(top(f[1][i]) for i in ring if i != 30) < 70,
        "Phosphor", g, "G held", f[0][30], f[1][30], "released 0.5 1 1.5 s", f[2][30], f[3][30], f[4][30], "3.5 s", f[5][30], "H", f[1][29], "keys lit", len(ring))
a, b = F["last", "1/2 Second"], F["last", "8 Seconds"]; say(top(a[0][30]) > 200 and not lit(a[1]) and top(b[1][30]) > top(b[2][30]) > 40, "Persistence: after 0.9 s at 1/2 Second", a[1][30], "0.9 and 2.9 s at 8 Seconds", b[1][30], b[2][30])
f = F["words"][0]; say(sum(top(c) > 40 for c in f) <= 14 and len(lit(f)) < 45, "typing: keys above 40 of 255:", sum(top(c) > 40 for c in f), "lit at all:", len(lit(f)), "of 70")
s = F["Speed"]; say(not lit(s[0]) and s[1][34][2] > 200 > 60 > s[1][34][0] and s[2][34][0] > 200 and s[2][34][2] < 60 and len(lit(s[2])) > 20 and not lit(s[3]), "Typing Speed: at rest", len(lit(s[0])), "first key", s[1][34], "fast", s[2][34], len(lit(s[2])), "keys lit, at rest again", len(lit(s[3])))
for pal, a, b in (("RGB", 0, 1), ("Neon", 0, 1), ("Main Color", 2, 2)):
    f = F["SID", pal]; use = {tuple(int(x > max(c) * .6) for x in c) for g in f for c in g if sum(c) > 80}
    want = {"RGB": {(1, 0, 0), (0, 1, 0)}, "Neon": {(1, 0, 1), (0, 1, 1)}, "Main Color": {(0, 0, 1)}}[pal]
    say(want <= use and len(use) <= 4, "SID Notes", pal, "colours", sorted(use), "keys lit", sorted(len(lit(g)) for g in f)[::12])
for r, want in ((1, 1), (17, 30)):
    f = F["wide", r][0]; say(top(f[30]) > 235 and (len(lit(f)) == 1 if r == 1 else len(lit(f)) >= 30), "Effect Radius", r, "Phosphor: keys lit", len(lit(f)), "G to J", f[30], f[29], f[28])
for show in MORE:
    f = F["press", show]; n = [len(lit(g, 20)) for g in f]; used = {i for g in f[1:-1] for i in lit(g, 20)}
    say(n[0] == 0 and len(used) >= {"Falling Blocks": 64, "Snake": 15}.get(show, 40) and n[-1] == 0 and not (show in ("Falling Blocks", "Pong", "Snake") and used & set(range(5))) and (show[0] not in "LR" or all(c[2] >= max(c) for g in f[1:-1] for c in g)) and (show != "Fireflies" or not any(c[2] for g in f[1:-1] for c in g)), "Idle", show, "before", n[0], "during", n[1:-1:6], "keys used", len(used), "after a key", n[-1])
for show in EASY:
    f = F["idle", show]; n = [len(lit(g, 20)) for g in f]; say(n[0] == 0 and max(n[3:-1]) > 5 and n[-1] == 0, "Idle", show, "before", n[0], "during", n[3:-1:4], "after a key", n[-1])
XS = [120, 112, 104, 96, 88, 80, 72, 64, 56, 48, 40, 32, 24, 16, 8, 0]
for (_, kind, style), f in ((k, v) for k, v in F.items() if k[0] == "drive"):
    path = []
    for g in f:
        t = sum(sum(g[i]) for i in TOP); u = sum(sum(g[i]) for i in SECOND)
        if t + u: path.append((round(sum(sum(g[i]) * x for i, x in zip(TOP, XS)) / t / 8) if t > u else None, t < u))
    keys = [k for k, _ in path if k is not None]; sides = {b for _, b in path}; other = {i for g in f for i in lit(g)} - set(TOP) - set(SECOND)
    say(keys and min(keys) <= 1 and max(keys) >= 13 and not other and (kind == "d81" or not lit(f[-1])) and ((True in sides) == (kind != "d64")), kind, style, "head over keys", keys[::max(1, len(keys) // 24)], "second row used:", True in sides, "dark at the end:", not lit(f[-1]))
import re
work = [int(re.search(r"(\d+) instructions", Path(f"w/fx_work{n}/log").read_text())[1]) for n in ("plain", "all", "ink", "sponge")]
print(f"processor: everything on at once with music and fast typing takes {', '.join(f'{(w - work[0]) / 12e6:.1f}' for w in work[1:])} (Supernova, Ink with Music Ink, Squeeze with Stage Lights) million instructions a second more than Splash alone")
print("failed:", bad)
