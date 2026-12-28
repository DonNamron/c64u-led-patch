"""Pictures of the lit effects: shots.py OUT.png. Takes the surfaces out of tools/apply.py. Needs g++ (run in the build image)."""
import re, subprocess, struct, sys, zlib
from pathlib import Path
here = Path(__file__).resolve().parent; a = (here.parent / "tools/apply.py").read_text()
table = a[a.index("static const struct { uint16_t hue, ink;"):]; table = table[:table.index("    };\n") + 7]
code = '#include <stdio.h>\n#include "led_effects.h"\n' + table + r'''
static fx_settings set(int m, int hue) { fx_settings s; memset(&s, 0, sizeof(s)); s.radius = 5; s.fade = 655; s.idle_ms = 99999999; if (m >= 0) { s.hue = metals[m].hue; s.ink_hue = metals[m].ink; memcpy(s.metal, metals[m].c, sizeof(s.metal)); } else { s.hue = hue; s.ink_hue = (hue + 384) % 768; for (int i = 0; i < 5; i++) s.metal[i] = fx_metal(hue, i == 4 ? 255 : i * 64); }
  fx_rgb v[6] = { { 255, 0, 200 }, { 0, 255, 255 }, { 255, 255, 0 }, { 128, 0, 255 }, { 0, 255, 60 }, { 255, 120, 0 } }; int h[6] = { 672, 384, 192, 576, 288, 96 }; for (int i = 0; i < 6; i++) { s.voice[i] = v[i]; s.sid_hue[i] = h[i]; } return s; }
static KeyEffects e; static void out() { }
int main() { fx_rgb c[70]; for (int row = 0; row < 14; row++) { int surf[14] = { 0, 1, 2, 3, 4, -1, 0, 3, 4, 0, 4, -1, 3, 4 }, kind = row < 6 ? FX_KEY_SQUEEZE : row < 9 ? FX_KEY_INK : row < 11 ? FX_KEY_WAVE : FX_KEY_OFF; fx_settings s = set(surf[row], 512); s.key_effect = kind; s.rainbow = row == 8; if (row >= 11) { s.sid = true; s.sid_style = row < 13 ? 1 : 2; } e.clear(); fx_input in; memset(&in, 0, sizeof(in));
   for (int t = 0; t < 620; t++) { if (row < 11) { if (t == 200) e.key(0x1A, &s); if (t == 260) e.key(0x9A, &s); if (t == 235) { e.key(0x0A, &s); } if (t == 240) e.key(0x8A, &s); if (t == 250) e.key(0x26, &s); if (t == 255) e.key(0xA6, &s); } else for (int v = 0; v < (row == 12 ? 6 : 3); v++) { int p = (t + v * 9) % (23 + 8 * v); in.env[v] = p < 4 ? p * 60 : p < 12 + v * 5 ? 200 - p * 6 : 0; if (in.env[v] < 0) in.env[v] = 0; }
     e.advance(20, &in, &s); int at[6] = { 199, 210, 230, 258, 285, 330 }; for (int k : at) if (k == t) { e.render(c, &s); for (int i = 0; i < 70; i++) printf("%d %d %d ", c[i].r, c[i].g, c[i].b); printf("\n"); } } } }
'''
src = here.parent / "src/led_effects.h"; Path("shots.cc").write_text(code); Path("led_effects.h").write_bytes(src.read_bytes())
subprocess.run(["g++", "-std=c++11", "-O2", "-w", "-o", "shots", "shots.cc"], check=True)
frames = [list(map(int, l.split())) for l in subprocess.run(["./shots"], capture_output=True, text=True, check=True).stdout.splitlines()]
pos = [tuple(map(int, p)) for p in re.findall(r"\{\s*(\d+)\s*,\s*(\d+)\s*\}", src.read_text()[src.read_text().index("fx_position[FX_KEYS] = {"):])][:70]; assert len(pos) == 70
W, H, cols = 310, 100, 6; img = bytearray((W * cols) * (H * (len(frames) // cols)) * 3)
for n, f in enumerate(frames):
    ox, oy = (n % cols) * W + 8, (n // cols) * H + 8
    for i, (x, y) in enumerate(pos):
        rgb = [int(255 * (v / 255) ** (1 / 2.2)) for v in f[3 * i:3 * i + 3]]  # LEDs are linear, a screen is not
        for yy in range(oy + y * 2, oy + y * 2 + 14):
            o = (yy * W * cols + ox + x * 2) * 3; img[o:o + 14 * 3] = bytes(rgb) * 14
w, h = W * cols, H * (len(frames) // cols); raw = b"".join(b"\0" + bytes(img[y * w * 3:(y + 1) * w * 3]) for y in range(h))
chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
Path(sys.argv[1]).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
