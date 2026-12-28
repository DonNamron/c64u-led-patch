"""Loader and way-back tests in ue2emu. Run in /ledpatch/test."""
import shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent)]
from emu_test import cores, kb
import emu_test
GO = Path("launch.inc").read_text().replace("screen\n", "").splitlines()


def launch(name, patch, flash, after, app="ultimate"):
    core = cores.get()
    try:
        w = Path(f"w/l_{name}"); shutil.rmtree(w, ignore_errors=True); (w / "stick").mkdir(parents=True)
        shutil.copy(f"../ref/{patch}.ue2", w / "stick/LEDPatch121.ue2"); (w / "f.bin").write_bytes(flash)
        (w / "s.ctl").write_text("\n".join(GO + ["wait 6000", f"png {w}/ask.png"] + after) + "\nquit\n")
        r = subprocess.run(["taskset", "-c", str(core), "timeout", "80", "./ue2emu", "run", "--headless", "--speed", "max", "--board", "c64u", "--firmware", f"../ref/{app}.app",
            "--flash", str(w / "f.bin"), "--roms", "../rootfs/__w/roms", "--c64", "trx64", "--usb-dir", f"{w}/stick,ro", "--usb-dir-work", str(w / "u"), "--script", str(w / "s.ctl"), "--max-seconds", "60"],
            capture_output=True, text=True, errors="replace")
        (w / "log").write_text(r.stdout + r.stderr)
        starts = r.stdout.count("Initializing LED Strip")
        same = (w / "f.bin").read_bytes()[:0x400000] == flash[:0x400000]
        print(f"{name:34} loader seen: {'LED PATCH VERSION 2' in r.stdout}  firmware starts: {starts}  firmware area of flash unchanged: {same}  exit {r.returncode}" + ("" if r.returncode == 0 else r.stderr[-300:]))
        return w / "f.bin"
    finally:
        cores.put(core)


good = Path("roms.bin").read_bytes(); other = bytearray(good); other[0x220000 + 700000] ^= 1
yes = ["key return", "wait 9000", "button", "wait 1500", "screen"]
with ThreadPoolExecutor(8) as ex:
    a = ex.submit(launch, "accepted, yes", "ledpatch.emu", good, yes)
    ex.submit(launch, "accepted, no", "ledpatch.emu", good, ["key n", "wait 7000", "png w/no.png"])
    ex.submit(launch, "other firmware in flash", "ledpatch.emu", bytes(other), yes)
    ex.submit(launch, "real file, FPGA core 125", "ledpatch.real", good, yes)
    # settings saved by the patch, then the official firmware on the same flash
    sp = kb(LedStrip_Mode="Splash", Splash_Radius=9, Power_LED_Mode="Custom")
    b = ex.submit(emu_test.run, "keep", "patched", sp, ["wait 20000", "leds json"])
b.result(); still = ["wait 20000", "leds json", "wait 500", "leds json"]
back = emu_test.run("back2", "ultimate", None, still, flash="w/keep/f.bin")
ref = emu_test.run("ref2", "ultimate", kb(LedStrip_Mode="Default"), still)
print("official firmware after a saved Splash shows the same as Default:", back == ref or [f["keyboard"][:3] for f in back + ref])
