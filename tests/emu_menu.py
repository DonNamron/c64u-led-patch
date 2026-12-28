"""Walks through every row of the Splash Mode part of the menu: each value, greyed-out rows, saving. Run in /ledpatch/test."""
import re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent)]
from emu_test import run, kb

COLORS = "Red Scarlet Orange Amber Yellow Lemon-Lime Chartreuse Lime Green Jade Spring_Green Aquamarine Cyan Deep_Sky_Blue Azure Royal_Blue Blue Indigo Violet Purple Magenta Fuchsia Rose Cerise White".replace("_", " ")
COLORS = re.findall(r"Spring Green|Deep Sky Blue|Royal Blue|[A-Z][\w-]+", COLORS)
ROWS = [("Key Effect", "Splash Key Effect", ["Splash (R)", "Supernova (R)", "Water (R)", "Lightning (R)", "Phosphor (R)", "Typing Speed (R)", "Ink (R)", "Color Wave (R)", "Squeeze (R)", "Matrix Rain", "Falling Blocks", "Fireflies", "Pong", "Snake", "Off"]),
        ("Effect Radius", "Splash Radius", [str(i) for i in range(1, 18)]),
        ("Effect Colors", "Splash Colors", ["Single", "Rainbow"]),
        ("Surface", "Splash Surface", ["Main Color", "Gold", "Copper", "Steel", "Titanium", "Oil Slick"]),
        ("Glow Type", "Splash Glow Type", ["Main Color", "Thermal", "Plasma", "Spectrum", "Radar"]),
        ("Persistence", "Splash Persistence", ["1/2 Second", "1 Second", "2 Seconds", "4 Seconds", "8 Seconds"]),
        ("SID Notes", "Splash SID Notes", ["Off", "RGB", "Neon", "Fire", "Ice", "Main Color"]),
        ("SID Style", "Splash SID Style", ["Splashes", "Stage Lights", "Music Ink"]),
        ("Drive Tracker", "Splash Drive Tracker", ["Off", "Drive A", "Drive B", "Drive A + B"]),
        ("Tracker Color", "Splash Tracker Color", COLORS),
        ("Tracker Style", "Splash Tracker Style", ["Smooth", "Sharp"]),
        ("Idle Show", "Splash Idle Show", ["Off", "Matrix Rain", "Fire", "Snake", "Falling Blocks", "Lightning Storm", "Raindrops", "Pong", "Fireflies"]),
        ("Idle Show After", "Splash Idle Time", ["10 Seconds", "30 Seconds", "1 Minute", "2 Minutes", "5 Minutes", "10 Minutes"])]
PHOS = ("Splash Glow Type", "Splash Persistence")
FIRST = 14  # cursor steps down to Key Effect
ALL_ON = {"Splash SID Notes": "RGB", "Splash Drive Tracker": "Drive A", "Splash Idle Show": "Fire"}
nav = ["wait 17000", "button", "wait 1200"] + ["key down", "wait 200"] * 7 + ["key return", "wait 900"]
down = lambda n: ["key down", "wait 150"] * n
step = lambda key="down": ["key return", "wait 500", "key " + key, "wait 200", "key return", "wait 500", "screen"]
cfg = lambda mode, d: kb(LedStrip_Mode=mode, LedStrip_Auto_SID_Mode="Enabled") + "".join(f"{k}={v}\n" for k, v in d.items())
seen = lambda text, label: re.findall(r"\|" + re.escape(label) + r"  +(.*?) *\|", text)
bad = 0


def say(ok, *t):
    global bad; bad += not ok; print("ok  " if ok else "FAIL", *t)


tidy = list


# rows that must not react: (why, settings, mode, rows)
K = lambda e, **more: {"Splash Key Effect": e, **{"Splash " + k.replace("_", " "): v for k, v in more.items()}}
GREY = [("another mode", ALL_ON, "Rainbow", range(13)), ("tracker off", {}, "Splash", (3, 4, 5, 9, 10)), ("SID notes off", {}, "Splash", (7,)), ("idle show off", {}, "Splash", (12,)), ("pong", K("Pong"), "Splash", (1, 2, 3, 4)), ("stage lights alone", K("Off", SID_Notes="Fire", SID_Style="Stage Lights"), "Splash", (1, 3, 5)),
        ("water", K("Water (R)"), "Splash", (3, 4, 5)), ("no key effect", K("Off"), "Splash", (1, 2, 3)), ("falling blocks alone", K("Off", Idle_Show="Falling Blocks"), "Splash", (1, 2, 4)), ("fireflies alone", K("Off", Idle_Show="Fireflies"), "Splash", (1, 2, 4, 5)), ("storm alone", K("Off", Idle_Show="Lightning Storm"), "Splash", (2,)), ("snake alone", K("Off", Idle_Show="Snake"), "Splash", (1, 2)), ("phosphor", K("Phosphor (R)"), "Splash", (2, 3)), ("typing speed", K("Typing Speed (R)"), "Splash", (2,)),
        ("ink", K("Ink (R)"), "Splash", (4,)), ("color wave", K("Color Wave (R)"), "Splash", (2, 4, 5)), ("squeeze", K("Squeeze (R)"), "Splash", (2, 4, 5))]
LIVE = [("supernova", K("Supernova (R)"), (1, 2)), ("SID style", {"Splash SID Notes": "Ice", "Splash SID Style": "Splashes"}, (7,)), ("pong with idle show", K("Pong", Idle_Show="Fire"), (11, 12)), ("water", K("Water (R)"), (1,)), ("lightning", K("Lightning (R)"), (1,)), ("off with SID notes", K("Off", SID_Notes="Ice"), (1,)), ("music ink alone", K("Off", SID_Notes="Ice", SID_Style="Music Ink"), (1, 3, 5)), ("storm alone", K("Off", Idle_Show="Lightning Storm"), (1,)), ("rain alone", K("Off", Idle_Show="Raindrops"), (1,)), ("typing speed", K("Typing Speed (R)"), (1,)), ("phosphor", K("Phosphor (R)", Glow_Type="Main Color"), (1, 4, 5)),
        ("ink", K("Ink (R)"), (1, 2, 3, 5)), ("color wave", K("Color Wave (R)"), (1, 3)), ("squeeze", K("Squeeze (R)"), (1, 3))]
# Effect Radius against every key effect and idle show on its own
GREY += [("only " + e, {"Splash Key Effect": e}, "Splash", (1,)) for e in ROWS[0][2][9:]] + [("only idle " + e, {"Splash Key Effect": "Off", "Splash Idle Show": e}, "Splash", (1,)) for e in ROWS[11][2] if e not in ("Lightning Storm", "Raindrops")]
LIVE += [("only " + e, {"Splash Key Effect": e}, (1,)) for e in ROWS[0][2][:9]]
if __name__ == "__main__":
    L_ID = {x[0] + str(i): i for i, x in enumerate(LIVE)}; LIVE = [(x[0] + str(i), *x[1:]) for i, x in enumerate(LIVE)]
    with ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 8) as ex:
        V = {}
        for i, (label, name, values) in enumerate(ROWS):
            half = (len(values) + 1) // 2 if len(values) > 12 else len(values)
            for a in range(0, len(values) - 1, half):
                part = values[a:a + half + 1]
                V[i, a] = part, ex.submit(run, f"mv{i}_{a}", "patched", cfg("Splash", {**ALL_ON, **({"Splash Key Effect": "Phosphor (R)"} if name in PHOS else {"Splash Key Effect": "Ink (R)"} if name == "Splash Surface" else {}), name: part[0]}), nav + down(FIRST + i) + ["screen"] + step() * (len(part) - 1), (), "ready.bin", True)
        G = [(why, r, ex.submit(run, f"mg{g}_{r}", "patched", cfg(mode, d), nav + down(FIRST + r) + ["screen", "key return", "wait 500", "screen"], (), "ready.bin", True)) for g, (why, d, mode, rows) in enumerate(GREY) for r in rows]
        L = [(why, r, ex.submit(run, f"ml{L_ID[why]}_{r}", "patched", cfg("Splash", d), nav + down(FIRST + r) + ["screen"] + step(), (), "ready.bin", True)) for why, d, rows in LIVE for r in rows]
        M = {on: ex.submit(run, f"mm{on}", "patched", cfg("Splash", {"Splash SID Notes": on}), nav + down(9) + ["screen"] + step("up"), (), "ready.bin", True) for on in ("RGB", "Off")}
        B = ex.submit(run, "mblack", "patched", cfg("Splash", {**ALL_ON, "Power LED Mode": "Custom", "Power LED Track Blink": "Drive A", "Power LED Track Blink Color": "Cerise"}), nav + down(FIRST + 19) + ["screen"] + step() * 2, (), "ready.bin", True)
        # the row reacts at once when the effect above it changes, both ways
        W = {k: ex.submit(run, "mw" + n, "patched", cfg("Splash", {"Splash Key Effect": k}), nav + down(FIRST) + step(d) + down(1) + ["key return", "wait 500", "screen", "key down", "wait 200", "key return", "wait 500", "screen"], (), "ready.bin", True) for k, d, n in (("Squeeze (R)", "down", "a"), ("Matrix Rain", "up", "b"))}
        # one step on every row, leave the menu, then start again from what is in flash
        s = nav + down(FIRST)
        for i, (label, _, _) in enumerate(ROWS): s += (step() if i not in (3, 4, 5) else []) + down(1)
        S = ex.submit(run, "msave", "patched", cfg("Splash", {n: ("4" if n == "Splash Radius" else "Main Color" if n == "Splash Glow Type" else v[1] if n in ALL_ON else v[0]) for _, n, v in ROWS}), s + ["key left", "wait 900", "key return", "wait 2500"], (), "ready.bin", True)
        saved = S.result()
        R = ex.submit(run, "msaved", "patched", None, nav + ["screen"] + down(FIRST) + ["screen"] + down(12) + ["screen"], (), "w/msave/f.bin", True)
        ex.submit(run, "msave2", "patched", cfg("Splash", {"Splash Key Effect": "Phosphor (R)", "Splash Glow Type": "Main Color"}), nav + down(FIRST + 4) + step() + down(1) + step() + ["key left", "wait 900", "key return", "wait 2500"], (), "ready.bin", True).result()
        R2 = ex.submit(run, "msaved2", "patched", None, nav + down(FIRST + 12) + ["screen"], (), "w/msave2/f.bin", True)
    for (i, a), (part, f) in V.items():
        got = tidy(seen(f.result(), ROWS[i][0])); say(got == part, ROWS[i][0], got if got != part or len(got) < 8 else f"{len(got)} values, {got[0]} to {got[-1]}")
    for why, r, f in G:
        got = tidy(seen(f.result(), ROWS[r][0])); say(len(got) == 2 and len(set(got)) == 1 and "+--------+" not in f.result(), "greyed out:", why, "-", ROWS[r][0], got)
    for why, r, f in L:
        got = tidy(seen(f.result(), ROWS[r][0])); say(len(set(got)) == 2, "usable:", why, "-", ROWS[r][0], got)
    for on, f in M.items():
        got = re.findall(r"\|Music Detect +(\w+)", f.result())
        say(got and (("Disabled" in got) == (on == "Off")), "Music Detect with SID Notes", on, got)
    got = seen(B.result(), "Track Blink Color"); say(got == ["Cerise", "White", "Black (Off)"], "Track Blink Color", got)
    for (k, f), change in zip(W.items(), (False, True)):
        got = seen(f.result(), "Effect Radius"); say(got and (got[-1] != "4") == change, "Effect Radius after changing from", k, "to", seen(f.result(), "Key Effect")[-1:], got)
    text = R.result()
    for i, (label, _, v) in enumerate(ROWS):
        if i in (3, 4, 5): continue  # greyed out in that run
        want = "5" if i == 1 else v[2] if ROWS[i][1] in ALL_ON else v[1]
        got = seen(text, label); say(got and got[-1] == want, "after a restart:", label, got[-1:], "want", want)
    got = seen(R2.result(), "Glow Type")[-1:] + seen(R2.result(), "Persistence")[-1:]; say(got == ["Thermal", "4 Seconds"], "after a restart: Glow Type, Persistence", got)
    print("failed:", bad)
