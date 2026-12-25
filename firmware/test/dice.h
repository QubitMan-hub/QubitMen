// The same dice on every computer. rand() gives other numbers on Windows, Linux
// and macOS, so a test could pass on one of them and fail on another.
#pragma once
#include <stdint.h>

inline uint32_t diceState = 1;
inline uint32_t dice() {
  diceState ^= diceState << 13;
  diceState ^= diceState >> 17;
  diceState ^= diceState << 5;
  return diceState;
}
