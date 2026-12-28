"""Power LED (LED 70) test: rebuilds what the LED chain is sent for LED 70 from the logged register writes. Run in /ledpatch/test."""
import re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent)]
from emu_test import cores, kb, PATTERNS

LINE = re.compile(r"io W 0x101009([0-9a-f]{2}) 0x([0-9a-f]+) .* t=([0-9.]+)")


def run(name, app, cfg, script, extra=()):
    """-> list of (time, (r, g, b)) each time LED 70 is sent another colour"""
    core = cores.get()
    try:
        w = Path(f"w/p_{name}"); shutil.rmtree(w, ignore_errors=True); w.mkdir(parents=True)
        shutil.copy("roms.bin", w / "f.bin"); (w / "s.ctl").write_text("\n".join(script) + "\nquit\n"); (w / "s.cfg").write_text(cfg)
        p = subprocess.Popen(["taskset", "-c", str(core), "timeout", "80", "./ue2emu", "run", "--headless", "--speed", "max", "--board", "c64u", "--firmware",
            f"../ref/{app}.app", "--flash", str(w / "f.bin"), "--roms", "../rootfs/__w/roms", "--c64", "trx64", "--script", str(w / "s.ctl"),
            "--settings", str(w / "s.cfg"), "--max-seconds", "70", "--log", "io", *extra], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
        data, mapping = [0] * 256, list(range(213)); sel = frm = inten = 0; out = []; tail = []
        for l in p.stdout:
            m = LINE.match(l)
            if not m:
                if not l.startswith("io "): tail = (tail + [l])[-12:]
                continue
            a, v, t = int(m[1], 16), int(m[2], 16) & 255, float(m[3])
            if a == 0xFC: sel = v & 1
            elif a == 0xFD: frm = v
            elif a == 0xFE: inten = v
            elif a == 0xFF:
                g, r, b = [min(255, data[(frm + mapping[210 + c]) % 213] * inten // 128) for c in range(3)]
                if not out or out[-1][1] != (r, g, b): out.append((t, (r, g, b)))
            elif sel and a < 213: mapping[a] = v
            else: data[a] = v
        if p.wait(): print(name, "".join(tail))
        return out
    finally:
        cores.put(core)


after = lambda s, t: [c for i, (x, c) in enumerate(s) if x > t or i == len(s) - 1 or s[i + 1][0] > t]
near = lambda c, w: all(abs(a - b) <= 3 for a, b in zip(c, w))
if __name__ == "__main__":
    cust = dict(Power_LED_Mode="Custom", LedStrip_Auto_SID_Mode="Disabled", Strip_Intensity=16, Power_LED_Brightness=16)
    red, blue, green, dark = (128, 0, 0), (0, 0, 128), (0, 128, 0), (0, 0, 0)
    part = sys.argv[1] if len(sys.argv) > 1 else "all"
    rows = []
    with ThreadPoolExecutor(8) as ex:
        for m in ["Off", "Fixed Color", "SID Music", "Splash", "Rainbow", "Rainbow Sparkle", "Default", "Programmatic"] if part != "rest" else []:
            for p in (PATTERNS if m == "Rainbow" else ["Single Color", "Circular"] if m == "Default" else PATTERNS[:1]):
                k = dict(LedStrip_Mode=m, LedStrip_Pattern=p)
                rows.append((f"{m}/{p} custom On=Red", {red}, ex.submit(run, f"a{len(rows)}", "patched", kb(**k, **cust, Power_LED_Output_1="On", Power_LED_Color_1="Red", Power_LED_Output_2="Off"), ["wait 20000"]), 18))
                for app in (("ultimate", "patched") if m != "Splash" else ("patched",)):
                    rows.append((f"{m}/{p} normal {app}", None, ex.submit(run, f"a{len(rows)}", app, kb(**k, LedStrip_Auto_SID_Mode="Disabled", Strip_Intensity=16), ["wait 20000"]), 18))
        c = dict(cust, LedStrip_Mode="Splash")
        for n, o1, o2, drive, want in [("both lit: 2 covers 1", "On", "Drive A Pwr", "Enabled", {blue}), ("2 off: 1 shows", "On", "Drive A Pwr", "Disabled", {red}),
                                       ("none lit", "Off", "Drive A Pwr", "Disabled", {dark}), ("idle: not active", "Off", "!(DrvAAct)", "Enabled", {blue})]:
            rows.append((n, want, ex.submit(run, f"b{len(rows)}", "patched", kb(**c, Power_LED_Output_1=o1, Power_LED_Color_1="Red", Power_LED_Output_2=o2, Power_LED_Color_2="Blue") + f"[Drive A Settings]\nDrive={drive}\n", ["wait 20000"]), 18))
        load = ["wait 17000", 'type load"$",8', "wait 800", "key return", "wait 9000", "png load.png"]
        rows.append(("LOAD from drive A", {red, blue}, ex.submit(run, "load", "patched", kb(**c, Power_LED_Output_1="On", Power_LED_Color_1="Red", Power_LED_Output_2="Drive A Act", Power_LED_Color_2="Blue"), load), 17))
    bad = 0
    for n, want, f, t in rows:
        s = f.result(); got = after(s, t)
        if want is None:
            print(f"     {n:44} {sorted(set(got))[:4]}  changes {len(got)}"); continue
        ok = all(any(near(g, w) for w in want) for g in got) and all(any(near(g, w) for g in got) for w in want)
        bad += not ok
        print("ok  " if ok else "FAIL", f"{n:44}", sorted(set(got))[:6], [round(x, 2) for x, _ in s if x > t][:6])
    print("failed:", bad)
