# TamaPoke Gentle

[![Flash in browser](https://img.shields.io/badge/flash-in%20browser-2F9D8A?logo=googlechrome&logoColor=white)](https://individualcontributor.dev/TamaPoke/)
[![MakerWorld](https://img.shields.io/badge/MakerWorld-3D%20case-00AE42?logo=bambulab&logoColor=white)](https://makerworld.com/es/models/2937822-tamapoke-a-pokemon-pokeball-tamagotchi)
![Board](https://img.shields.io/badge/board-ESP32--S3%20round%20AMOLED-E7352C?logo=espressif&logoColor=white)
![Firmware](https://img.shields.io/badge/firmware-v1.37.0--gentle-2F9D8A)
![Pokédex](https://img.shields.io/badge/Pok%C3%A9mon-390-E8503A)
![Languages](https://img.shields.io/badge/languages-6-FFCB05)

A relaxed fork of [ShadowEnemyx/TamaPoke](https://github.com/ShadowEnemyx/TamaPoke)
(a Pokémon-inspired virtual pet for the **Waveshare ESP32-S3-Touch-AMOLED-1.75**)
made for small trainers.

- **Your Pokémon never leaves on its own.** Farewell and runaway are disabled.
- **Release to start again.** Hold your Pokémon for 30 seconds (a bar fills)
  and tap YES. After
  the goodbye you pick a new region and starter. The Pokédex, Box, items and
  steps are kept; the new Pokémon starts fresh. The last 40
  released Pokémon stay readable on the RAISED card (swipe up).
- **Care breaks of 5–6 hours are fine.** FOOD, JOY, ENE and HYG decay once per
  12 game minutes, about 6 h from full to hungry instead of ~1.5 h. Poop is
  rarer, so hygiene falls slower too. Tune it with `CARE_SLOW` in `pet.h`.
- **Four foods with new icons:** Berry, Banana, Fish and Meat, each labelled in
  the feed menu. Each Pokémon secretly loves one of the first three. Meat fills
  most but adds weight.
- **Redesigned home screen:** a layered scene (sky gradient, sun or moon with
  stars, hills, a ground shadow under the Pokémon), name and mood pills at the
  top, steps and streak chips, and a bottom dock of four ring-gauge buttons.
  Each ring is that need (eat, play, light, clean). It fills while the need is
  high and turns orange, then pulses red with a "!" when it is low, so a child
  can see what to do without reading.

![Home screen by day, dusk, night and asleep](docs/home-screens.png)

![Low needs show a red pulsing ring; tapping eat opens the feed menu](docs/feed-menu.png)

![The four foods: Berry, Banana, Fish and Meat](docs/food-icons.png)

### Every other screen
All screens share one style: a rounded cream card, a coloured title pill, and
chunky buttons with a shadow. Pet card pages each get an accent colour with
page dots and a chevron, bars replace number-only stats, and the minigames share
one header (title, score and best chips, heart lives).

![Pet card pages: profile, personality, daily, box, battle, medals, progress, expedition, steps](docs/ui-cards.png)

![Minigames: catch, memo, clean, type, ball, sack](docs/ui-minigames.png)

![Battle, game menu, gallery](docs/ui-battle-menus.png)

![Starter pick, help, clock, name keyboard](docs/ui-misc.png)

<sub>Images are rendered on a PC from the firmware's own drawing code (`ui_home.h`)
with the real Wartortle sprite from the sprite pack (first Idle/Sleep frame, no
animation). They are not photos of the device.</sub>

## Install

### [Open the TamaPoke Gentle installer](https://individualcontributor.dev/TamaPoke/)

Use desktop **Chrome or Edge**:

1. Connect the board by USB and flash the firmware. **Keep Erase device
   unchecked** to keep the save.
2. New or empty microSD only: reconnect and load the sprites (all 390 Pokémon).
3. Updating a card that already has the sprites: load the update pack again to
   get Cori and Coralyn.

No ZIP, Arduino project or manual `.bin` download is required. The site is built
from `main` by GitHub Actions ([`pages.yml`](.github/workflows/pages.yml)): it
compiles the firmware, validates it and publishes it with the sprite packs.

> Use only this installer for the Gentle firmware. Other TamaPoke installers
> flash builds where the Pokémon can leave.

## Highlights

- 386 Pokémon from Kanto, Johto and Hoenn plus Cori and three Coralyn, including
  Shiny variants
- region and starter selection on a new save and after a release: every first
  stage and single-stage Pokémon (legendaries included), 9 per page
- six UI languages: English, German, Spanish, French, Italian and Portuguese
- evolution with branching, day/night, bond and stat conditions
- evolution care gate: strictly three of four needs above 40
- persistent Pokédex/Box with raised and caught markers
- free wild battles with [four moves per Pokémon](#moves), [catching](#wild-battles)
  of every species, training, five minigames and daily goals
- [evolution stones](#evolution-stones) and the original [Cori and Coralyn](#cori-and-coralyn)
- expeditions with a small persistent item inventory, Hoenn tour sites and optional
  walking goals (250 / 500 / 1,000 steps) that earn one extra item
- profile, personality, medals, collector ranks and cosmetic frames
- RTC-based day/night and offline progression
- synthetic species chirps and sound effects; no game audio or ROM samples
- persistent step counter visible at top left and on the Steps/Trail card
- complete browser save backup/restore with an automatic safety backup
- Pokédex filters for region, raised, caught and Shiny Pokémon

### Walking rewards

Walking counts with the display on or off and also while USB is connected once
the cadence filter confirms real rhythmic steps. Single bumps are rejected.

- Daily rewards: **500 / 2,000 / 5,000** steps
- Lifetime trail ranks: **10,000 / 50,000 / 100,000 / 250,000** steps
- Walking slowly raises JOY and BOND within daily/hourly caps
- Daily and lifetime steps improve wild Shiny odds and catching slightly

## Basic controls

- Tap the Pokémon: pet it and play its synthetic chirp in the full sound mode.
- **BATTLE** (left): fight a wild Pokémon straight away.
- **TRAIN** (right): the punching bag, for strength.
- **EXP bar** (top of the bottom panel): progress towards the next level.
- **BAG** (above the bottom buttons): your expedition items and evolution
  stones. Tap an item to use it, or a stone to evolve a Pokémon that needs it.
- Swipe sideways: Pokédex/gallery.
- Swipe up: Profile, Personality, Daily, Box, Battle, Medals, Progress,
  Expedition and Steps/Trail cards.
- Swipe down: clock, language, sound, power saving and help.
- Short PWR press: display on/off. Long PWR press: full power-off.

Four needs decay slowly over time: **FOOD, JOY, ENE and HYG**. Evolution requires
the species' level and at least three of those four values strictly above 40.
Evolution is always shown as a decision. The Pokémon never leaves on its own,
even if it is neglected for days. Serial debug commands `BYE`, `RUN` and `ABANDON` still exist.

## Hardware

- Waveshare ESP32-S3-Touch-AMOLED-1.75 Standard or `-G`
- round 466×466 CO5300 AMOLED and CST9217 touch
- 16 MB flash with OPI PSRAM
- microSD, PCF85063 RTC, AXP2101 power management
- QMI8658 IMU and ES8311 audio codec

The `-B` model's supplied protective case does not fit the linked Pokéball case;
the separate `1.75C` is a different board.

## Developer builds

Test, emulate, build and flash with `python tools/dev.py`; see
[docs/DEVELOPING.md](docs/DEVELOPING.md).

Release `1.37.0-gentle` includes the Hoenn expedition sites and the optional
250/500/1,000-step tour goals. The local debug build is
`1.36.2-hoenn-walk-local`; see [local test notes](HOENN_WALK_LOCAL.md).

Board profile:

```bash
FQBN="esp32:esp32:esp32s3:CDCOnBoot=cdc,FlashSize=16M,PSRAM=opi,PartitionScheme=app3M_fat9M_16MB"
```

Validated toolchain: ESP32 Arduino core `3.3.10`, GFX Library for Arduino
`1.6.7`, SensorLib `0.4.1` and XPowersLib `0.3.3`.

Build and validate without replacing installer artifacts. `tools/build_pages.sh`
is what CI runs; it writes the publishable site to `_site/`.

```bash
bash tools/build_pages.sh               # Gentle site -> _site/
bash tools/build_web.sh --check         # current public Gen 3, 386 Pokémon
bash tools/build_web_local.sh --check   # Gen 3 debug build, 386 Pokémon
bash tools/build_web_gen2_legacy.sh --check # pinned historical Gen 2 check
```

Build the local artifacts, serve the folder and open the required page:

```bash
bash tools/build_web_local.sh           # or: bash tools/build_web_gen3.sh
python3 -m http.server 8000 --directory web
```

- `http://127.0.0.1:8000/` — current public Gen‑3 installer
- `http://127.0.0.1:8000/dev.html` — Gen‑3 hardware/debug installer
- `http://127.0.0.1:8000/release-gen3.html` — local release reference page

Never enable **Erase device** for an update whose save should be retained.

### Sprite pipeline

Sprites come from
[PMD SpriteCollab](https://github.com/PMDCollab/SpriteCollab) and are generated
and transferred with the repository tools:

```bash
python3 tools/pack_pmd.py
python3 tools/make_thumbs.py
python3 tools/pack_bundle.py
python3 tools/pack_bundle.py --gen3
python3 tools/send_sd.py
```

The safe complete Gen‑3 web flow sends the two sub-100-MB bundles sequentially.
The smaller Gen‑3-only button remains available only on the debug page for a
known-complete Gen‑2 card.

## Tests

```bash
cd tests && make clean && make test
cd ..
bash tools/build_web.sh --check
bash tools/build_web_local.sh --check
bash tools/build_web_gen2_legacy.sh --check
git diff --check
```

Hardware remains the final authority for display clipping, touch edges, IMU,
speaker volume, microSD transfer and save retention. Core Gen‑3 flashing,
sprites and step counting have already passed the owner's hardware smoke test.

## Credits and license

This is a personal, non-commercial fan project and is not affiliated with or
endorsed by Nintendo, Game Freak or The Pokémon Company.

- Original project: [socquique/TamaPoke](https://github.com/socquique/TamaPoke)
- Expanded fork and installer: [ShadowEnemyx/TamaPoke](https://github.com/ShadowEnemyx/TamaPoke)
- Gentle fork (no leaving, relaxed pace): [individualcontributordev/TamaPoke](https://github.com/individualcontributordev/TamaPoke)
- Animated pixel art: [PMD SpriteCollab](https://github.com/PMDCollab/SpriteCollab), CC BY-NC 4.0
- 3D Pokéball case/remix: [MakerWorld](https://makerworld.com/es/models/2937822-tamapoke-a-pokemon-pokeball-tamagotchi), CC BY-NC-SA
- Source code: [MIT](LICENSE)

See [CREDITS.md](CREDITS.md) for complete attribution.

## Wild battles

- **Free.** Winning or losing costs no energy, food or happiness.
- **Rewards:** EXP, training, bond, a stone every third win and a chance to catch.
- **EXP:** a win gives 20, plus 10 for a rare opponent and 10 for a close fight.
  60 EXP is one level. Levels still rise on their own, one an hour.
- **Every species can turn up and be caught.** Legendaries are rare (about 3 in
  100) and harder to catch (10-25% per win).
- Tap ATTACK and pick one of your four moves, or DODGE or REST (twice a battle).

## Moves

Each Pokémon knows up to four moves, and the wild ones use theirs.

- A new move is learned on reaching its level, or on evolving.
- With a free slot it is learned at once. With four, the home screen asks which
  one to replace; SKIP keeps the old four.
- Moves have type, power and accuracy. Some poison, burn, paralyse, freeze or
  confuse, raise or lower stats, heal, or take two turns.
- A Pokémon you already had gets its best four for its level.

Move and learnset data come from
[DylanPDao/TamaPoke](https://github.com/DylanPDao/TamaPoke) (MIT), generated into
`moves.h` by `python tools/gen_moves.py`.

## Evolution stones

Fire, Water, Thunder, Leaf, Moon and Sun stones evolve the Pokémon that need
them in Generations 1 to 3. Every third battle win gives one, preferring a stone
your current Pokémon can use. Stones are kept between Pokémon (up to 9 of each)
and are kept in the BAG and on the PROGRESS card. No level is needed; the stone
is used up.

## Cori and Coralyn

This fork adds its own creatures: **Cori** (#387, Normal), a starter at the
end of the Hoenn list, evolves with a Water, Fire or Leaf stone into the Water,
Fire or Grass **Coralyn** (#388-390), shinies included. Their art is drawn by the
scripts in `tools/custom_mons/`; `pack.py` writes the sprite files.
