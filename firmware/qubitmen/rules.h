// The rules of both games. Plain C++, no Arduino calls, tested on a computer.
#pragma once
#include <stdint.h>

enum Bot : uint8_t { ALLY = 0, BO = 1, EVE = 2 };
static const char* const BOT_NAMES[3] = {"Ally", "Bo", "Eve"};

// ---------- Mind-Meld (the GHZ / Mermin game) ----------
// Setting 0=XXX 1=XYY 2=YXY 3=YYX. Letters are for Ally, Bo, Eve.
inline char meldLetter(uint8_t setting, uint8_t bot) {
  static const char Q[4][4] = {"XXX", "XYY", "YXY", "YYX"};
  return Q[setting & 3][bot % 3];
}

// The team wins if the XOR of the answers is 0 for XXX and 1 for the others.
inline bool meldWin(uint8_t setting, uint8_t ally, uint8_t bo, uint8_t eve) {
  uint8_t parity = (ally ^ bo ^ eve) & 1;
  return parity == ((setting & 3) == 0 ? 0 : 1);
}

// ---------- Spy Check (BBM92 with an entangled pair) ----------
// Setting = basisA * 2 + basisB, with Z = 0 and X = 1.
inline uint8_t spyBasis(uint8_t setting, uint8_t bot) {
  return bot == ALLY ? (setting >> 1) & 1 : setting & 1;
}
inline bool spySameBasis(uint8_t setting) {
  return spyBasis(setting, ALLY) == spyBasis(setting, BO);
}
// More than 11 percent errors among the compared bits: throw the key away.
// A spy in the middle causes about 25 percent, a normal chip only a few.
inline bool spyAlarm(uint16_t compared, uint16_t errors) {
  return (uint32_t)errors * 100 > (uint32_t)compared * 11;
}

// ---------- Character, taken from the measured numbers of the qubit ----------
inline float clampf(float v, float lo, float hi) { return v < lo ? lo : v > hi ? hi : v; }

// T1 is how long the qubit holds its energy: short T1, falls asleep sooner.
inline uint32_t sleepAfterMs(float t1_us) { return (uint32_t)(1000 * clampf(t1_us, 30, 400)); }
// T2 is how long it stays in step: short T2, moods change more often.
inline uint32_t moodEveryMs(float t2_us) { return (uint32_t)(1000 * clampf(t2_us / 4, 10, 90)); }
// Readout error is how often a 0 is read as a 1. Same chance that the bot
// "fibs" about which pad you touched. It never changes an answer in a game.
inline bool fibs(float readout_error, uint32_t random32) {
  return (random32 % 10000) < (uint32_t)(clampf(readout_error, 0, 1) * 10000);
}
