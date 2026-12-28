"""Runs the official and the patched firmware in ue2emu and compares the keyboard lights. Run in /ledpatch/test."""
import json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from queue import Queue

cores = Queue()
for c in os.environ.get("CORES", "1,9,11,14,19,22,23,24").split(","):
    cores.put(c)
KEYLED = dict(zip("zxcvbnm", range(7, 14))) | dict(zip("asdfghjkl", range(34, 25, -1))) | dict(zip("qwertyuiop", range(38, 48))) \
    | dict(zip("1234567890", range(68, 58, -1))) | {"return": 22, "space": 2, "f1": 53, "f7": 20, "del": 54, "stop": 36, "ctrl": 37, "cbm": 5}


def run(name, app, cfg, script, extra=(), flash="ready.bin", text=False):
    core = cores.get()
    try:
        w = Path(f"w/{name}"); shutil.rmtree(w, ignore_errors=True); w.mkdir(parents=True)
        shutil.copy(flash, w / "f.bin")
        (w / "s.ctl").write_text("\n".join(script) + "\nquit\n")
        cmd = ["taskset", "-c", str(core), "timeout", "80", "./ue2emu", "run", "--headless", "--speed", "max", "--board", "c64u",
               "--firmware", f"../ref/{app}.app", "--flash", str(w / "f.bin"), "--roms", "../rootfs/__w/roms", "--c64", "trx64",
               "--script", str(w / "s.ctl"), "--max-seconds", "60", *extra]
        if cfg:
            (w / "s.cfg").write_text(cfg); cmd += ["--settings", str(w / "s.cfg")]
        out = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
        (w / "log").write_text(out.stdout + out.stderr)
        frames = [json.loads(l) for l in out.stdout.splitlines() if l.startswith('{"board"')]
        want = sum(s == "leds json" for s in script)
        if not want - want // 50 <= len(frames) <= want: # a log line may cut into one
            sys.exit(f"{name}: {len(frames)} of {want} frames; " + (out.stdout + out.stderr)[-600:])
        return out.stdout if text else frames
    finally:
        cores.put(core)


kb = lambda **k: "[Keyboard Lighting]\n" + "\n".join(f"{a.replace('_', ' ')}={b}" for a, b in k.items()) + "\n"
MODES = ["Off", "Fixed Color", "SID Music", "Rainbow", "Rainbow Sparkle", "Default", "Programmatic"]
PATTERNS = ["Single Color", "Left to Right", "Right to Left", "Outward", "Circular"]
if __name__ == "__main__":
    still = ["wait 20000"] + ["leds json", "wait 400"] * 4
    jobs = {}
    with ThreadPoolExecutor(8) as ex:
        for m in MODES:
            for p in (PATTERNS if "Rainbow" == m else PATTERNS[:1]):
                for app in ("ultimate", "patched"):
                    jobs[m, p, app] = ex.submit(run, f"{m}-{p}-{app}".replace(" ", "_"), app, kb(LedStrip_Mode=m, LedStrip_Pattern=p, LedStrip_Auto_SID_Mode="Disabled"), still)
        jobs["back"] = ex.submit(run, "back", "ultimate", kb(LedStrip_Mode="Default") , still)
        for i, k in enumerate(["a", "return", "space", "p", "1", "f7", "ctrl", "f1"]):
            jobs["splash", k] = ex.submit(run, "splash_" + k, "patched", kb(LedStrip_Mode="Splash", Splash_Radius=3, Strip_Intensity=31, LedStrip_Auto_SID_Mode="Disabled"),
                ["wait 20000", "leds json", f"hold {k}", "wait 60", "leds json", "wait 90", "leds json", "wait 90", "leds json", "wait 1000", "leds json", f"release {k}", "wait 900", "leds json"])
    for (m, p, a) in [k for k in jobs if len(k) == 3 and k[2] == "ultimate"]:
        o, n = [[f["keyboard"] for f in jobs[m, p, x].result()] for x in ("ultimate", "patched")]
        print(f"{m:16} {p:14} same frames {sum(x == y for x, y in zip(o, n))}/4  largest difference {max(abs(a - b) for f, g in zip(o, n) for x, y in zip(f, g) for a, b in zip(x, y))} of 255  same colours {sorted(map(tuple, sum(o, []))) == sorted(map(tuple, sum(n, [])))}  LED70 official {o[0][70]} patched {n[0][70]}")
    for k in [k for k in jobs if k[0] == "splash"]:
        fr = [f["keyboard"] for f in jobs[k].result()]
        print("splash", k[1], "want LED", KEYLED[k[1]], *[(lambda l: l if len(l) < 25 else f"{len(l)} lit")([i for i in range(70) if any(f[i])]) for f in fr], "colour", fr[4][KEYLED[k[1]]], "LED70", fr[0][70])
