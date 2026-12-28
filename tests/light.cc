// How bright a tapped key's splash gets, in percent of single color at the same setting: peak and 100 ms average, by distance.
#include <stdio.h>
#include "led_effects.h"
int main() {
    static SplashEffect s; uint8_t L[FX_KEYS], O[FX_KEYS]; const int radius = 5, o = 29; // H
    int peak[8] = {0}; double best[8] = {0}; static double hist[8][100];
    s.key(0x1D, radius);
    if (fx_code_led[0x1D] != o) { printf("wrong key\n"); return 1; }
    for (int t = 0; t < 60; t++) {
        if (t == 4) s.key(0x9D, radius); // released after 80 ms
        s.render(L, O); int n[8] = {0};
        for (int i = 0; i < FX_KEYS; i++) { int d = (fx_distance(o, i) + 4) / 8; if (d > radius) continue; if (L[i] > peak[d]) peak[d] = L[i]; hist[d][t] += L[i]; n[d]++; }
        for (int d = 0; d <= radius; d++) { hist[d][t] /= n[d]; double a = 0; for (int k = 0; k < 5 && k <= t; k++) a += hist[d][t - k]; if (a / 5 > best[d]) best[d] = a / 5; }
        s.advance(20);
    }
    for (int d = 0; d <= radius; d++) printf("%d keys away: peak %3d%%  best 100 ms %3.0f%%\n", d, peak[d] * 100 / 255, best[d] * 100 / 255);
}
