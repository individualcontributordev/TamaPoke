#include "moveset.h"

// Picking logic adapted from https://github.com/DylanPDao/TamaPoke (MIT).

uint8_t moveUnlockLevel(int16_t dex, uint8_t i) {
  uint8_t at = learnLevel(dex, i);
  return at ? at : TM_LEVEL;
}

bool speciesLearnsByLevel(int16_t dex, uint8_t move) {
  for (uint8_t i = 0; i < learnCount(dex); i++)
    if (learnMove(dex, i) == move && learnLevel(dex, i)) return true;
  return false;
}

static int16_t score(const DexEntry &d, const MoveEntry &m) {
  int16_t s = m.cat == MC_STATUS ? 10 : m.power + 20;
  if (m.cat != MC_STATUS && (m.type == d.type1 || m.type == d.type2)) s += 40;
  if (m.effect == EF_RECHARGE) s -= 35;
  if (m.effect == EF_RECOIL) s -= 20;
  return s;
}

void movesForLevel(int16_t dex, uint8_t level, uint8_t out[MOVE_SLOTS]) {
  for (uint8_t s = 0; s < MOVE_SLOTS; s++) out[s] = MV_NONE;
  if (dex < 1 || dex > DEX_COUNT) return;
  const DexEntry &d = DEX_TBL[dex];
  int16_t best[MOVE_SLOTS] = { 0, 0, 0, 0 };
  uint8_t used = 0;
  // Level-up moves fill the set first; TMs only take what is left.
  for (uint8_t pass = 0; pass < 2 && used < MOVE_SLOTS; pass++) {
    const uint8_t firstFree = used;
    for (uint8_t i = 0; i < learnCount(dex); i++) {
      if ((learnLevel(dex, i) == 0) != (pass == 1) || moveUnlockLevel(dex, i) > level) continue;
      const uint8_t mv = learnMove(dex, i);
      bool known = false;
      for (uint8_t s = 0; s < MOVE_SLOTS; s++) known |= out[s] == mv;
      if (known) continue;
      const int16_t sc = score(d, MOVE_TBL[mv]) + learnLevel(dex, i);
      for (uint8_t s = firstFree; s < MOVE_SLOTS; s++) {
        if (sc <= best[s]) continue;
        for (uint8_t k = MOVE_SLOTS - 1; k > s; k--) { best[k] = best[k - 1]; out[k] = out[k - 1]; }
        best[s] = sc;
        out[s] = mv;
        if (used < MOVE_SLOTS) used++;
        break;
      }
    }
  }
  if (!out[0]) out[0] = MV_STRUGGLE;
}
