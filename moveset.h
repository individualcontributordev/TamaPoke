#pragma once
#include <stdint.h>
#include "moves.h"

// Which moves a species knows at a level. No hardware, so tests can use it.

constexpr uint8_t MOVE_SLOTS = 4;
constexpr uint8_t TM_LEVEL = 40;  // moves with no natural level open up here

// The level at which `dex` may first use its i-th learnset entry.
uint8_t moveUnlockLevel(int16_t dex, uint8_t i);
bool speciesLearnsByLevel(int16_t dex, uint8_t move);
// The best four for a wild Pokemon, or a pet that never had moves saved.
// Unused slots are 0; a species with nothing to use gets STRUGGLE.
void movesForLevel(int16_t dex, uint8_t level, uint8_t out[MOVE_SLOTS]);
