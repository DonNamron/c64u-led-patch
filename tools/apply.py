"""Puts the LED changes into a copy of the 1.2.1 source tree (tag c64u-1.2.1-official of jusii/c64u-rebuild).
Usage: apply.py TREE. Every change must match exactly once, or nothing is written."""
import shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
tree = Path(sys.argv[1])
files = {}


def sub(name, old, new):
    text = files.get(name) or (tree / name).read_bytes().decode("latin-1")
    eol = "\r\n" if "\r\n" in text else "\n"
    old, new = old.replace("\n", eol), new.replace("\n", eol)
    if text.count(old) != 1:
        sys.exit(f"{name}: {text.count(old)} matches for:\n{old}")
    files[name] = text.replace(old, new)


H, B = "software/u64/bling_board.h", "software/u64/bling_board.cc"

sub(H, '#include "config.h"\n', '#include "config.h"\n#include "led_effects.h"\n')
sub(H, "#define CFG_LED_AUTOSID       0x0C\n", """#define CFG_LED_AUTOSID       0x0C
#define CFG_LED_RADIUS        0x20
#define CFG_PWL_MODE          0x21
#define CFG_PWL_SOURCE1       0x22
#define CFG_PWL_COLOR1        0x23
#define CFG_PWL_SOURCE2       0x24
#define CFG_PWL_COLOR2        0x25
#define CFG_PWL_C64           0x26
#define CFG_LED_SPLASH_COLORS 0x27
#define CFG_PWL_BRIGHT        0x28
#define CFG_PWL_BLINK         0x29
#define CFG_PWL_BLINK_COLOR   0x2A
#define CFG_FX_KEY            0x2B
// 0x2C was the background in LED PATCH 5
#define CFG_FX_SID            0x2D
#define CFG_FX_TRACKER        0x2E
#define CFG_FX_TRACKER_COLOR  0x2F
#define CFG_FX_TRACKER_STYLE  0x30
#define CFG_FX_IDLE           0x31
#define CFG_FX_IDLE_AFTER     0x32
// 0x33 was the heat map's cooldown up to LED PATCH 8
// 0x34 was LED PATCH 9's glow type, with other choices
#define CFG_FX_PERSIST        0x35
#define CFG_FX_GLOW           0x36
#define CFG_FX_SID_STYLE      0x37
#define CFG_FX_SURFACE        0x38
#define CFG_FX_LAST           CFG_FX_SURFACE
""")
sub(H, "    e_led_programmatic,\n", "    e_led_programmatic,\n    e_led_splash,\n")
sub(H, "    volatile int speed;\n", """    volatile int speed;
    volatile uint8_t radius, splash_rainbow;
    volatile uint8_t fx_key, fx_sid, fx_tracker, fx_tracker_color, fx_sharp, fx_idle, fx_idle_after, fx_glow, fx_persist, fx_sid_style, fx_surface;
    volatile bool fx_changed;
    bool fx_head_lit; // the Drive Tracker's light, always at full brightness
    volatile uint8_t pwl_custom, pwl_source1, pwl_color1, pwl_source2, pwl_color2, pwl_c64, pwl_bright, pwl_blink, pwl_blink_color;
    // The hardware has one brightness for all LEDs. With a custom power LED it is set to the
    // brighter of the two settings, and the colours of the other are scaled down (256 = as is).
    uint8_t  level_max;
    uint16_t key_scale, power_scale, ring_scale;
    bool     shift_lock_lit;
    uint8_t  ring[84*3]; // the colours in the ring before scaling
    // LED 70 70 in the shifting patterns: the ring position it reads while held,
    // and the map entry the pattern itself gave it
    volatile uint8_t power_pos, led70_entry;
    volatile bool power_mapped;
""")
sub(H, "    void ConfigurePattern(void);\n", """    void ConfigurePattern(void);
    RGB  FxColor(int color);
    void FillFxSettings(struct fx_settings *s);
    RGB  PowerLedColor(void);
    void WritePowerLed(int at);
    void MapPowerLed(uint8_t pos);
    void HoldPowerLed(void);
    RGB  PowerLedOut(void);
    void UpdateLevels(void);
""")

sub(B, '#include "u64_config.h"\n', '#include "u64_config.h"\n#include "c1541.h"\n')
sub(B, '"Default", "Programmatic" };', '"Default", "Programmatic", "Splash" };')
sub(B, "static const uint8_t tint_factors[]", """static const char *splash_colors[] = { "Single", "Rainbow" };
static const char *fx_keys[] = { "Splash (R)", "Supernova (R)", "Water (R)", "Lightning (R)", "Phosphor (R)", "Typing Speed (R)",
                                 "Ink (R)", "Color Wave (R)", "Squeeze (R)",
                                 "Matrix Rain", "Falling Blocks", "Fireflies", "Pong", "Snake", "Off" }; // (R): responds to the keys
static const char *fx_sids[] = { "Off", "RGB", "Neon", "Fire", "Ice", "Main Color" };
static const char *fx_sid_styles[] = { "Splashes", "Stage Lights", "Music Ink" };
static const char *fx_surfaces[] = { "Main Color", "Gold", "Copper", "Steel", "Titanium", "Oil Slick" };
static const char *fx_glows[] = { "Main Color", "Thermal", "Plasma", "Spectrum", "Radar" };
static const char *fx_persists[] = { "1/2 Second", "1 Second", "2 Seconds", "4 Seconds", "8 Seconds" };
static const char *fx_styles[] = { "Smooth", "Sharp" };
static const char *fx_idles[] = { "Off", "Matrix Rain", "Fire", "Snake", "Falling Blocks", "Lightning Storm",
                                  "Raindrops", "Pong", "Fireflies" };
static const char *fx_idle_times[] = { "10 Seconds", "30 Seconds", "1 Minute", "2 Minutes", "5 Minutes", "10 Minutes" };
static const char *pwl_blinks[] = { "Off", "Drive A", "Drive B", "Drive A + B" };
// the firmware's colours and one more
static const char *pwl_blink_colors[] = { "Red", "Scarlet", "Orange", "Amber", "Yellow", "Lemon-Lime", "Chartreuse",
                                          "Lime", "Green", "Jade", "Spring Green", "Aquamarine", "Cyan", "Deep Sky Blue",
                                          "Azure", "Royal Blue", "Blue", "Indigo", "Violet", "Purple", "Magenta",
                                          "Fuchsia", "Rose", "Cerise", "White", "Black (Off)" };
static const char *pwl_modes[] = { "Normal", "Custom" };
// The power LED header's options without the two for the IRQ line; order as in led_effects.h
static const char *pwl_sources[] = { "On", "Off", "Drive A Pwr", "DrvAPwr + DrvBPwr", "Drive A Act", "DrvAAct + DrvBAct",
                                     "DrvAPwr ^ DrvAAct", "USB Activity", "Any Activity", "!(DrvAAct)", "!(DrvAAct+DrvBAct)",
                                     "!(USB Act)", "!(Any Act)", "Drive B Act" };

// Set where the firmware tells the FPGA that USB or the printer is busy
extern volatile uint8_t led_usb_busy, led_usb_seen, led_printer_busy, led_printer_seen;

static const uint8_t tint_factors[]""")
sub(B, "modes,        0,  6,  5  },", "modes,        0,  7,  5  },")
sub(B, "    { CFG_TYPE_END,", """    { CFG_LED_RADIUS,           CFG_TYPE_VALUE, "Splash Radius",                "%d", NULL, FX_RADIUS_MIN, FX_RADIUS_MAX, 4 },
    { CFG_LED_SPLASH_COLORS,    CFG_TYPE_ENUM,  "Splash Colors",                "%s", splash_colors, 0, 1,  0  },
    { CFG_FX_KEY,               CFG_TYPE_ENUM,  "Splash Key Effect",            "%s", fx_keys,      0, 14,  0  },
    { CFG_FX_SURFACE,           CFG_TYPE_ENUM,  "Splash Surface",               "%s", fx_surfaces,  0,  5,  0  },
    { CFG_FX_GLOW,              CFG_TYPE_ENUM,  "Splash Glow Type",             "%s", fx_glows,     0,  4,  4  },
    { CFG_FX_PERSIST,           CFG_TYPE_ENUM,  "Splash Persistence",           "%s", fx_persists,  0,  4,  2  },
    { CFG_FX_SID,               CFG_TYPE_ENUM,  "Splash SID Notes",             "%s", fx_sids,      0,  5,  0  },
    { CFG_FX_SID_STYLE,         CFG_TYPE_ENUM,  "Splash SID Style",             "%s", fx_sid_styles, 0, 2,  0  },
    { CFG_FX_TRACKER,           CFG_TYPE_ENUM,  "Splash Drive Tracker",         "%s", pwl_blinks,   0,  3,  0  },
    { CFG_FX_TRACKER_COLOR,     CFG_TYPE_ENUM,  "Splash Tracker Color",         "%s", fixed_colors, 0, 24, 24  },
    { CFG_FX_TRACKER_STYLE,     CFG_TYPE_ENUM,  "Splash Tracker Style",         "%s", fx_styles,    0,  1,  0  },
    { CFG_FX_IDLE,              CFG_TYPE_ENUM,  "Splash Idle Show",             "%s", fx_idles,     0,  8,  0  },
    { CFG_FX_IDLE_AFTER,        CFG_TYPE_ENUM,  "Splash Idle Time",             "%s", fx_idle_times, 0, 5,  2  },
    { CFG_PWL_MODE,             CFG_TYPE_ENUM,  "Power LED Mode",               "%s", pwl_modes,    0,  1,  0  },
    { CFG_PWL_SOURCE1,          CFG_TYPE_ENUM,  "Power LED Output 1",           "%s", pwl_sources,  0, 13,  0  },
    { CFG_PWL_COLOR1,           CFG_TYPE_ENUM,  "Power LED Color 1",            "%s", fixed_colors, 0, 24,  8  },
    { CFG_PWL_SOURCE2,          CFG_TYPE_ENUM,  "Power LED Output 2",           "%s", pwl_sources,  0, 13,  4  },
    { CFG_PWL_COLOR2,           CFG_TYPE_ENUM,  "Power LED Color 2",            "%s", fixed_colors, 0, 24,  0  },
    { CFG_PWL_BRIGHT,           CFG_TYPE_VALUE, "Power LED Brightness",         "%d", NULL,         0, 31, 31  },
    { CFG_PWL_BLINK,            CFG_TYPE_ENUM,  "Power LED Track Blink",        "%s", pwl_blinks,   0,  3,  0  },
    { CFG_PWL_BLINK_COLOR,      CFG_TYPE_ENUM,  "Power LED Track Blink Color",  "%s", pwl_blink_colors, 0, 25, 24  },
    { CFG_PWL_C64,              CFG_TYPE_ENUM,  "Power LED C64 Override",       "%s", en_dis,       0,  1,  0  },
    { CFG_TYPE_END,""")
sub(B, "    speed = 10;\n", """    speed = 10;
    radius = 4;
    splash_rainbow = 0;
    fx_key = fx_sid = fx_sid_style = fx_surface = fx_tracker = fx_sharp = fx_idle = 0;
    fx_tracker_color = 24;
    fx_idle_after = 2;
    fx_glow = FX_GLOW_RADAR;
    fx_persist = 2;
    fx_changed = true;
    fx_head_lit = false;
    pwl_custom = 0;
    pwl_c64 = 0;
    pwl_bright = 31;
    pwl_blink = 0;
    level_max = 0;
    shift_lock_lit = false;
    key_scale = power_scale = ring_scale = 256;
    memset(ring, 0, sizeof(ring));
    power_pos = 0;
    led70_entry = 3;
    power_mapped = false;
""")
sub(B, "    cfg->set_change_hook(CFG_LED_SIDSELECT,   BlingBoard :: hot_effectuate);\n",
    "    cfg->set_change_hook(CFG_LED_SIDSELECT,   BlingBoard :: hot_effectuate);\n"
    "    for (uint8_t id = CFG_LED_RADIUS; id <= CFG_FX_LAST; id++) {\n"
    "        if (id != 0x2C) cfg->set_change_hook(id, BlingBoard :: hot_effectuate);\n    }\n")
# what each pattern leaves in the map for LED 70
sub(B, """        LEDSTRIP_DATA[i] = (uint8_t)i;
    }
    LEDSTRIP_MAP_ENABLE = 0;
""", """        LEDSTRIP_DATA[i] = (uint8_t)i;
    }
    LEDSTRIP_MAP_ENABLE = 0;
    led70_entry = 70*3;
""")
sub(B, """    LEDSTRIP_DATA[j++] = 5;

    LEDSTRIP_MAP_ENABLE = 0;
""", """    LEDSTRIP_DATA[j++] = 5;

    LEDSTRIP_MAP_ENABLE = 0;
    led70_entry = 3;
""")
sub(B, """    LEDSTRIP_MAP_ENABLE = 0;
}

void BlingBoard :: MapCircular1(void)
""", """    LEDSTRIP_MAP_ENABLE = 0;
    led70_entry = 3*8;
}

void BlingBoard :: MapCircular1(void)
""")
sub(B, """    LEDSTRIP_MAP_ENABLE = 0;
}

void BlingBoard :: ShiftInColor(RGB &fixed)
""", """    LEDSTRIP_MAP_ENABLE = 0;
    led70_entry = 70*3;
}

void BlingBoard :: ShiftInColor(RGB &fixed)
""")
# colours in the ring are kept unscaled as well
sub(B, """    LEDSTRIP_DATA[offset+0] = fixed.g;
    LEDSTRIP_DATA[offset+1] = fixed.r;
    LEDSTRIP_DATA[offset+2] = fixed.b;
""", """    ring[offset+0] = fixed.g;
    ring[offset+1] = fixed.r;
    ring[offset+2] = fixed.b;
    LEDSTRIP_DATA[offset+0] = (fixed.g * ring_scale) >> 8;
    LEDSTRIP_DATA[offset+1] = (fixed.r * ring_scale) >> 8;
    LEDSTRIP_DATA[offset+2] = (fixed.b * ring_scale) >> 8;
""")
sub(B, """    for(int i=0;i<84*3;i++) {
        LEDSTRIP_DATA[i] = 0;
    }
""", """    for(int i=0;i<84*3;i++) {
        LEDSTRIP_DATA[i] = 0;
    }
    memset(ring, 0, sizeof(ring));
""")
sub(B, "// After tint/brightness:\n", """// f = 256 leaves the colour as it is
static inline RGB scale_rgb(RGB c, uint32_t f)
{
    uint32_t r = (c.r * f) >> 8, g = (c.g * f) >> 8, b = (c.b * f) >> 8;
    RGB o;
    o.r = (r > 255) ? 255 : r;
    o.g = (g > 255) ? 255 : g;
    o.b = (b > 255) ? 255 : b;
    return o;
}

// After tint/brightness:
""")
# the light show at power-on ends dark for Splash, as for Off
sub(B, "    case e_led_sid: // sid music\n        target", "    case e_led_sid: // sid music\n    case e_led_splash:\n        target")
sub(B, "    if ((mode == e_led_off) || (mode == e_led_fixed) || (mode == e_led_sid)) {",
    "    if ((mode == e_led_off) || (mode == e_led_fixed) || (mode == e_led_sid) || (mode == e_led_splash)) {")
# main loop
sub(B, "                    SHIFTLOCK_RED   = 0xC0;\n", "                    shift_lock_lit = true;\n                    SHIFTLOCK_RED   = 0xC0;\n")
sub(B, "                    SHIFTLOCK_RED   = 0x00;\n", "                    shift_lock_lit = false;\n                    SHIFTLOCK_RED   = 0x00;\n")
sub(B, "    static uint8_t backup[252];\n    uint8_t key;\n", """    static uint8_t backup[252];
    static KeyEffects effects;
    static struct fx_settings fx;
    static struct fx_rgb lights[FX_KEYS];
    led_mode_t last_mode = e_led_off;
    bool last_custom = false;
    TickType_t splash_time = 0;
    uint8_t key;
""")
sub(B, "    BLING_RX_IRQEN = 1;\n\n    while(1) {\n        if (xQueueReceive(key_queue, &key, speed) == pdTRUE) {\n",
    """    BLING_RX_IRQEN = 1;

    // The Starlight light show ends with a SHIFT LOCK code nobody pressed
    bool boot_key = (model == 1);

    while(1) {
        int wait = speed;
        if (mode == e_led_splash) {
            wait = 4; // 20 ms a frame
        } else if (pwl_custom && ((mode == e_led_off) || (mode == e_led_fixed))) {
            wait = 4;
        } else if (pwl_custom && (mode == e_led_programmatic)) {
            wait = pwl_c64 ? 8 : 1;
        }
        if (xQueueReceive(key_queue, &key, wait) == pdTRUE) {
            if (boot_key && (key == BBKEY_SHIFT_LOCK)) {
                boot_key = false;
            } else if ((mode == e_led_splash) && (last_mode == e_led_splash)) {
                effects.key(key, &fx);
            }
""")
sub(B, "        v_total = v1 + v2 + v3;\n\n        switch (mode) {\n", """        v_total = v1 + v2 + v3;

        if ((mode == e_led_splash) && (last_mode != e_led_splash)) {
            effects.clear();
            fx_changed = true;
            splash_time = xTaskGetTickCount();
        }
        bool entered = (last_mode != mode);
        last_mode = mode;
        entered |= pwl_custom && !last_custom;
        last_custom = pwl_custom;
        UpdateLevels();

        switch (mode) {
""")
POWER3 = "            LEDSTRIP_DATA[3] = 0xff;\n            LEDSTRIP_DATA[4] = 0;\n            LEDSTRIP_DATA[5] = 0;\n\n"
sub(B, POWER3 + "            LEDSTRIP_INTENSITY = 0;\n",
    "            WritePowerLed(3);\n\n"
    "            // keys dark; a custom power LED stays lit\n"
    "            LEDSTRIP_INTENSITY = pwl_custom ? level_max << 2 : 0;\n")
sub(B, POWER3 + "            LEDSTRIP_INTENSITY = intensity << 2;\n",
    "            WritePowerLed(3);\n\n            LEDSTRIP_INTENSITY = level_max << 2;\n")
sub(B, "            LEDSTRIP_DATA[0] = fixed.g;\n", "            fixed = scale_rgb(fixed, key_scale);\n            LEDSTRIP_DATA[0] = fixed.g;\n")
sub(B, "            fixed = { v1, v2, v3 };\n            ShiftInColor(fixed);\n",
    "            fixed = { v1, v2, v3 };\n            ShiftInColor(fixed);\n            HoldPowerLed();\n")
sub(B, "            HoldPowerLed();\n            LEDSTRIP_INTENSITY = intensity << 2;\n", "            HoldPowerLed();\n            LEDSTRIP_INTENSITY = level_max << 2;\n")
sub(B, "            ShiftInColor(fixed);\n            LEDSTRIP_INTENSITY = intensity << 2;\n            LEDSTRIP_START = 0;\n            if (autosid",
    "            ShiftInColor(fixed);\n            HoldPowerLed();\n            LEDSTRIP_INTENSITY = level_max << 2;\n            LEDSTRIP_START = 0;\n            if (autosid")
sub(B, "                LEDSTRIP_DATA[rnd*3+2] = 0xFF;\n\n            }\n",
    "                LEDSTRIP_DATA[rnd*3+2] = 0xFF;\n\n            }\n            HoldPowerLed();\n")
sub(B, "        case e_led_programmatic:\n            break;\n", """        case e_led_programmatic:
            // The C64 writes the lights itself. A custom power LED is written again and again,
            // so what a program puts there is gone within 5 ms; or, when the C64 may override
            // it, only when its colour changes.
            if (pwl_custom) {
                static RGB shown;
                RGB c = PowerLedOut();
                if (entered) {
                    LEDSTRIP_INTENSITY = intensity << 2;
                    LEDSTRIP_FROM = 0; // the show at power-on leaves the ring turned
                }
                if (entered || !pwl_c64 || (c.r != shown.r) || (c.g != shown.g) || (c.b != shown.b)) {
                    WritePowerLed(3*FX_POWER_LED);
                    LEDSTRIP_START = 0;
                    shown = c;
                }
            }
            break;

        case e_led_splash: { // pressed keys light up and send out a wave
            TickType_t now = xTaskGetTickCount();
            if (fx_changed) {
                fx_changed = false;
                FillFxSettings(&fx);
            }
            struct fx_input in = { { v1, v2, v3, C64_VOICE_ADSR((sidsel ^ 4) * 4 + 0), C64_VOICE_ADSR((sidsel ^ 4) * 4 + 1),
                                    C64_VOICE_ADSR((sidsel ^ 4) * 4 + 2) }, { { false, 0, 0, 0 }, { false, 0, 0, 0 } } };
            C1541 *drives[2] = { c1541_A, c1541_B };
            for (int i = 0; i < 2; i++) {
                if (fx.tracker && drives[i] && (drives[i]->get_led_status() == 3)) {
                    in.drive[i].on   = true;
                    in.drive[i].type = (uint8_t)drives[i]->get_drive_type();
                    in.drive[i].pos  = drives[i]->get_led_track();
                    in.drive[i].side = drives[i]->get_led_side();
                }
            }
            effects.advance((now - splash_time) * portTICK_PERIOD_MS, &in, &fx);
            splash_time = now;
            effects.render(lights, &fx, key_scale);
            fx_head_lit = effects.head_lit();
            for (int i = 0; i < FX_KEYS; i++) {
                LEDSTRIP_DATA[3*i+0] = lights[i].g;
                LEDSTRIP_DATA[3*i+1] = lights[i].r;
                LEDSTRIP_DATA[3*i+2] = lights[i].b;
            }
            WritePowerLed(3*FX_POWER_LED);
            LEDSTRIP_INTENSITY = level_max << 2;
            LEDSTRIP_FROM = 0x00;
            LEDSTRIP_START = 0;
            if (autosid && !fx_sid && (v_total > 0)) { // SID Notes shows the music itself
                sid_timeout = SID_TIMEOUT_VALUE;
                ConfigurePattern();
                mode = e_led_sid;
            }
            break; }
""")
# patterns: a place in the ring for a custom power LED (from prkl_ultimate 1.2.1s2p23, GPL-3.0)
sub(B, "void BlingBoard :: ConfigurePattern(void)\n{\n    switch(pattern) {\n", """void BlingBoard :: ConfigurePattern(void)
{
    // Ring position for a custom power LED. The patterns other than the smooth circle read
    // positions 0 to 50 only, so 204 to 212 are free; the smooth circle reads all of them
    // and gives 210 to LED 70 itself.
    uint8_t power_at = 207;
    switch(pattern) {
""")
sub(B, "                MapCircular2();\n                speed = 5;\n", "                MapCircular2();\n                speed = 5;\n                power_at = 210;\n")
sub(B, "            MapDirect();\n            speed = 5;\n            break;\n    }\n", """            MapDirect();
            speed = 5;
            power_at = 210;
            break;
    }
    if (pwl_custom) {
        MapPowerLed(power_at);
    } else if (power_mapped) {
        MapPowerLed(led70_entry); // the entry the pattern left, as without the setting
        power_mapped = false;
    }
""")
sub(B, "void BlingBoard :: effectuate_settings(void)\n{\n", """RGB BlingBoard :: FxColor(int color)
{
    RGB c = { 255, 255, 255 };
    if (color != 24) {
        c = hue_index_to_rgb(color, 24);
    }
    return c;
}

// Everything the Splash mode needs, from the settings
void BlingBoard :: FillFxSettings(struct fx_settings *s)
{
    static const uint8_t voices[4][3] = { { 0, 8, 16 }, { 21, 12, 6 }, { 0, 2, 4 }, { 16, 13, 24 } }; // RGB, Neon, Fire, Ice
    static const uint8_t second[4][3] = { { 20, 4, 12 }, { 18, 9, 3 }, { 23, 1, 3 }, { 14, 11, 18 } }; // the second SID
    // surfaces from shadow to highlight, with the hue that stands for them and that of single coloured ink
    static const struct { uint16_t hue, ink; struct fx_rgb c[5]; } metals[5] = {
        { 100, 500, { { 14, 2,  0 }, { 34, 11,  0 }, { 88, 42,   0 }, { 170, 100,   8 }, { 255, 220, 120 } } }, // Gold
        {  45, 390, { { 14, 1,  0 }, { 34,  6,  0 }, { 90, 22,   2 }, { 175,  60,  15 }, { 255, 185, 130 } } }, // Copper
        { 480,  70, { {  2, 3, 12 }, { 10, 16, 34 }, { 45, 58,  88 }, { 120, 140, 175 }, { 255, 255, 255 } } }, // Steel
        { 490, 110, { { 40, 0, 50 }, { 70,  0, 110 }, { 10, 40, 140 }, {   0, 150, 140 }, { 255, 190,  70 } } }, // Titanium
        { 330, 700, { { 60, 0, 60 }, { 30,  0, 120 }, {  0, 80,  80 }, { 110, 130,   0 }, { 255,  70, 140 } } }, // Oil Slick
    };
    static const uint8_t seconds[6] = { 1, 3, 6, 12, 30, 60 }; // tens of them
    static const uint16_t fades[5] = { 2621, 1311, 655, 328, 164 }; // dark after 0.5, 1, 2, 4, 8 seconds

    s->key_effect = fx_key;
    s->radius     = radius;
    s->sid        = (fx_sid != 0);
    s->sid_style  = fx_sid_style;
    s->rainbow    = (splash_rainbow != 0);
    s->tracker    = fx_tracker;
    s->sharp      = (fx_sharp != 0);
    s->idle_show  = fx_idle;
    s->glow_type  = fx_glow;
    s->fade       = fades[fx_persist];
    RGB m = tint_with_white(FxColor(hue), tint_factors[tint]);
    s->main       = { m.r, m.g, m.b };
    s->idle_ms    = seconds[fx_idle_after] * 10000;
    for (int i = 0; i < 171; i++) {
        RGB c;
        if (splash_rainbow) {
            // from the chosen colour at the key nearly once around the wheel (640 of 768) to
            // the edge; white starts at red
            int h = ((hue == 24) ? 0 : hue * 32) + ((i * 241) >> 6);
            c = hue_index_to_rgb((h >= 768) ? h - 768 : h, 768);
        } else {
            c = FxColor(hue);
        }
        c = tint_with_white(c, tint_factors[tint]);
        s->wheel[i] = { c.r, c.g, c.b };
    }
    for (int v = 0; v < 3; v++) {
        RGB c = FxColor(((fx_sid >= 1) && (fx_sid <= 4)) ? voices[fx_sid - 1][v] : hue);
        c = tint_with_white(c, tint_factors[tint]);
        s->voice[v] = { c.r, c.g, c.b };
    }
    for (int v = 3; v < 6; v++) {
        RGB c = tint_with_white(FxColor(((fx_sid >= 1) && (fx_sid <= 4)) ? second[fx_sid - 1][v - 3] : hue), tint_factors[tint]);
        s->voice[v] = { c.r, c.g, c.b };
    }
    int metal = (fx_surface >= 1) && (fx_surface <= 5) ? fx_surface - 1 : (hue == 24) ? 2 : -1; // white is steel
    if (metal >= 0) {
        s->hue     = metals[metal].hue;
        s->ink_hue = metals[metal].ink;
        for (int i = 0; i < 5; i++) s->metal[i] = metals[metal].c[i];
    } else {
        s->hue     = hue * 32;
        s->ink_hue = ((hue < 12) ? hue + 12 : hue - 12) * 32;
        for (int i = 0; i < 5; i++) {
            struct fx_rgb m = fx_metal(s->hue, (i == 4) ? 255 : i * 64);
            // the tint goes by brightness, or the shadows would turn grey
            int most = (m.r > m.g) ? m.r : m.g, t = tint_factors[tint];
            if (m.b > most) most = m.b;
            struct fx_rgb w = { (uint8_t)most, (uint8_t)most, (uint8_t)most };
            s->metal[i] = fx_mix(m, w, t);
        }
    }
    // Music Ink: the scheme's colours, for Main Color three away from that of the surface
    for (int v = 0; v < 6; v++) {
        int h = ((fx_sid >= 1) && (fx_sid <= 4)) ? ((v < 3) ? voices[fx_sid - 1][v] : second[fx_sid - 1][v - 3]) : -1;
        if (h == 24) h = 11; // Ice's white
        h = (h >= 0) ? h * 32 : s->hue + 192 + 64 * v;
        s->sid_hue[v] = (h >= 768) ? h - 768 : h;
    }
    // drive B in the opposite colour; blue goes with white
    RGB a = FxColor(fx_tracker_color);
    RGB b = FxColor((fx_tracker_color == 24) ? 16 : (fx_tracker_color < 12) ? fx_tracker_color + 12 : fx_tracker_color - 12);
    s->head[0] = { a.r, a.g, a.b };
    s->head[1] = { b.r, b.g, b.b };
}

// The colour of the power LED now. Output 2 covers output 1 while it is lit.
RGB BlingBoard :: PowerLedColor(void)
{
    static TickType_t usb_time, printer_time;
    static bool usb_on, printer_on;
    const TickType_t stretch = 50 / portTICK_PERIOD_MS; // as the header does

    TickType_t now = xTaskGetTickCount();
    if (led_usb_busy || led_usb_seen) {
        led_usb_seen = 0;
        usb_time = now;
        usb_on = true;
    } else if ((now - usb_time) >= stretch) {
        usb_on = false;
    }
    if (led_printer_busy || led_printer_seen) {
        led_printer_seen = 0;
        printer_time = now;
        printer_on = true;
    } else if ((now - printer_time) >= stretch) {
        printer_on = false;
    }

    RGB c = { 0, 255, 0 }; // the green it always had
    if (pwl_custom) {
        uint8_t a = c1541_A ? c1541_A->get_led_status() : 0;
        uint8_t b = c1541_B ? c1541_B->get_led_status() : 0;
        struct pwl_state s = { (a & 1) != 0, (b & 1) != 0, (a & 2) != 0, (b & 2) != 0, usb_on, usb_on || printer_on };
        int color = -1;
        if (pwl_lit(pwl_source2, &s)) {
            color = pwl_color2;
        } else if (pwl_lit(pwl_source1, &s)) {
            color = pwl_color1;
        }
        // each step of the head shows for 120 ms, so a long seek stays lit
        static uint8_t last_track[2] = { 0xFF, 0xFF };
        static TickType_t step_time;
        static bool stepped;
        C1541 *drives[2] = { c1541_A, c1541_B };
        for (int i = 0; i < 2; i++) {
            uint8_t track = (drives[i] && drives[i]->get_drive_power()) ? drives[i]->get_led_track() : 0xFF;
            if ((track != last_track[i]) && (track != 0xFF) && (last_track[i] != 0xFF) && (pwl_blink & (1 << i)) &&
                    (((i ? b : a) & 2) != 0)) { // motor on: not when the drive is reset
                stepped = true;
                step_time = now;
            }
            last_track[i] = track;
        }
        if (stepped && ((now - step_time) >= (120 / portTICK_PERIOD_MS))) {
            stepped = false;
        }
        if (stepped) {
            color = pwl_blink_color;
        }
        if ((color < 0) || (color == 25)) { // 25: Track Blink's Black
            c = { 0, 0, 0 };
        } else if (color == 24) {
            c = { 255, 255, 255 };
        } else {
            c = hue_index_to_rgb(color, 24);
        }
    }
    return c;
}

// ... at its own brightness
RGB BlingBoard :: PowerLedOut(void)
{
    RGB c = PowerLedColor();
    if (!pwl_custom) {
        return c;
    }
    if (mode == e_led_rsparkle) { // the hardware is at full
        return scale_rgb(c, pwl_bright << 3);
    }
    if (mode == e_led_programmatic) { // the hardware is at the keyboard's brightness or the C64's
        return scale_rgb(c, intensity ? (pwl_bright << 8) / intensity : 0);
    }
    return scale_rgb(c, power_scale);
}

void BlingBoard :: UpdateLevels(void)
{
    uint8_t keys = intensity, power = pwl_custom ? pwl_bright : keys;
    uint8_t top = (power > keys) ? power : keys;
    if (fx_head_lit && (mode == e_led_splash)) {
        top = 31;
    }
    level_max = top;
    key_scale   = top ? (keys << 8) / top : 256;
    power_scale = top ? (power << 8) / top : 256;

    // the SHIFT LOCK light keeps the brightness it has without a custom power LED
    static uint16_t lock_scale = 256;
    static bool lock_on = false;
    uint16_t lock = 256;
    if (pwl_custom && (mode == e_led_off)) {
        lock = 0;
    } else if ((mode != e_led_rsparkle) && (mode != e_led_programmatic)) {
        lock = key_scale;
    }
    if ((lock != lock_scale) || ((lock != 256) && (lock_on != shift_lock_lit))) {
        lock_scale = lock;
        SHIFTLOCK_RED   = shift_lock_lit ? (0xC0 * lock) >> 8 : 0;
        SHIFTLOCK_GREEN = shift_lock_lit ? (0xA0 * lock) >> 8 : 0;
        SHIFTLOCK_BLUE  = 0;
    }
    lock_on = shift_lock_lit;

    if (mode == e_led_rsparkle) {
        ring_scale = 256; // scales its colours itself
    } else if (((mode == e_led_sid) || (mode == e_led_rainbow)) && (ring_scale != key_scale)) {
        ring_scale = key_scale; // the colours that are already in the ring as well
        for (int i = 0; i < 3*NUM_BLINGLEDS; i++) {
            LEDSTRIP_DATA[i] = (ring[i] * ring_scale) >> 8;
        }
    }
}

void BlingBoard :: WritePowerLed(int at)
{
    RGB c = PowerLedOut();
    LEDSTRIP_DATA[at+0] = c.g;
    LEDSTRIP_DATA[at+1] = c.r;
    LEDSTRIP_DATA[at+2] = c.b;
}

// MapPowerLed and HoldPowerLed are from prkl_ultimate 1.2.1s2p23 (GPL-3.0)
void BlingBoard :: MapPowerLed(uint8_t pos)
{
    LEDSTRIP_MAP_ENABLE = 1;
    LEDSTRIP_DATA[70*3+0] = pos+0;
    LEDSTRIP_DATA[70*3+1] = pos+1;
    LEDSTRIP_DATA[70*3+2] = pos+2;
    LEDSTRIP_MAP_ENABLE = 0;
    power_pos = pos;
    power_mapped = true;
}

// Call before LEDSTRIP_START. Every map entry is read relative to the ring start, so the
// colour is written again at LED 70's position on each step. At 207 the position the
// next step moves it to (204) is written too, so the LED never reads a pattern colour.
void BlingBoard :: HoldPowerLed(void)
{
    if (!power_mapped || !pwl_custom) {
        return;
    }
    RGB c = PowerLedOut();
    int from = (offset == 3*70) ? 0 : offset + 3; // the start ShiftInColor() just set
    for (int pos = power_pos; pos >= ((power_pos == 207) ? 204 : power_pos); pos -= 3) {
        int slot = from + pos;
        if (slot >= 3*NUM_BLINGLEDS) {
            slot -= 3*NUM_BLINGLEDS;
        }
        LEDSTRIP_DATA[slot+0] = c.g;
        LEDSTRIP_DATA[slot+1] = c.r;
        LEDSTRIP_DATA[slot+2] = c.b;
    }
}

void BlingBoard :: effectuate_settings(void)
{
    radius      = cfg->get_value(CFG_LED_RADIUS);
    splash_rainbow = cfg->get_value(CFG_LED_SPLASH_COLORS);
    fx_key        = cfg->get_value(CFG_FX_KEY);
    fx_sid        = cfg->get_value(CFG_FX_SID);
    fx_sid_style  = cfg->get_value(CFG_FX_SID_STYLE);
    fx_surface    = cfg->get_value(CFG_FX_SURFACE);
    fx_tracker    = cfg->get_value(CFG_FX_TRACKER);
    fx_tracker_color = cfg->get_value(CFG_FX_TRACKER_COLOR);
    fx_sharp      = cfg->get_value(CFG_FX_TRACKER_STYLE);
    fx_idle       = cfg->get_value(CFG_FX_IDLE);
    fx_idle_after = cfg->get_value(CFG_FX_IDLE_AFTER);
    fx_glow       = cfg->get_value(CFG_FX_GLOW);
    fx_persist    = cfg->get_value(CFG_FX_PERSIST);
    pwl_custom  = cfg->get_value(CFG_PWL_MODE);
    pwl_source1 = cfg->get_value(CFG_PWL_SOURCE1);
    pwl_color1  = cfg->get_value(CFG_PWL_COLOR1);
    pwl_source2 = cfg->get_value(CFG_PWL_SOURCE2);
    pwl_color2  = cfg->get_value(CFG_PWL_COLOR2);
    pwl_c64     = cfg->get_value(CFG_PWL_C64);
    pwl_bright  = cfg->get_value(CFG_PWL_BRIGHT);
    pwl_blink   = cfg->get_value(CFG_PWL_BLINK);
    pwl_blink_color = cfg->get_value(CFG_PWL_BLINK_COLOR);
""")
sub(B, "            C64_VIC_SPLIT = 1; // allow range D200-D2FF to control the LEDs\n            MapDirect();\n            break;\n",
    "            C64_VIC_SPLIT = 1; // allow range D200-D2FF to control the LEDs\n            MapDirect();\n            break;\n"
    "        case e_led_splash:\n            MapDirect();\n            break;\n")
sub(B, "    autosid   = cfg->get_value(CFG_LED_AUTOSID);\n\n    if(mode", "    autosid   = cfg->get_value(CFG_LED_AUTOSID);\n    fx_changed = true;\n\n    if(mode")
sub(B, "void BlingBoard :: update_menu()\n{\n", """void BlingBoard :: update_menu()
{
    int led_mode = cfg->get_value(CFG_LED_MODE);
    bool custom = cfg->get_value(CFG_PWL_MODE);
    bool splash = (led_mode == e_led_splash);
    int key_effect = cfg->get_value(CFG_FX_KEY), sid = cfg->get_value(CFG_FX_SID), idle = cfg->get_value(CFG_FX_IDLE);
    bool glows = (key_effect == FX_KEY_PHOSPHOR);
    int sid_style = sid ? cfg->get_value(CFG_FX_SID_STYLE) : -1;
    bool lit = ((key_effect >= FX_KEY_INK) && (key_effect <= FX_KEY_SQUEEZE)) || (sid_style == FX_SID_INK);
    cfg->find_item(CFG_FX_SURFACE)->setEnabled(splash && lit);
    cfg->find_item(CFG_FX_KEY)->setEnabled(splash);
    cfg->find_item(CFG_LED_RADIUS)->setEnabled(splash && ((key_effect < FX_KEY_MATRIX) || (sid_style == FX_SID_SPLASHES) || (sid_style == FX_SID_INK) || (idle == FX_IDLE_STORM) || (idle == FX_IDLE_RAIN)));
    cfg->find_item(CFG_LED_SPLASH_COLORS)->setEnabled(splash && ((key_effect <= FX_KEY_LIGHTNING) || (key_effect == FX_KEY_INK)));
    cfg->find_item(CFG_FX_GLOW)->setEnabled(splash && glows);
    cfg->find_item(CFG_FX_PERSIST)->setEnabled(splash && (glows || (key_effect == FX_KEY_INK) || (sid_style == FX_SID_INK)));
    cfg->find_item(CFG_FX_SID)->setEnabled(splash);
    cfg->find_item(CFG_FX_SID_STYLE)->setEnabled(splash && sid);
    cfg->find_item(CFG_FX_TRACKER)->setEnabled(splash);
    cfg->find_item(CFG_FX_TRACKER_COLOR)->setEnabled(splash && cfg->get_value(CFG_FX_TRACKER));
    cfg->find_item(CFG_FX_TRACKER_STYLE)->setEnabled(splash && cfg->get_value(CFG_FX_TRACKER));
    cfg->find_item(CFG_FX_IDLE)->setEnabled(splash);
    cfg->find_item(CFG_FX_IDLE_AFTER)->setEnabled(splash && cfg->get_value(CFG_FX_IDLE));
    cfg->find_item(CFG_LED_AUTOSID)->setEnabled(!(splash && sid)); // SID Notes shows the music itself
    cfg->find_item(CFG_PWL_BRIGHT)->setEnabled(custom);
    cfg->find_item(CFG_PWL_BLINK)->setEnabled(custom);
    cfg->find_item(CFG_PWL_BLINK_COLOR)->setEnabled(custom && cfg->get_value(CFG_PWL_BLINK));
    cfg->find_item(CFG_PWL_C64)->setEnabled(custom && (led_mode == e_led_programmatic));
    for (uint8_t id = CFG_PWL_SOURCE1; id <= CFG_PWL_COLOR2; id++) {
        cfg->find_item(id)->setEnabled(custom);
    }
""")
sub(B, """    case e_led_programmatic:
        cfg->find_item(CFG_LED_PATTERN)->setEnabled(false);
        cfg->find_item(CFG_LED_INTENSITY)->setEnabled(false);
""", """    case e_led_programmatic:
        cfg->find_item(CFG_LED_PATTERN)->setEnabled(false);
        cfg->find_item(CFG_LED_INTENSITY)->setEnabled(false);
""")
sub(B, "    case e_led_fixed: // fixed color\n        cfg->find_item(CFG_LED_PATTERN)",
    "    case e_led_splash:\n    case e_led_fixed: // fixed color\n        cfg->find_item(CFG_LED_PATTERN)")
sub(B, """    grp->append(cfg->find_item(CFG_LED_FIXED_TINT)->set_item_altname("Tint"));
""", """    grp->append(cfg->find_item(CFG_LED_FIXED_TINT)->set_item_altname("Tint"));
    grp->append(ConfigItem::separator());
    grp->append(ConfigItem::heading("Splash Mode"));
    grp->append(cfg->find_item(CFG_FX_KEY)->set_item_altname("Key Effect"));
    grp->append(cfg->find_item(CFG_LED_RADIUS)->set_item_altname("Effect Radius"));
    grp->append(cfg->find_item(CFG_LED_SPLASH_COLORS)->set_item_altname("Effect Colors"));
    grp->append(cfg->find_item(CFG_FX_SURFACE)->set_item_altname("Surface"));
    grp->append(cfg->find_item(CFG_FX_GLOW)->set_item_altname("Glow Type"));
    grp->append(cfg->find_item(CFG_FX_PERSIST)->set_item_altname("Persistence"));
    grp->append(cfg->find_item(CFG_FX_SID)->set_item_altname("SID Notes"));
    grp->append(cfg->find_item(CFG_FX_SID_STYLE)->set_item_altname("SID Style"));
    grp->append(cfg->find_item(CFG_FX_TRACKER)->set_item_altname("Drive Tracker"));
    grp->append(cfg->find_item(CFG_FX_TRACKER_COLOR)->set_item_altname("Tracker Color"));
    grp->append(cfg->find_item(CFG_FX_TRACKER_STYLE)->set_item_altname("Tracker Style"));
    grp->append(cfg->find_item(CFG_FX_IDLE)->set_item_altname("Idle Show"));
    grp->append(cfg->find_item(CFG_FX_IDLE_AFTER)->set_item_altname("Idle Show After"));
    grp->append(ConfigItem::separator());
    grp->append(ConfigItem::heading("Keyboard Power LED"));
    grp->append(cfg->find_item(CFG_PWL_MODE)->set_item_altname("Power LED"));
    grp->append(cfg->find_item(CFG_PWL_SOURCE1)->set_item_altname("Output 1"));
    grp->append(cfg->find_item(CFG_PWL_COLOR1)->set_item_altname("Output 1 Color"));
    grp->append(cfg->find_item(CFG_PWL_SOURCE2)->set_item_altname("Output 2"));
    grp->append(cfg->find_item(CFG_PWL_COLOR2)->set_item_altname("Output 2 Color"));
    grp->append(cfg->find_item(CFG_PWL_BLINK)->set_item_altname("Track Blink"));
    grp->append(cfg->find_item(CFG_PWL_BLINK_COLOR)->set_item_altname("Track Blink Color"));
    grp->append(cfg->find_item(CFG_PWL_BRIGHT)->set_item_altname("LED Brightness"));
    grp->append(cfg->find_item(CFG_PWL_C64)->set_item_altname("C64 Override"));
""")

sub("software/drive/c1541.h", "    bool get_drive_power();\n", """    bool get_drive_power();
    // bit 0: powered, bit 1: powered and the motor runs
    uint8_t get_led_status(void) {
        return (registers[C1541_POWER] & 1) ? ((registers[C1541_STATUS] & DRVSTAT_MOTOR) ? 3 : 1) : 0;
    }
    // position of the head in half tracks
    uint8_t get_led_track(void) { return registers[C1541_TRACK] & 0x7F; }
    uint8_t get_led_side(void) { return registers[C1541_SIDE] & 1; }
""")

S = "software/io/usb/usb_scsi.cc"
text = (tree / S).read_bytes().decode("latin-1")
assert text.count("ioWrite8(ITU_USB_BUSY, ") == 6
files[S] = text.replace("ioWrite8(ITU_USB_BUSY, ", "usb_busy_led(")
sub(S, "DRESULT UsbScsi :: read(", """// for the keyboard's power LED: the FPGA register cannot be read back
volatile uint8_t led_usb_busy = 0, led_usb_seen = 0;
static void usb_busy_led(uint8_t busy)
{
    ioWrite8(ITU_USB_BUSY, busy);
    led_usb_busy = busy;
    if (busy) {
        led_usb_seen = 1;
    }
}

DRESULT UsbScsi :: read(""")
M = "software/io/printer/mps_printer.cc"
sub(M, "        ioWrite8(ITU_PRINTER_BUSY, 1);\n", "    {\n        ioWrite8(ITU_PRINTER_BUSY, 1);\n        led_printer_busy = led_printer_seen = 1;\n    }\n")
sub(M, "            ioWrite8(ITU_PRINTER_BUSY, 0);\n", "        {\n            ioWrite8(ITU_PRINTER_BUSY, 0);\n            led_printer_busy = 0;\n        }\n")
sub(M, "#ifndef NOT_ULTIMATE\nvoid\nMpsPrinter::ActivityLedOn(void)\n", """#ifndef NOT_ULTIMATE
// for the keyboard's power LED: the FPGA register cannot be read back
volatile uint8_t led_printer_busy = 0, led_printer_seen = 0;

void
MpsPrinter::ActivityLedOn(void)
""")
sub("rebuild/gitinfo.h", '#define APP_VERSION_TAG    "1.2.1"', '#define APP_VERSION_TAG    "1.2.1-ledv2.1"')

for name, text in files.items():
    (tree / name).write_bytes(text.encode("latin-1"))
shutil.copy(HERE / "src/led_effects.h", tree / "software/u64/led_effects.h")
print("changed", len(files), "files")
loader = tree / "target/u64ii/riscv/ledpatch"
loader.mkdir(exist_ok=True)
shutil.copy(HERE / "src/loader/Makefile", loader / "Makefile")
for name in ("ledpatch.cc", "ledpatch_binaries.s"):
    shutil.copy(HERE / "src/loader" / name, tree / "software/application/update_u2p" / name)
