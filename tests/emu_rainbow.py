"""Rainbow splash in ue2emu: the hue of each lit key by its distance from H. Run in /ledpatch/test."""
import colorsys, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent)]
from emu_test import run, kb
ROW = list(range(29, 21, -1))  # H J K L : ; = RETURN
script = ["wait 20000", "hold h"] + ["wait 40", "leds json"] * 24 + ["release h", "wait 1500", "leds json"]
with ThreadPoolExecutor(4) as ex:
    j = {(c, col): ex.submit(run, f"rb{c}{col}", "patched", kb(LedStrip_Mode="Splash", Splash_Radius=9, Splash_Colors=c, Fixed_Color=col, Strip_Intensity=31, LedStrip_Auto_SID_Mode="Disabled"), script)
         for c, col in (("Rainbow", "Red"), ("Rainbow", "Blue"), ("Rainbow", "White"), ("Single", "Blue"))}
for k, f in j.items():
    fr = [x["keyboard"] for x in f.result()]; best = [max((x[i] for x in fr[:-1]), key=sum) for i in ROW]
    hue = [round(colorsys.rgb_to_hsv(*c)[0] * 360) if sum(c) else None for c in best]
    print(k, "hue by distance", hue, "key", best[0], "dark after release:", not any(map(sum, fr[-1][:70])))
