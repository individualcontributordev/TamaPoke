#include "battle.h"
#include "dex.h"

namespace {
constexpr uint8_t MAX_BATTLE_ROUNDS = 50;
constexpr uint8_t MAX_TURN_ROUNDS = 20;

uint16_t hpFor(const BattleStats &stats) {
  if (stats.hp > 0) return stats.hp;
  return (uint16_t)(18 + stats.level * 3 + stats.def / 2);
}

uint8_t clampedLuck(uint8_t luck) {
  return luck > 99 ? 99 : luck;
}

int8_t typeRelation(uint8_t attackType, uint8_t defendType) {
  if (attackType == TYPE_NONE || defendType == TYPE_NONE) return 0;
  switch (attackType) {
    case TYPE_NORMAL:
      if (defendType == TYPE_ROCK || defendType == TYPE_STEEL) return -1;
      if (defendType == TYPE_GHOST) return -2;
      return 0;
    case TYPE_FIRE:
      if (defendType == TYPE_BUG || defendType == TYPE_STEEL || defendType == TYPE_GRASS || defendType == TYPE_ICE) return 1;
      if (defendType == TYPE_ROCK || defendType == TYPE_FIRE || defendType == TYPE_WATER || defendType == TYPE_DRAGON) return -1;
      return 0;
    case TYPE_WATER:
      if (defendType == TYPE_GROUND || defendType == TYPE_ROCK || defendType == TYPE_FIRE) return 1;
      if (defendType == TYPE_WATER || defendType == TYPE_GRASS || defendType == TYPE_DRAGON) return -1;
      return 0;
    case TYPE_ELECTRIC:
      if (defendType == TYPE_FLYING || defendType == TYPE_WATER) return 1;
      if (defendType == TYPE_GRASS || defendType == TYPE_ELECTRIC || defendType == TYPE_DRAGON) return -1;
      if (defendType == TYPE_GROUND) return -2;
      return 0;
    case TYPE_GRASS:
      if (defendType == TYPE_GROUND || defendType == TYPE_ROCK || defendType == TYPE_WATER) return 1;
      if (defendType == TYPE_FLYING || defendType == TYPE_POISON || defendType == TYPE_BUG ||
          defendType == TYPE_STEEL || defendType == TYPE_FIRE || defendType == TYPE_GRASS ||
          defendType == TYPE_DRAGON) return -1;
      return 0;
    case TYPE_ICE:
      if (defendType == TYPE_FLYING || defendType == TYPE_GROUND || defendType == TYPE_GRASS || defendType == TYPE_DRAGON) return 1;
      if (defendType == TYPE_STEEL || defendType == TYPE_FIRE || defendType == TYPE_WATER || defendType == TYPE_ICE) return -1;
      return 0;
    case TYPE_FIGHTING:
      if (defendType == TYPE_NORMAL || defendType == TYPE_ROCK || defendType == TYPE_STEEL ||
          defendType == TYPE_ICE || defendType == TYPE_DARK) return 1;
      if (defendType == TYPE_FLYING || defendType == TYPE_POISON || defendType == TYPE_BUG ||
          defendType == TYPE_PSYCHIC || defendType == TYPE_FAIRY) return -1;
      if (defendType == TYPE_GHOST) return -2;
      return 0;
    case TYPE_POISON:
      if (defendType == TYPE_GRASS || defendType == TYPE_FAIRY) return 1;
      if (defendType == TYPE_POISON || defendType == TYPE_GROUND || defendType == TYPE_ROCK || defendType == TYPE_GHOST) return -1;
      if (defendType == TYPE_STEEL) return -2;
      return 0;
    case TYPE_GROUND:
      if (defendType == TYPE_POISON || defendType == TYPE_ROCK || defendType == TYPE_STEEL ||
          defendType == TYPE_FIRE || defendType == TYPE_ELECTRIC) return 1;
      if (defendType == TYPE_BUG || defendType == TYPE_GRASS) return -1;
      if (defendType == TYPE_FLYING) return -2;
      return 0;
    case TYPE_FLYING:
      if (defendType == TYPE_FIGHTING || defendType == TYPE_BUG || defendType == TYPE_GRASS) return 1;
      if (defendType == TYPE_ROCK || defendType == TYPE_STEEL || defendType == TYPE_ELECTRIC) return -1;
      return 0;
    case TYPE_PSYCHIC:
      if (defendType == TYPE_FIGHTING || defendType == TYPE_POISON) return 1;
      if (defendType == TYPE_STEEL || defendType == TYPE_PSYCHIC) return -1;
      if (defendType == TYPE_DARK) return -2;
      return 0;
    case TYPE_BUG:
      if (defendType == TYPE_GRASS || defendType == TYPE_PSYCHIC || defendType == TYPE_DARK) return 1;
      if (defendType == TYPE_FIGHTING || defendType == TYPE_FLYING || defendType == TYPE_POISON ||
          defendType == TYPE_GHOST || defendType == TYPE_STEEL || defendType == TYPE_FIRE ||
          defendType == TYPE_FAIRY) return -1;
      return 0;
    case TYPE_ROCK:
      if (defendType == TYPE_FLYING || defendType == TYPE_BUG || defendType == TYPE_FIRE || defendType == TYPE_ICE) return 1;
      if (defendType == TYPE_FIGHTING || defendType == TYPE_GROUND || defendType == TYPE_STEEL) return -1;
      return 0;
    case TYPE_GHOST:
      if (defendType == TYPE_GHOST || defendType == TYPE_PSYCHIC) return 1;
      if (defendType == TYPE_DARK) return -1;
      if (defendType == TYPE_NORMAL) return -2;
      return 0;
    case TYPE_DRAGON:
      if (defendType == TYPE_DRAGON) return 1;
      if (defendType == TYPE_STEEL) return -1;
      if (defendType == TYPE_FAIRY) return -2;
      return 0;
    case TYPE_DARK:
      if (defendType == TYPE_GHOST || defendType == TYPE_PSYCHIC) return 1;
      if (defendType == TYPE_FIGHTING || defendType == TYPE_DARK || defendType == TYPE_FAIRY) return -1;
      return 0;
    case TYPE_STEEL:
      if (defendType == TYPE_ROCK || defendType == TYPE_ICE || defendType == TYPE_FAIRY) return 1;
      if (defendType == TYPE_STEEL || defendType == TYPE_FIRE || defendType == TYPE_WATER || defendType == TYPE_ELECTRIC) return -1;
      return 0;
    case TYPE_FAIRY:
      if (defendType == TYPE_FIGHTING || defendType == TYPE_DRAGON || defendType == TYPE_DARK) return 1;
      if (defendType == TYPE_POISON || defendType == TYPE_STEEL || defendType == TYPE_FIRE) return -1;
      return 0;
  }
  return 0;
}

uint8_t effectPctFor(uint8_t attackType, uint8_t defendType1, uint8_t defendType2) {
  uint32_t pct = 100;
  const uint8_t defendTypes[2] = { defendType1, defendType2 };
  for (uint8_t i = 0; i < 2; i++) {
    int8_t relation = typeRelation(attackType, defendTypes[i]);
    if (relation > 0) pct = pct * 120 / 100;
    else if (relation == -1) pct = pct * 85 / 100;
    else if (relation == -2) pct = pct * 70 / 100;
  }
  if (pct < 1) pct = 1;
  return pct > 255 ? 255 : (uint8_t)pct;
}

uint16_t applyTypeMultiplier(uint16_t damage, const BattleStats &attacker, const BattleStats &defender) {
  uint32_t scaled = (uint32_t)damage * effectPctFor(attacker.type1, defender.type1, defender.type2) / 100;
  if (scaled < 1) scaled = 1;
  return scaled > 65535 ? 65535 : (uint16_t)scaled;
}

uint16_t damageFor(const BattleStats &attacker, const BattleStats &defender, uint8_t luck) {
  uint16_t level = attacker.level > 0 ? attacker.level : 1;
  uint32_t pressure = (uint32_t)attacker.atk * (10 + level / 4);
  uint32_t guard = (uint32_t)defender.def + 35;
  uint32_t base = 1 + pressure / guard;
  uint32_t variation = 90 + (clampedLuck(luck) % 21);  // 90..110 %
  uint32_t damage = base * variation / 100;
  if (damage == 0) damage = 1;
  if (damage > 65535) damage = 65535;
  return applyTypeMultiplier((uint16_t)damage, attacker, defender);
}

void applyHit(uint16_t &hpLeft, uint16_t damage, uint16_t &damageTotal) {
  uint16_t dealt = damage > hpLeft ? hpLeft : damage;
  hpLeft -= dealt;
  damageTotal += dealt;
}

uint16_t turnHpFor(const BattleStats &stats) {
  uint16_t level = stats.level > 0 ? stats.level : 1;
  uint32_t scaled = 30 + (uint32_t)level * 5 + stats.def;
  uint16_t legacy = hpFor(stats);
  if (scaled < legacy) scaled = legacy;
  return scaled > 65535 ? 65535 : (uint16_t)scaled;
}

uint16_t cappedTurnDamage(const BattleStats &attacker,
                          const BattleStats &defender,
                          uint16_t defenderMaxHp,
                          uint8_t luck,
                          bool counter,
                          uint8_t powerPct) {
  uint16_t damage = damageFor(attacker, defender, luck);
  damage = (uint16_t)((uint32_t)damage * powerPct / 100);
  if (damage == 0) damage = 1;
  if (counter) damage = (uint16_t)((uint32_t)damage * 3 / 2);
  uint16_t cap = (uint16_t)((uint32_t)defenderMaxHp * 35 / 100);
  if (cap < 1) cap = 1;
  if (damage > cap) damage = cap;
  return damage;
}

bool finished(const BattleRuntime &battle) {
  return battle.playerHp == 0 || battle.enemyHp == 0 || battle.round >= MAX_TURN_ROUNDS;
}

bool winner(const BattleRuntime &battle) {
  if (battle.enemyHp == 0) return true;
  if (battle.playerHp == 0) return false;
  return battle.playerHp >= battle.enemyHp;
}

bool isAttackAction(BattleAction action) {
  return action == BATTLE_ATTACK || action == BATTLE_ATTACK_QUICK || action == BATTLE_ATTACK_HEAVY;
}

uint8_t attackPowerPct(BattleAction action) {
  if (action == BATTLE_ATTACK_QUICK) return 85;
  if (action == BATTLE_ATTACK_HEAVY) return 125;
  return 100;
}

uint8_t enemyDodgeChance(const BattleRuntime &battle, BattleAction action) {
  int chance = battle.enemy.spe > battle.player.spe ? 18 : 10;
  if (action == BATTLE_ATTACK_QUICK) chance -= 9;
  else if (action == BATTLE_ATTACK_HEAVY) chance += 22;
  if (chance < 0) chance = 0;
  if (chance > 45) chance = 45;
  return (uint8_t)chance;
}

// ---------- moves ----------
// Effects adapted from https://github.com/DylanPDao/TamaPoke (MIT).

// A repeatable 0..99 from the turn's luck roll, one stream per `salt`.
uint8_t chanceRoll(const BattleRuntime &battle, uint8_t luck, uint8_t salt) {
  uint32_t x = (uint32_t)(luck + 1) * 2654435761UL ^ (uint32_t)(battle.round * 131 + salt) * 40503UL;
  x ^= x >> 13;
  x *= 1274126177UL;
  return (uint8_t)((x >> 8) % 100);
}

uint16_t staged(uint16_t base, int8_t stage) {
  uint32_t v = (uint32_t)base * (2 + (stage > 0 ? stage : 0)) / (2 + (stage < 0 ? -stage : 0));
  return v < 1 ? 1 : (v > 65535 ? 65535 : (uint16_t)v);
}

uint16_t speedOf(const BattleStats &stats, const BattleSide &side) {
  uint16_t v = staged(stats.spe, side.spe);
  return side.ailment == AIL_PARA ? v / 2 : v;
}

uint8_t effectVs(uint8_t moveType, const BattleStats &defender) {
  return effectPctFor(moveType, defender.type1, defender.type2);
}

uint16_t moveDamage(const BattleStats &attacker, const BattleSide &as,
                    const BattleStats &defender, const BattleSide &ds,
                    uint16_t defenderMaxHp, const MoveEntry &m, uint8_t luck, bool boosted) {
  if (m.effect == EF_FIXED_LVL) return attacker.level;
  if (m.effect == EF_FIXED) return (uint16_t)m.param;
  BattleStats a = attacker, d = defender;
  a.atk = staged(a.atk, as.atk);
  if (as.ailment == AIL_BURN && m.cat == MC_PHYS) a.atk = a.atk / 2 ? a.atk / 2 : 1;
  d.def = staged(d.def, ds.def);
  a.type1 = TYPE_NONE;  // the move's type decides, applied below
  uint32_t dmg = (uint32_t)damageFor(a, d, luck) * (m.power + 20) / 70;
  dmg = dmg * effectVs(m.type, defender) / 100;
  if (m.type == attacker.type1 || m.type == attacker.type2) dmg = dmg * 6 / 5;
  if (boosted) dmg = dmg * 3 / 2;
  const uint32_t cap = (uint32_t)defenderMaxHp * 45 / 100;
  if (dmg > cap) dmg = cap;
  return dmg < 1 ? 1 : (uint16_t)dmg;
}

void shiftStage(int8_t &stage, int8_t by) {
  const int v = stage + by;
  stage = v > 6 ? 6 : (v < -6 ? -6 : (int8_t)v);
}

struct Fighter {
  const BattleStats &stats;
  BattleSide &side;
  uint16_t &hp;
  uint16_t maxHp;
  uint16_t &dealt;  // damage total
};

void gain(Fighter &f, uint32_t amount) {
  const uint32_t v = f.hp + amount;
  f.hp = v > f.maxHp ? f.maxHp : (uint16_t)v;
}

// One side's move. `dodging` is the defender's attempt to evade a damaging hit.
void useMove(BattleRuntime &battle, Fighter &atk, Fighter &def, uint8_t mv, uint8_t luck,
             uint8_t salt, bool boosted, uint8_t guardPct, bool dodging,
             uint16_t &damage, uint16_t &healed, uint8_t &note, uint8_t &shown) {
  BattleSide &me = atk.side;
  if (atk.hp == 0 || def.hp == 0) return;
  if (me.recharge) { me.recharge = false; note = NOTE_CANT_MOVE; return; }
  if (me.ailment == AIL_FREEZE) {
    if (chanceRoll(battle, luck, salt) < 20) me.ailment = AIL_NONE;
    else { note = NOTE_FROZEN; return; }
  }
  if (me.ailment == AIL_SLEEP) {
    if (me.ailTurns) me.ailTurns--;
    if (!me.ailTurns) me.ailment = AIL_NONE;
    else { note = NOTE_ASLEEP; return; }
  }
  if (me.ailment == AIL_PARA && chanceRoll(battle, luck, salt + 1) < 25) { note = NOTE_CANT_MOVE; return; }
  if (me.confuseTurns) {
    me.confuseTurns--;
    if (chanceRoll(battle, luck, salt + 2) < 33) {
      damage = atk.maxHp / 12 ? atk.maxHp / 12 : 1;
      applyHit(atk.hp, damage, def.dealt);
      note = NOTE_HURT_SELF;
      return;
    }
  }
  if (me.charging) { mv = me.charging; me.charging = 0; }
  else if (mv < MOVE_COUNT && MOVE_TBL[mv].effect == EF_CHARGE) {
    me.charging = mv;
    shown = mv;
    note = NOTE_CHARGING;
    return;
  }
  if (!mv || mv >= MOVE_COUNT) return;
  const MoveEntry &m = MOVE_TBL[mv];
  shown = mv;
  if (m.acc && chanceRoll(battle, luck, salt + 3) >= m.acc) { note = NOTE_MISSED; return; }

  if (m.cat == MC_STATUS) {
    if (m.effect == EF_HEAL) {
      const uint16_t before = atk.hp;
      gain(atk, (uint32_t)atk.maxHp * m.param / 100);
      healed = atk.hp - before;
      note = NOTE_HEALED;
    } else if (m.effect == EF_STAGE) {
      BattleSide &t = m.target == TG_SELF ? me : def.side;
      if (m.statMask & (ST_ATK | ST_SPA)) shiftStage(t.atk, m.stages);
      if (m.statMask & (ST_DEF | ST_SPD)) shiftStage(t.def, m.stages);
      if (m.statMask & ST_SPE) shiftStage(t.spe, m.stages);
      note = m.stages > 0 ? NOTE_STAT_UP : NOTE_STAT_DOWN;
    }
    return;
  }

  note = NOTE_HIT;
  uint16_t hit = moveDamage(atk.stats, me, def.stats, def.side, def.maxHp, m, luck, boosted);
  if (m.effect == EF_MULTI) {  // power is per hit
    const uint32_t total = (uint32_t)hit * (2 + chanceRoll(battle, luck, salt + 4) % 4);
    const uint32_t cap = (uint32_t)def.maxHp * 45 / 100;
    hit = total > cap ? cap : total;
  }
  hit = (uint16_t)((uint32_t)hit * guardPct / 100);
  if (dodging) hit = hit / 3;  // a dodge that fails still softens the blow
  if (!hit) hit = 1;
  damage = hit > def.hp ? def.hp : hit;
  applyHit(def.hp, hit, atk.dealt);

  if (m.effect == EF_RECOIL && m.param > 0) {
    uint16_t back = damage / m.param;
    applyHit(atk.hp, back ? back : 1, def.dealt);
  }
  if (m.effect == EF_DRAIN && m.param > 0) gain(atk, (uint32_t)damage * m.param / 100);
  if (m.effect == EF_RECHARGE) me.recharge = true;

  if (m.ailment == AIL_NONE || def.hp == 0 || chanceRoll(battle, luck, salt + 5) >= m.ailChance) return;
  BattleSide &foe = def.side;
  auto isType = [&](uint8_t t) { return def.stats.type1 == t || def.stats.type2 == t; };
  if (m.ailment == AIL_CONFUSE) {
    if (!foe.confuseTurns) { foe.confuseTurns = 2 + chanceRoll(battle, luck, salt + 6) % 3; note = NOTE_CONFUSED; }
  } else if (foe.ailment == AIL_NONE) {
    if ((m.ailment == AIL_BURN && isType(TYPE_FIRE)) || (m.ailment == AIL_FREEZE && isType(TYPE_ICE)) ||
        (m.ailment == AIL_POISON && isType(TYPE_POISON)) || (m.ailment == AIL_PARA && isType(TYPE_ELECTRIC)))
      return;
    foe.ailment = m.ailment;
    if (m.ailment == AIL_SLEEP) foe.ailTurns = 2 + chanceRoll(battle, luck, salt + 6) % 3;
    if (m.ailment == AIL_PARA) note = NOTE_PARALYZED;
    if (m.ailment == AIL_BURN) note = NOTE_BURNED;
    if (m.ailment == AIL_POISON) note = NOTE_POISONED;
  }
}

void chip(Fighter &f, Fighter &other) {
  if (f.hp == 0 || (f.side.ailment != AIL_BURN && f.side.ailment != AIL_POISON)) return;
  applyHit(f.hp, f.maxHp / 16 ? f.maxHp / 16 : 1, other.dealt);
}

uint8_t enemyChoice(const BattleRuntime &battle, uint8_t luck) {
  uint8_t n = 0;
  while (n < MOVE_SLOTS && battle.enemySide.moves[n]) n++;
  return n ? battle.enemySide.moves[chanceRoll(battle, luck, 90) % n] : 0;
}

int priorityOf(uint8_t mv) {
  return mv && mv < MOVE_COUNT && MOVE_TBL[mv].effect == EF_PRIORITY ? MOVE_TBL[mv].param : 0;
}

// A turn where either side has moves: the player's action against the enemy's move.
void movesTurn(BattleRuntime &battle, BattleAction action, uint8_t luck, uint8_t slot,
               BattleTurnResult &turn) {
  const uint8_t mine = action == BATTLE_MOVE && slot < MOVE_SLOTS ? battle.playerSide.moves[slot] : 0;
  const uint8_t theirs = enemyChoice(battle, luck);
  Fighter me = { battle.player, battle.playerSide, battle.playerHp, battle.playerMaxHp, battle.playerDamageTotal };
  Fighter foe = { battle.enemy, battle.enemySide, battle.enemyHp, battle.enemyMaxHp, battle.enemyDamageTotal };

  const bool dodge = action == BATTLE_DODGE && theirs && MOVE_TBL[theirs].cat != MC_STATUS;
  auto enemyTurn = [&]() {
    if (dodge && luck < 85) {
      turn.playerDodged = true;
      battle.counterReady = true;
      turn.counterReady = true;
      turn.enemyMove = theirs;
      turn.enemyNote = NOTE_MISSED;
      return;
    }
    turn.playerGuarded = action == BATTLE_REST;
    uint16_t healed = 0;
    useMove(battle, foe, me, theirs, 99 - luck, 40, false, action == BATTLE_REST ? 70 : 100, dodge,
            turn.enemyDamage, healed, turn.enemyNote, turn.enemyMove);
  };
  auto myTurn = [&]() {
    if (action != BATTLE_MOVE) return;
    const bool boosted = battle.counterReady && mine < MOVE_COUNT && MOVE_TBL[mine].cat != MC_STATUS;
    useMove(battle, me, foe, mine, luck, 10, boosted, 100, false,
            turn.playerDamage, turn.playerHeal, turn.playerNote, turn.playerMove);
    if (boosted && turn.playerDamage) { turn.counterUsed = true; battle.counterReady = false; }
    turn.playerTypePct = mine && mine < MOVE_COUNT ? effectVs(MOVE_TBL[mine].type, battle.enemy) : 100;
  };

  const int pa = priorityOf(mine), pb = priorityOf(theirs);
  const bool enemyFirst = action == BATTLE_MOVE &&
      (pa != pb ? pb > pa : speedOf(battle.enemy, battle.enemySide) > speedOf(battle.player, battle.playerSide));
  if (enemyFirst) { enemyTurn(); myTurn(); }
  else { myTurn(); enemyTurn(); }

  chip(me, foe);
  chip(foe, me);
}
}  // namespace

uint8_t battleTypeEffectPct(uint8_t attackType, uint8_t defendType1, uint8_t defendType2) {
  return effectPctFor(attackType, defendType1, defendType2);
}

bool canStartWildBattle(bool isEgg, bool sleeping, uint8_t ceremony) {
  return !isEgg && !sleeping && ceremony == 0;
}

uint8_t wildLevelFor(uint8_t petLevel, uint8_t luckRoll) {
  int base = (int)(petLevel ? petLevel : 1);
  int delta;
  if (luckRoll < 55) delta = (int)(luckRoll % 3) - 1;       // -1..+1, most common
  else if (luckRoll < 85) delta = -2 - (int)(luckRoll % 3); // -2..-4, fair catch-up fights
  else delta = 2 + (int)(luckRoll % 2);                     // +2..+3, occasional danger
  int level = base + delta;
  if (level < 1) level = 1;
  return level > 100 ? 100 : (uint8_t)level;
}

static bool wildTypePreferred(uint8_t type1, uint8_t type2, uint8_t phase) {
  auto has = [&](uint8_t t) { return type1 == t || type2 == t; };
  switch (phase) {
    case 0: return has(TYPE_GRASS) || has(TYPE_FLYING) || has(TYPE_NORMAL) || has(TYPE_BUG);
    case 2: return has(TYPE_WATER) || has(TYPE_FLYING) || has(TYPE_FIRE);
    case 3: return has(TYPE_GHOST) || has(TYPE_POISON) || has(TYPE_BUG);
    default: return true;
  }
}

// Any species can turn up, so all of them can be caught: legendaries rarely,
// rare species and evolved forms less often than the rest. The time of day
// still favours some types.
int16_t pickWildSpecies(uint8_t roll, uint8_t phase, uint16_t pick) {
  int16_t pool[DEX_COUNT];
  int count = 0;
  const uint8_t r = roll % 100;
  const uint8_t target = r < 3 ? R_LEGENDARIO : r < 23 ? R_RARO : r < 43 ? R_EVO : R_COMUN;

  auto fill = [&](bool prefer) {
    count = 0;
    for (int16_t dex = 1; dex <= DEX_COUNT; dex++) {
      const DexEntry &entry = DEX_TBL[dex];
      if (entry.rarity != target) continue;
      if (prefer && !wildTypePreferred(entry.type1, entry.type2, phase)) continue;
      pool[count++] = dex;
    }
  };

  fill(true);
  if (count == 0) fill(false);
  return count > 0 ? pool[pick % count] : 1;  // the roll alone cannot reach past 100
}

BattleStats wildBattleStats(int16_t dex, uint8_t level) {
  if (dex < 1 || dex > DEX_COUNT) dex = 1;
  const DexEntry &entry = DEX_TBL[dex];
  uint8_t lvl = level ? level : 1;
  BattleStats stats = {};
  stats.hp = 0;
  stats.atk = entry.bAtk + lvl;
  stats.def = entry.bDef + lvl;
  stats.spe = entry.bSpe + lvl;
  stats.level = lvl;
  stats.type1 = entry.type1;
  stats.type2 = entry.type2;
  return stats;
}

BattleRuntime beginBattleRuntime(const BattleStats &player, const BattleStats &enemy) {
  BattleRuntime battle = {};
  battle.player = player;
  battle.enemy = enemy;
  battle.playerMaxHp = turnHpFor(player);
  battle.enemyMaxHp = turnHpFor(enemy);
  battle.playerHp = battle.playerMaxHp;
  battle.enemyHp = battle.enemyMaxHp;
  battle.restUsesLeft = 2;
  battle.counterReady = false;
  return battle;
}

BattleTurnResult stepBattle(BattleRuntime &battle, BattleAction action, uint8_t luckRoll, uint8_t slot) {
  BattleTurnResult turn = {};
  if (finished(battle)) {
    turn.battleEnded = true;
    turn.playerWon = winner(battle);
    return turn;
  }

  uint8_t luck = clampedLuck(luckRoll);
  turn.playerTypePct = battleTypeEffectPct(battle.player.type1, battle.enemy.type1, battle.enemy.type2);
  turn.enemyTypePct = battleTypeEffectPct(battle.enemy.type1, battle.player.type1, battle.player.type2);
  if (action == BATTLE_REST && battle.restUsesLeft == 0) {
    turn.playerRested = true;
    turn.restFailed = true;
    return turn;
  }

  battle.round++;

  if (action == BATTLE_REST) {
    turn.playerRested = true;
    battle.restUsesLeft--;
    uint16_t heal = (uint16_t)((uint32_t)battle.playerMaxHp * 28 / 100);
    if (heal < 6) heal = 6;
    uint16_t missing = battle.playerMaxHp - battle.playerHp;
    turn.playerHeal = heal > missing ? missing : heal;
    battle.playerHp += turn.playerHeal;
  }

  if (battle.playerSide.moves[0] || battle.enemySide.moves[0]) {
    movesTurn(battle, action, luck, slot, turn);
    turn.battleEnded = finished(battle);
    turn.playerWon = turn.battleEnded ? winner(battle) : false;
    return turn;
  }

  if (isAttackAction(action)) {
    uint8_t dodgeChance = enemyDodgeChance(battle, action);
    turn.enemyDodged = ((uint16_t)luck + battle.enemy.spe / 2) % 100 < dodgeChance;
    if (!turn.enemyDodged) {
      turn.counterUsed = battle.counterReady;
      turn.playerDamage = cappedTurnDamage(battle.player, battle.enemy, battle.enemyMaxHp,
                                           luck, battle.counterReady, attackPowerPct(action));
      battle.counterReady = false;
      applyHit(battle.enemyHp, turn.playerDamage, battle.playerDamageTotal);
    }
  }

  bool enemyActs = battle.enemyHp > 0 && (!turn.enemyDodged || action == BATTLE_ATTACK_HEAVY);
  if (enemyActs) {
    uint16_t enemyHit = cappedTurnDamage(battle.enemy, battle.player, battle.playerMaxHp, 99 - luck, false, 100);
    if (action == BATTLE_DODGE) {
      if (luck < 85) {
        turn.playerDodged = true;
        battle.counterReady = true;
        turn.counterReady = true;
        enemyHit = 0;
      } else {
        enemyHit = enemyHit > 2 ? enemyHit / 3 : 1;
      }
    } else if (action == BATTLE_ATTACK_QUICK) {
      turn.quickGuard = true;
      enemyHit = (uint16_t)((uint32_t)enemyHit * 85 / 100);
      if (enemyHit == 0) enemyHit = 1;
    } else if (action == BATTLE_ATTACK_HEAVY) {
      turn.heavyRisk = true;
      enemyHit = (uint16_t)((uint32_t)enemyHit * 120 / 100);
      if (enemyHit == 0) enemyHit = 1;
    } else if (action == BATTLE_REST) {
      turn.playerGuarded = true;
      enemyHit = (uint16_t)((uint32_t)enemyHit * 70 / 100);
      if (enemyHit == 0) enemyHit = 1;
    }
    if (enemyHit > 0) {
      turn.enemyDamage = enemyHit;
      applyHit(battle.playerHp, turn.enemyDamage, battle.enemyDamageTotal);
    }
  }

  turn.battleEnded = finished(battle);
  turn.playerWon = turn.battleEnded ? winner(battle) : false;
  return turn;
}

BattleResult resolveBattle(const BattleStats &player,
                           const BattleStats &enemy,
                           const BattleOptions &options) {
  BattleResult result = {};
  result.playerHpLeft = hpFor(player);
  result.enemyHpLeft = hpFor(enemy);

  const uint8_t luck = clampedLuck(options.luckRoll);
  const bool playerFirst = player.spe == enemy.spe ? luck >= 50 : player.spe > enemy.spe;
  const uint16_t playerHit = damageFor(player, enemy, luck);
  const uint16_t enemyHit = damageFor(enemy, player, 99 - luck);

  for (uint8_t round = 0; round < MAX_BATTLE_ROUNDS; round++) {
    result.rounds = round + 1;
    if (playerFirst) {
      applyHit(result.enemyHpLeft, playerHit, result.playerDamage);
      if (result.enemyHpLeft == 0) break;
      applyHit(result.playerHpLeft, enemyHit, result.enemyDamage);
      if (result.playerHpLeft == 0) break;
    } else {
      applyHit(result.playerHpLeft, enemyHit, result.enemyDamage);
      if (result.playerHpLeft == 0) break;
      applyHit(result.enemyHpLeft, playerHit, result.playerDamage);
      if (result.enemyHpLeft == 0) break;
    }
  }

  if (result.enemyHpLeft == 0) {
    result.playerWon = true;
  } else if (result.playerHpLeft == 0) {
    result.playerWon = false;
  } else if (result.enemyHpLeft != result.playerHpLeft) {
    result.playerWon = result.enemyHpLeft < result.playerHpLeft;
  } else {
    result.playerWon = playerFirst;
  }

  return result;
}
