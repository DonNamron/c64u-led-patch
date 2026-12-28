"""Writes the key code -> LED table of led_effects.h from the C64 key matrix and the keyboard's LED order."""
import re
from pathlib import Path

# CIA 1 port A bit = row of this list, port B bit = place in the row
MATRIX = """DEL RET RIGHT F7 F1 F3 F5 DOWN
3 W A 4 Z S E LSH
5 R D 6 C F T X
7 Y G 8 B H U V
9 I J 0 M K O N
+ P L - . : @ ,
POUND * ; HOME RSH = UP /
1 LEFT CTRL 2 SPACE CBM Q STOP""".split("\n")
MATRIX = [r.split() for r in MATRIX]
LEDS = ("SPACE . . . . CBM LSH Z X C V B N M , . / RSH DOWN RIGHT F7 F5 RET = ; : L K J H G F D S A LOCK STOP "
        "CTRL Q W E R T Y U I O P @ * UP RESTORE F3 F1 DEL HOME POUND - + 0 9 8 7 6 5 4 3 2 1 LEFT").split()
LEDS[1:5] = ["-space-"] * 4
swap = lambda v, a, b: b if v == a else a if v == b else v


def table():
    out = [LEDS.index(MATRIX[swap(c >> 3, 0, 7)][swap(c & 7, 3, 7)]) for c in range(64)]
    names = [MATRIX[swap(c >> 3, 0, 7)][swap(c & 7, 3, 7)] for c in range(64)]
    return out + [LEDS.index("RESTORE"), LEDS.index("LOCK")], names


if __name__ == "__main__":
    t, n = table()
    lines = ["    " + " ".join(f"{v:2d}," for v in t[i:i + 8]) + " // " + " ".join(n[i:i + 8]) for i in range(0, 64, 8)]
    lines.append(f"    {t[64]}, {t[65]},                         // RESTORE, SHIFT LOCK")
    p = Path(__file__).resolve().parent.parent / "src/led_effects.h"
    s = p.read_bytes().decode()
    s, k = re.subn(r"(fx_code_led\[66\] = \{\n).*?(\n\};)", lambda m: m[1] + "\n".join(lines) + m[2], s, flags=re.S)
    assert k == 1
    p.write_bytes(s.encode())
    print("\n".join(lines))
