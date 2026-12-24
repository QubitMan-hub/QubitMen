// Keeps track of which stored results were used, so each one is used once.
// Flash wears out if written too often, so we RESERVE 16 results at a time:
// flash only learns "everything below 32 is gone". After a power cut up to
// 16 results are skipped, but none is ever used twice by mistake.
#pragma once
#include <stdint.h>

const uint8_t SHOT_TABLES = 12;  // 4 Mind-Meld settings + 2 x 4 Spy Check settings
const uint8_t SHOT_BLOCK = 16;

struct ShotBook {
  uint32_t next[SHOT_TABLES] = {0};      // how many were used, ever
  uint32_t reserved[SHOT_TABLES] = {0};  // what flash says

  void load(const uint32_t* stored) {
    for (int i = 0; i < SHOT_TABLES; i++) next[i] = reserved[i] = stored[i];
  }
  // True once every stored result was used: from now on they repeat.
  bool repeating(uint8_t table, uint16_t shots) const { return next[table] >= shots; }

  // Returns the shot number. Sets mustSave when `reserved` has to go to flash first.
  uint16_t take(uint8_t table, uint16_t shots, bool& mustSave) {
    mustSave = next[table] >= reserved[table];
    if (mustSave) reserved[table] = next[table] + SHOT_BLOCK;
    return (uint16_t)(next[table]++ % shots);
  }
};
