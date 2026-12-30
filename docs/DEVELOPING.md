# Developing

Everything goes through `python tools/dev.py` (Python 3.10+). Run it from the repo root.

## One-time setup

Tools are looked up in `~/tp-arduino` (override with `TAMAPOKE_TOOLS`), then on `PATH`.

| Tool | Used for | Install |
|---|---|---|
| C++ compiler | tests, emulator | any `c++` on `PATH` (or `CXX`), or unpack the `ziglang` wheel into `~/tp-arduino/zig` |
| Node.js LTS | web installer tests | on `PATH`, or the zip unpacked into `~/tp-arduino/node` |
| arduino-cli | firmware | on `PATH`, or in `~/tp-arduino/bin` |
| ESP32 core and libraries | firmware, flashing | see below |

`ziglang` without installing it system-wide:

    python -m pip download --no-deps --only-binary=:all: -d dl ziglang
    python -m zipfile -e dl/ziglang-*.whl ~/tp-arduino/zig

Core and libraries (the same versions CI uses, about 1 GB):

    arduino-cli core update-index --additional-urls https://espressif.github.io/arduino-esp32/package_esp32_index.json
    arduino-cli core install esp32:esp32@3.3.10 --additional-urls https://espressif.github.io/arduino-esp32/package_esp32_index.json
    arduino-cli lib install "GFX Library for Arduino@1.6.7" "SensorLib@0.4.1" "XPowersLib@0.3.3"

To keep those inside `~/tp-arduino`, add a `cli.yaml` there with `directories:`
and `board_manager:` entries; `dev.py` uses it if present.

On Windows, clone with `git clone -c core.longpaths=true` if the path is long.

## Change, test, flash

1. `python tools/dev.py test` runs the unit, web and emulator tests.
2. Look at the screenshots in `tools/emu/out/shots/` for any screen you changed.
3. `python tools/dev.py build`
4. Connect the board by USB, close browser tabs or monitors using the port, then
   `python tools/dev.py flash` (add `--port COM3` if it is not found).

`flash` first copies the whole 16 MB flash to `~/tamapoke-backups/` and stops if
that fails. It writes only the firmware parts, so the save stays. Undo with
`python tools/dev.py restore <backup file>`. The microSD card is never touched.

Pushing to `main` publishes the public web installer (`.github/workflows/pages.yml`).
