// What did not change is that of LED PATCH 11, to the last bit: every key effect but Colliding Splash, and the idle shows
// Matrix Rain, Fire, Lightning Storm, Raindrops, Fireflies. Needs its header as old_effects.h. The new
// shows draw other random numbers at their start, so both get the same seed once a show has begun.
#define private public
#define class struct
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
namespace was {
#include "old_effects.h"
}
#undef LED_EFFECTS_H
#undef FX_LEDS
namespace now {
#include "led_effects.h"
}
template <typename E, typename S, typename I, typename C> struct side { E e; S s; I in; C c[70]; };
static side<was::KeyEffects, was::fx_settings, was::fx_input, was::fx_rgb> a; static side<now::KeyEffects, now::fx_settings, now::fx_input, now::fx_rgb> b;
template <typename T> void prepare(T &x, int k, int show) { memset(&x.s, 0, sizeof(x.s)); memset(&x.in, 0, sizeof(x.in)); x.s.key_effect = k; x.s.radius = 4; x.s.fade = 655; x.s.idle_show = show; x.s.idle_ms = 3000; x.s.sid = true; x.s.tracker = 0; for (int i = 0; i < 171; i++) x.s.wheel[i] = { (uint8_t)i, (uint8_t)(255 - i), 90 }; for (int i = 0; i < 3; i++) x.s.voice[i] = { 9, 200, 30 }; x.s.main = { 1, 2, 250 }; x.s.head[0] = { 255, 9, 9 }; x.e.clear(); }
template <typename T> void step(T &x, int key, int ms, int env, int pos) { if (key >= 0) x.e.key(key, &x.s); x.in.env[1] = env; x.in.drive[0].on = pos > 0; x.in.drive[0].pos = pos; x.e.advance(ms, &x.in, &x.s); x.e.render(x.c, &x.s); }
int main() { int bad = 0, n = 0;
    const int shows[6] = { 0, 1, 2, 5, 6, 8 };
    for (int k = 0; k < 7; k++) for (int show : shows) { if (k == 1) continue; for (int glow = 0; glow < (k == 4 ? 5 : 1); glow++) { prepare(a, k, show); prepare(b, k == 6 ? now::FX_KEY_OFF : k, show); a.s.glow_type = b.s.glow_type = glow; srand(k); bool on = false; a.e.seed = b.e.seed = 77;
        for (int t = 0; t < 6000; t++) { bool rest = (t / 500) & 1; int r = rand(), key = (!rest && r % 9 == 0) ? (r >> 4) % 256 : (t % 500 == 499) ? 0x55 : -1, ms = 15 + rand() % 5, env = rest ? 0 : (t % 40) * 6; step(a, key, ms, env, 0); step(b, key, ms, env, 0); n++;
            if (a.e.show && !on) { a.e.seed = b.e.seed = 1234 + t; memcpy(&a.e.tetris, &b.e.tetris, sizeof(a.e.tetris)); memcpy(a.e.drop, b.e.drop, sizeof(a.e.drop)); memcpy(a.e.fire, b.e.fire, sizeof(a.e.fire)); memcpy(a.e.flame, b.e.flame, sizeof(a.e.flame)); memcpy(a.e.fuel, b.e.fuel, sizeof(a.e.fuel)); memcpy(a.e.aim, b.e.aim, sizeof(a.e.aim)); a.e.render(a.c, &a.s); b.e.render(b.c, &b.s); } on = a.e.show; bad += memcmp(a.c, b.c, 210) != 0; } } }
    printf("%d frames, %d differ from LED PATCH 11\n", n, bad); return bad != 0; }
