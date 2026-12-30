# Windowless emulator

Runs the real sketch on a PC: the same drawing and touch code, a 466x466
framebuffer, scripted taps and swipes, PNG screenshots. No board or window needed.

    python tools/dev.py sim                      # every script in scripts/
    python tools/dev.py sim tools/emu/scripts/release.txt

Screenshots land in `tools/emu/out/shots/`. It does not check the real
touchscreen, SD card, sound, timing, memory limits or radio.

## Script commands

| Command | Meaning |
|---|---|
| `tap X Y` | touch and lift |
| `hold X Y MS` | long press |
| `swipe X1 Y1 X2 Y2` | swipe |
| `press X Y`, `lift` | touch and keep holding, then let go |
| `shiny 0/1` | switch the current Pokemon to its shiny colours |
| `stone K N` | hold N of evolution stone K (1 fire ... 6 sun) |
| `bond N` | set the bond, which no serial command can |
| `wait MS` | let game time pass (virtual, so it is fast) |
| `serial TEXT` | send a serial command |
| `shot NAME` | save a screenshot |
| `state` | print the state |
| `expect key=N ...` | fail unless equal: species egg starter region page confirm ceremony dex |

After about 90 s without touches the screen dims, and the next tap only wakes it.

## Origin

The hardware stand-ins (`Arduino*.h`, `Preferences.h`, `Wire.h`,
`TouchDrvCSTXXX.hpp`, `host_impl.cpp`, `genproto.py`) are adapted from
[DylanPDao/TamaPoke](https://github.com/DylanPDao/TamaPoke) `tools/emu` at
`6cd0466` (MIT, see `LICENSE`). `font.cpp` is the Adafruit_GFX 5x7 font (BSD,
notice in the file). `main.cpp` is this repo's driver. A new firmware dependency
on hardware needs a stand-in here.
