# Agent instructions

TamaPoke Gentle: Arduino firmware for the Waveshare ESP32-S3-Touch-AMOLED-1.75.
Setup and commands: [docs/DEVELOPING.md](docs/DEVELOPING.md).

## Rules

- Test on the PC first: `python tools/dev.py test` must pass before anything is
  written to a board. For UI changes, also look at the emulator screenshots and
  add or extend a script in `tools/emu/scripts/`.
- Never write to a board without a verified full-flash backup. `dev.py flash`
  does this; do not flash by other means, and never write `*.merged.bin`.
- Never enable **Erase device** or send `WIPE` unless the user asks for it.
- Do not push to `main` unless asked: it publishes the public installer.
- Keep the save compatible: add new fields, do not rename or reuse keys. If the
  backup layout in `pet.cpp` changes, bump its version and test a round trip.
- Keep this fork's UI (`ui_kit.h`, `ui_home.h`) and its gentle rules: the
  Pokémon never leaves on its own, and needs decay slowly.

## Gotchas

- The screen is round: check the corners in screenshots.
- A new hardware call in the sketch needs a stand-in in `tools/emu/`.
- The Arduino build generates prototypes; the emulator uses `genproto.py`, so a
  clean emulator build does not prove the firmware compiles. Run `build` too.
- Downloading tools, or writing to a board, needs the user's OK.
