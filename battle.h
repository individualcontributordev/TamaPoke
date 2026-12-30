#pragma once

#include <stdint.h>

#include "moveset.h"

struct BattleStats {
  uint16_t hp;
  uint16_t atk;
  uint16_t def;
  uint16_t spe;
  uint8_t level;
  uint8_t type1 = 0;
  uint8_t type2 = 0;
};

struct BattleOptions {
  // 0..99. Keeps ties and damage variation deterministic in tests.
  uint8_t luckRoll;
};

struct BattleResult {
  bool playerWon;
  uint8_t rounds;
  uint16_t playerDamage;
  uint16_t enemyDamage;
  uint16_t playerHpLeft;
  uint16_t enemyHpLeft;
};

enum BattleAction : uint8_t {
  BATTLE_ATTACK = 0,
  BATTLE_ATTACK_QUICK,
  BATTLE_ATTACK_HEAVY,
  BATTLE_DODGE,
  BATTLE_REST,
  BATTLE_MOVE,   // uses one of the four moves
};

// What a move did, for the message on screen.
enum MoveNote : uint8_t {
  NOTE_NONE = 0, NOTE_HIT, NOTE_MISSED, NOTE_NO_EFFECT, NOTE_CHARGING, NOTE_HEALED,
  NOTE_STAT_UP, NOTE_STAT_DOWN, NOTE_ASLEEP, NOTE_FROZEN, NOTE_CANT_MOVE, NOTE_HURT_SELF,
  NOTE_PARALYZED, NOTE_BURNED, NOTE_POISONED, NOTE_CONFUSED,
  NOTE_COUNT
};

// Moves and everything they leave behind, for one side of a battle.
struct BattleSide {
  uint8_t moves[MOVE_SLOTS];
  int8_t atk, def, spe;   // stat stages, -6..+6
  uint8_t ailment, ailTurns, confuseTurns;
  uint8_t charging;       // wound-up move that fires next turn
  bool recharge;
};

struct BattleRuntime {
  BattleStats player;
  BattleStats enemy;
  uint16_t playerHp;
  uint16_t enemyHp;
  uint16_t playerMaxHp;
  uint16_t enemyMaxHp;
  uint8_t round;
  uint16_t playerDamageTotal;
  uint16_t enemyDamageTotal;
  uint8_t restUsesLeft;
  bool counterReady;
  BattleSide playerSide, enemySide;
};

struct BattleTurnResult {
  uint16_t playerDamage;
  uint16_t enemyDamage;
  uint16_t playerHeal;
  bool playerDodged;
  bool enemyDodged;
  bool playerRested;
  bool playerGuarded;
  bool quickGuard;
  bool heavyRisk;
  bool counterReady;
  bool counterUsed;
  bool restFailed;
  bool battleEnded;
  bool playerWon;
  uint8_t playerTypePct;
  uint8_t enemyTypePct;
  uint8_t playerMove, enemyMove;  // 0 = none
  uint8_t playerNote, enemyNote;  // MoveNote
};

bool canStartWildBattle(bool isEgg, bool sleeping, uint8_t ceremony);
uint8_t wildLevelFor(uint8_t petLevel, uint8_t luckRoll);
int16_t pickWildSpecies(uint8_t roll, uint8_t phase = 1, uint16_t pick = 0);  // pick: which one of the group
BattleStats wildBattleStats(int16_t dex, uint8_t level);
uint8_t battleTypeEffectPct(uint8_t attackType, uint8_t defendType1, uint8_t defendType2);
BattleRuntime beginBattleRuntime(const BattleStats &player, const BattleStats &enemy);
// `slot` picks the move for BATTLE_MOVE. The enemy uses its own moves whenever
// it has any.
BattleTurnResult stepBattle(BattleRuntime &battle, BattleAction action, uint8_t luckRoll, uint8_t slot = 0);

BattleResult resolveBattle(const BattleStats &player,
                           const BattleStats &enemy,
                           const BattleOptions &options);
