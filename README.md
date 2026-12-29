# C64 Ultimate LED Patch

By Don Namron · Version 2.1 · for official firmware **1.2.1** only

Reactive keyboard light effects and a programmable power LED for the Commodore 64 Ultimate.

The patch runs from memory. It starts a changed copy of the firmware in RAM and writes nothing to the firmware in flash. Switch the machine off and it is gone.

## What it adds

- **Key effects:** Splash, Supernova, Water, Lightning, Phosphor and Typing Speed on a dark keyboard. Ink, Color Wave and Squeeze shift the color of a lit, metallic one.
- **Shows:** Matrix Rain, Falling Blocks, Fireflies, Pong and Snake run by themselves. Idle shows start when you stop typing.
- **SID music:** splashes, stage lights or ink driven by the three voices of the UltiSID.
- **Drive Tracker:** a light on the top row follows the disk drive's head.
- **Power LED:** choose its colors, what lights it, a blink on track changes, and its own brightness.

Every effect and setting is described in the [User Guide](USER_GUIDE.md).

## Install

1. Download `LEDPatch121v21.ue2` from the Releases page and copy it to a USB stick.
2. Save your work. Starting the patch restarts the machine.
3. On the C64 Ultimate, open the menu > Disk File Browser > USB > `LEDPatch121v21.ue2` > Run Update, and choose Yes.
4. Open the menu > LED Lighting and set Mode to **Splash**.

Start it again after every power-on. On any firmware other than official 1.2.1 it refuses to run.

SHA-256 of `LEDPatch121v21.ue2`:

```
fba4353f727d02d987440c996d13840999c95a51f40efc482a1512bed167cbaf
```

## Status

Version 2.1 passes its tests in an emulator. Version 2 was tested on a real C64 Ultimate, and so was the 2.1 fix, in a build for another firmware version. Known limits are at the end of the User Guide.

This is an unofficial community project. It is not made or supported by Commodore or Gideon's Logic. Use it at your own risk.

## Source and building

`src/` has the new code, `tools/apply.py` makes the changes to the firmware source, and `tests/` has the tests. See [BUILDING.md](BUILDING.md).

## Credits

- Firmware source: [jusii/c64u-rebuild](https://github.com/jusii/c64u-rebuild), a community rebuild of the 1.2.1 firmware, based on the Ultimate firmware by Gideon Zweijtzer and contributors
- Loader and power LED handling: based on [jusii/prkl_ultimate](https://github.com/jusii/prkl_ultimate) (SpiffyCrew, jusii, GideonZ and others)
- Emulator used for testing: [Jondalar/UE2-C64U-Emulator](https://github.com/Jondalar/UE2-C64U-Emulator)

## License

GPL-3.0, like the firmware it is built from. See [LICENSE](LICENSE).
