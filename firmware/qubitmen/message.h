// The small radio message, and how it is packed into 16 bytes.
// Plain C++, no Arduino calls, tested on a computer.
#pragma once
#include <stdint.h>
#include <stddef.h>

const uint8_t MSG_VERSION = 1;  // raise this when the layout changes
const size_t MSG_SIZE = 16;

enum MsgType : uint8_t {
  M_HELLO,   // every second: a = flags, shot = fingerprint of the stored results
  M_START,   // someone wants to play: a = 0 Mind-Meld, 1 Spy Check
  M_QUIT,    // someone wants to stop
  M_PREP,    // leader: get ready for this round
  M_READY,   // bot: I am ready (Eve before Spy Check: b = 1 if she sits between)
  M_ASK,     // leader: a = setting, b = 1 if results repeat, shot = which result
  M_ANSWER,  // bot: b = my bit
  M_RESULT,  // leader: a = outcome flags, shot = two scores
  M_DONE,    // leader: final scores
  M_STOP,    // leader: a = reason, b = bots it is about (bit mask)
  M_TYPES
};

struct Msg {
  uint8_t type = 0, from = 0;
  uint16_t seq = 0;    // counts every message a bot sends
  uint16_t game = 0;   // random number of this game
  uint8_t mode = 0, round = 0, a = 0, b = 0;
  uint16_t shot = 0;
};

inline uint8_t msgChecksum(const uint8_t* p) {
  uint8_t sum = 0x5A;
  for (size_t i = 0; i < MSG_SIZE - 1; i++) sum = (uint8_t)((sum << 1 | sum >> 7) ^ p[i]);
  return sum;
}

inline void packMsg(const Msg& m, uint8_t* p) {
  p[0] = 'Q'; p[1] = 'M'; p[2] = MSG_VERSION;
  p[3] = m.type; p[4] = m.from;
  p[5] = m.seq & 255; p[6] = m.seq >> 8;
  p[7] = m.game & 255; p[8] = m.game >> 8;
  p[9] = m.mode; p[10] = m.round; p[11] = m.a; p[12] = m.b;
  p[13] = m.shot & 255; p[14] = m.shot >> 8;
  p[15] = msgChecksum(p);
}

// Returns false for anything that is not a clean message from a QubitMan.
inline bool unpackMsg(const uint8_t* p, size_t len, Msg& m) {
  if (p == nullptr || len != MSG_SIZE) return false;
  if (p[0] != 'Q' || p[1] != 'M' || p[2] != MSG_VERSION) return false;
  if (p[3] >= M_TYPES || p[4] > 2 || p[15] != msgChecksum(p)) return false;
  m.type = p[3]; m.from = p[4];
  m.seq = p[5] | p[6] << 8;
  m.game = p[7] | p[8] << 8;
  m.mode = p[9]; m.round = p[10]; m.a = p[11]; m.b = p[12];
  m.shot = p[13] | p[14] << 8;
  return true;
}

// True if `seq` is new. A big jump means the sender was restarted: also fine.
inline bool isFresh(uint16_t seq, uint16_t last) {
  int16_t step = (int16_t)(seq - last);
  return step > 0 || step < -32;
}
