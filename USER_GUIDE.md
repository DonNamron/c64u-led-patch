# C64 Ultimate LED Patch: User Guide

By Don Namron · Version 2.1, for firmware 1.2.1 · 2026-12-29

The patch adds keyboard light effects and a programmable power LED to a C64 Ultimate running official firmware 1.2.1. It runs from memory only: nothing is flashed, and switching the machine off removes it.

## Start and stop

1. Save your work. Starting the patch restarts the machine, and the running C64 program is lost.
2. Open the menu, then Disk File Browser > USB > `LEDPatch121v21.ue2` > Run Update.
3. Check that the start screen says **LED PATCH VERSION 2.1** and “Firmware: official 1.2.1”, then choose Yes.
4. Open the menu > LED Lighting. Under Keyboard Lights, set **Mode** to **Splash**.

Start it again after every power-on. On any other firmware it refuses and restarts the machine.

**To stop using it:** set Power LED to Normal and Mode to what you had before, or switch the machine off and on. Settings you saved stay stored. The official firmware ignores the new ones and treats Splash mode as Default.

**Coming from version 1:** choose Key Effect, SID Style and Idle Show again. Their lists have changed, so a saved choice may now mean something else.

## Looks to try first

Each row lists only the settings to change, with Mode on Splash.

| Look | Settings |
| --- | --- |
| Classic splash | Key Effect: Splash (R) · Effect Radius: 4 |
| Rainbow splash | Key Effect: Splash (R) · Effect Colors: Rainbow · Effect Radius: 8 |
| Color-shifting putty | Key Effect: Squeeze (R) · Surface: Titanium or Oil Slick |
| Ink on gold | Key Effect: Ink (R) · Surface: Gold · Persistence: 4 Seconds |
| Glowing embers | Key Effect: Phosphor (R) · Glow Type: Thermal · Persistence: 4 Seconds |
| Music light show | Key Effect: Off · SID Notes: Neon · SID Style: Stage Lights |
| Watch the disk drive | Drive Tracker: Drive A · Tracker Style: Smooth |

## Key Effects

Key Effect sets what the keyboard does while you use it. Effects marked (R) respond to your key presses. Rows in the menu that an effect does not use are greyed out.

### Effects on a dark keyboard

| Effect | What you see | Options it uses |
| --- | --- | --- |
| Splash (R) | The key lights up and a ring of light runs outward, fading as it goes | Effect Radius, Effect Colors |
| Supernova (R) | Light rushes in to the key, goes dark for a moment, then bursts in a white flash and a thin ring that cools to your color. Hold the key up to 1.5 seconds for a blast twice as wide | Effect Radius, Effect Colors |
| Water (R) | Ripples spread from the key and bounce off the keyboard’s edges | Effect Radius, Effect Colors |
| Lightning (R) | A bolt jumps from the last key you pressed to this one | Effect Radius, Effect Colors |
| Phosphor (R) | Each key flashes and fades slowly like an old screen, with a faint halo around it. Hold a key for 2 seconds and it glows half as long again | Effect Radius, Glow Type, Persistence |
| Typing Speed (R) | Splashes turn from blue to orange as you type faster, with flames at full speed | Effect Radius |

### Effects on a lit keyboard

The keyboard stays lit like a metal surface, and key presses shift its color.

| Effect | What you see | Options it uses |
| --- | --- | --- |
| Ink (R) | A drop of another color soaks outward, blends with other drops, then fades back. Hold the key for a bigger drop | Surface, Effect Radius, Effect Colors, Persistence |
| Color Wave (R) | A ring runs out, and every key it passes moves one step around the color wheel and stays there. Twelve steps bring a key back to its first color | Surface, Effect Radius |
| Squeeze (R) | Like pressing a sponge: the key goes pale and its color flows slowly into the keys around it. It stays while you hold the key, then soaks back in about 2 seconds | Surface, Effect Radius |

### Effects that run by themselves

These ignore the keys, use their own colors and have no options.

| Effect | What you see |
| --- | --- |
| Matrix Rain | Streaks of green light fall down the keyboard |
| Falling Blocks | Pieces slide in from the right until four rows are full, light up fully, then slide off to the left |
| Fireflies | Small green and yellow bursts |
| Pong | A white block with a faint trail bounces off the edges |
| Snake | A snake crawls in, eats red keys, grows to 12 segments and leaves |
| Off | No key effect. SID Notes, Drive Tracker and Idle Show still work |

Falling Blocks, Pong and Snake leave the space bar dark, and treat DEL and F1 as one place.

## Effect options

### Color, Tint and Brightness

These three are under Keyboard Lights and set the main look. White is the last color: scroll down past Indigo, because the list is longer than the screen. Brightness goes from 0 to 31.

Effects with colors of their own ignore Color: Typing Speed, the effects that run by themselves, every Glow Type except Main Color, and every Surface except Main Color.

### Effect Radius (1 to 17, normally 4)

| Used by | What it changes |
| --- | --- |
| Splash, Typing Speed, SID Splashes | Distance the ring travels, in keys |
| Ink, Color Wave, Squeeze, Music Ink | How far the color spreads |
| Supernova | Size of the blast |
| Water | Below 4 the ripples die out sooner, above 4 they roll on longer |
| Lightning, Lightning Storm | Below 4 the bolts are short, above 4 they are longer with more branches |
| Phosphor | At 1 only the key glows, at 17 the glow reaches up to four keys away |
| Raindrops | Size of the ripples |

### Effect Colors

- **Single:** everything uses your Color.
- **Rainbow:** the key has your Color, and the colors run around the wheel further out. White starts at red. With Ink, every drop gets a different color.

### Surface

Surface sets the metal the lit keyboard is made of. The color itself changes from shadow to highlight, and a soft glint crosses the keys about every 10 seconds.

| Surface | Shadow to highlight |
| --- | --- |
| Main Color | Made from your Color and Tint, shifting to neighboring colors. White looks like Steel |
| Gold | Bronze, orange, pale yellow |
| Copper | Dark red, orange, pink-white |
| Steel | Dark blue, blue-gray, white |
| Titanium | Purple, blue, teal, gold |
| Oil Slick | Violet, blue, teal, yellow-green, pink |

### Glow Type (Phosphor)

| Glow Type | Color as a key fades |
| --- | --- |
| Main Color | Your Color, getting dimmer |
| Thermal | White, yellow, orange, deep red |
| Plasma | White, pink, purple, blue |
| Spectrum | Red through green to violet, so the color shows which key came last |
| Radar (default) | Blue-white flash, then a yellow-green afterglow |

### Persistence (Phosphor, Ink, Music Ink)

This is the time until a key is dark or the ink is gone: 1/2, 1, 2 (default), 4 or 8 seconds.

## SID music

SID Notes makes the keyboard react to music. It works along with any Key Effect, or by itself with Key Effect set to Off.

**SID Notes** turns it on and picks the colors:

| Choice | Voice 1 | Voice 2 | Voice 3 |
| --- | --- | --- | --- |
| Off | None | None | None |
| RGB | Red | Green | Blue |
| Neon | Fuchsia | Cyan | Chartreuse |
| Fire | Red | Orange | Yellow |
| Ice | Blue | Deep Sky Blue | White |
| Main Color | Your Color | Your Color | Your Color |

With Music Ink, Main Color gives each voice its own color, different from the surface. Ice’s white voice becomes aquamarine there.

**SID Style** picks how it looks. Voice 1 is on the left, voice 2 in the middle and voice 3 on the right.

| SID Style | What you see | Options it uses |
| --- | --- | --- |
| Splashes | Every note makes a splash | Effect Radius |
| Stage Lights | Each voice is a soft pool of light that swells with its loudness, drifts, and mixes with the others. A running Key Effect dims under it | None |
| Music Ink | While music plays, the keyboard lights up like metal and every note drops ink into it. Louder notes make bigger drops. Without music it changes nothing | Surface, Effect Radius, Persistence |

- **Two SIDs:** with Stage Lights and Music Ink, a second UltiSID that plays something of its own gets half of the keyboard.
- **Music Detect:** it is greyed out and does not take over while SID Notes is on.

## Drive Tracker

A light on the top row shows where the disk drive’s head really is, from the first track at the ← key to the last at DEL. It always shines at full LED brightness, whatever Brightness says.

| Setting | Choices | What it does |
| --- | --- | --- |
| Drive Tracker | Off, Drive A, Drive B, Drive A + B | Which drive to follow |
| Tracker Color | 25 colors, White by default | Color for drive A. Drive B gets the opposite color, or blue when A is white |
| Tracker Style | Smooth, Sharp | Smooth blends between two keys, Sharp lights one key at a time |

On a 1571 or 1581, the second side of the disk shows on the row below. On a 1541, tracks above 35 show at the last key.

## Idle Show

Idle Show is a screen saver for the keyboard. It starts after a time without key presses, and the next key press blows it away. It is separate from Key Effect, so you can combine any two.

**Idle Show After** sets the wait: 10 seconds, 30 seconds, 1 minute (default), 2, 5 or 10 minutes.

| Idle Show | What you see | Options it uses |
| --- | --- | --- |
| Matrix Rain | Streaks of green light fall down the keyboard | None |
| Fire | Separate flames rise and flicker across the keyboard | None |
| Snake | A snake eats red keys, grows and leaves | None |
| Falling Blocks | Pieces slide in from the right, fill four rows, then slide off to the left | None |
| Lightning Storm | White, blue and violet bolts | Effect Radius |
| Raindrops | Blue and cyan ripples | Effect Radius |
| Pong | A white block bounces off the edges | None |
| Fireflies | Small green and yellow bursts | None |

It does not start while SID Notes hears music or Drive Tracker is following a drive.

## Power LED

The power LED can show drive, USB or other activity in colors you choose, much like an LED on the power LED header. It works in every keyboard Mode, not only Splash. The settings are under Keyboard Power LED.

| Setting | Choices | What it does |
| --- | --- | --- |
| Power LED | Normal, Custom | Normal behaves like the official firmware. Custom turns on everything below |
| Output 1, Output 2 | See the next table | What lights the LED. By default Output 1 is On and Output 2 is Drive A Act |
| Output 1 Color, Output 2 Color | 25 colors | By default green and red. When both outputs are lit, Output 2’s color shows |
| Track Blink | Off, Drive A, Drive B, Drive A + B | Changes the LED’s color for about an eighth of a second each time the drive head steps. During a long seek it stays that way |
| Track Blink Color | 25 colors or Black (Off) | Color of that blink, White by default. Black makes the LED go dark instead |
| LED Brightness | 0 to 31 | Brightness of the power LED, separate from the keyboard’s |
| C64 Override | Disabled, Enabled | Only for Programmatic mode. Enabled lets C64 programs change the LED, Disabled keeps your color |

### What the outputs can follow

| Choice | The LED is lit when |
| --- | --- |
| On / Off | Always / never |
| Drive A Pwr | Drive A is switched on |
| DrvAPwr + DrvBPwr | Either drive is switched on |
| Drive A Act / Drive B Act | That drive’s motor is running |
| DrvAAct + DrvBAct | Either drive’s motor is running |
| DrvAPwr ^ DrvAAct | Drive A is on but its motor is not running |
| USB Activity | USB storage is busy |
| Any Activity | USB storage or the printer is busy (drives do not count) |
| !(…) | The same choice reversed: lit when that activity is not happening |

**Example:** a green power light that turns red while a disk loads and flickers white on every track change. Set Power LED to Custom, leave the outputs at their defaults, and set Track Blink to Drive A.

## Troubleshooting and limits

| If this happens | Reason or fix |
| --- | --- |
| A row is greyed out | The current effect does not use it. Splash Mode rows also need Mode set to Splash, and the power LED rows need Power LED set to Custom |
| Effect Radius is active with an effect that does not use it | Something else uses it: SID Notes with Splashes or Music Ink, or an Idle Show of Lightning Storm or Raindrops |
| The effects are gone after switching on | The patch must be started again after every power-on. Saved settings are still there |
| No reaction to music | Only the UltiSIDs can be read, not SID chips in the sockets |
| Some notes are missed | The firmware sees how loud each voice is, not its pitch. Notes that run together without getting quieter count as one |
| A note left on for 5 seconds goes dark in Stage Lights | Intended: a sound that never changes is not treated as music |
| Keys on a USB keyboard do nothing | Only the built-in keyboard starts effects |
| A drive error does not blink on the power LED | Drive activity follows the drive motor, not the drive’s own LED |
| The power LED flickers or changes in Programmatic mode | C64 programs write to the lights directly, and the firmware sets its color again every 5 ms. A program that redraws, moves or dims all lights can still affect it |
| The power LED looks too dim in Programmatic mode | There it cannot be brighter than the keyboard’s Brightness |
