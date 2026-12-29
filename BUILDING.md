# Building

The patch is the firmware application of tag `c64u-1.2.1-official` with a few files changed, packed into a loader that starts it from RAM.

## What you need

- The source of [jusii/c64u-rebuild](https://github.com/jusii/c64u-rebuild), tag `c64u-1.2.1-official`, with its submodules, called `TREE` below
- Its RISC-V build environment (the container image `ghcr.io/gideonz/riscv`)
- [jusii/prkl_ultimate](https://github.com/jusii/prkl_ultimate), tag `1.2.1s2p23`, for reference: the loader is based on its `kickstart_u64ii.cc`
- Python 3

## Steps

1. Apply the changes to a fresh copy of the source. This also puts the loader in place. The script stops if the source is not the one it expects.

   ```
   python3 tools/apply.py TREE
   ```

2. Build the application, inside the build environment:

   ```
   make -C target/u64ii/riscv/ultimate
   ```

3. Create the folders `output` and `result` in `TREE/target/u64ii/riscv/ledpatch/`, then build the loader:

   ```
   make -C target/u64ii/riscv/ledpatch
   ```

   The result, `result/ledpatch.app`, is the `.ue2` file. Rename it to `LEDPatch121v21.ue2`.

## Tests

- `tests/test_effects.cc` tests the effects on a PC and needs only g++: `g++ -std=c++11 -Isrc -o test_effects tests/test_effects.cc`
- `tests/shots.py OUT.png` draws the lit effects as a picture.
- `tests/same_as_v11.cc` compares unchanged effects with an earlier build. It needs that build's header, which is not included here.
- `tests/emu_*.py` run the whole firmware in UE2-C64U-Emulator. They are included as they were used and expect that setup's folders and flash images, so they need adapting.
