// How the games run between the bots. Plain C++, no Arduino calls: the test
// program plays whole games with three of these and a radio that loses packets.
//
// One bot leads: the first of Ally, Bo, Eve that is switched on. Both games
// need Ally, so in practice Ally leads. Every round goes like this:
//   leader PREP  -> everybody READY
//   leader ASK   -> everybody ANSWER   (the shot number is chosen only now)
//   leader RESULT
// The leader repeats its last message until it has all replies, and a bot that
// hears a message again simply repeats its reply. So a lost packet only costs time,
// unless a bot is not heard at all for four seconds: then the game stops.
#pragma once
#include <stdint.h>
#include "message.h"
#include "quantum_data.h"
#include "rules.h"

const uint8_t MELD_ROUNDS = 10;  // people play 10, then the bots play 10
const uint8_t SPY_ROUNDS = 60;   // about half can be compared

enum Mode : uint8_t { MELD_PEOPLE, MELD_BOTS, SPY };
enum Phase : uint8_t { PH_IDLE, PH_MENU, PH_CALLING, PH_READY, PH_QUESTION, PH_ANSWERED, PH_RESULT, PH_DONE, PH_STOPPED };
enum StopReason : uint8_t { STOP_MISSING, STOP_LOST, STOP_SLOW, STOP_USER, STOP_DATA, STOP_TWIN };

// Flags in the `a` byte of a RESULT or DONE message.
const uint8_t OUT_WIN = 1;       // Mind-Meld: round won.  Spy Check: answers agree
const uint8_t OUT_COMPARED = 2;  // Spy Check: same basis, so the answers count
const uint8_t OUT_ALARM = 4;     // Spy Check: too many errors

// What the game needs from the bot it runs on.
struct World {
  virtual void send(Msg& m) = 0;
  virtual uint32_t random() = 0;
  virtual uint16_t takeShot(uint8_t table, bool& repeating) = 0;
};

// A short number that differs when the stored results differ. All bots must
// hold the same results, or "the same shot" would mean nothing.
inline uint16_t dataFingerprint() {
  uint32_t h = 2166136261u;
  for (const char* p = QM_SOURCE QM_JOB QM_DATE; *p; p++) h = (h ^ (uint8_t)*p) * 16777619u;
  for (uint8_t s = 0; s < 4; s++)
    for (uint16_t i = 0; i < 128; i++) {
      h = (h ^ qmGhz(s, i)) * 16777619u;
      h = (h ^ qmPair(0, s >> 1, s & 1, i) ^ (qmPair(1, s >> 1, s & 1, i) << 2)) * 16777619u;
    }
  return (uint16_t)(h ^ (h >> 16));
}

class Game {
 public:
  // What the screen shows. Only read these from outside.
  Phase phase = PH_IDLE;
  Mode mode = MELD_PEOPLE;
  uint8_t round = 0;
  char letter = 'X';         // my question
  uint8_t answer = 0;        // my bit
  uint8_t outcome = 0;       // OUT_ flags
  uint8_t score[2] = {0, 0}; // Mind-Meld: people, bots.  Spy Check: compared, errors
  bool mustTap = false;      // waiting for a person to tap me
  bool repeating = false;    // the stored results ran out
  bool twin = false;         // another bot has my name
  bool wrongData = false;    // another bot holds different results
  uint8_t stopReason = 0, stopBots = 0;
  uint8_t neighbours = 0;    // sent with HELLO: bit 0 left, bit 1 right
  bool news = false;         // another bot just met or lost a neighbour

  void begin(World* w, uint8_t name, uint32_t now) {
    world = w; me = name; data = dataFingerprint();
    seq = (uint16_t)w->random();
    helloAt = now + 200;
  }
  bool playing() const { return phase >= PH_READY && phase <= PH_RESULT; }
  // Four seconds without a word: gone. In a game each bot speaks about three times a second.
  bool present(uint8_t bot, uint32_t now) const {
    return bot == me || (heard[bot] && now - lastHeard[bot] < 4000);
  }
  uint8_t presentMask(uint32_t now) const {
    uint8_t mask = 0;
    for (uint8_t i = 0; i < 3; i++) if (present(i, now)) mask |= 1 << i;
    return mask;
  }

  // ----- things that happen -----

  void receive(const Msg& m, uint32_t now) {
    if (m.from > 2) return;
    if (m.from == me) { twin = true; twinAt = now; return; }
    if (present(m.from, now) && !isFresh(m.seq, lastSeq[m.from])) return;
    heard[m.from] = true;
    lastHeard[m.from] = now;
    lastSeq[m.from] = m.seq;
    if (m.type == M_HELLO) {
      dataOf[m.from] = m.shot;
      if (m.a != neighboursOf[m.from]) news = true;
      neighboursOf[m.from] = m.a;
      wrongData = false;
      for (uint8_t i = 0; i < 3; i++)
        if (i != me && present(i, now) && dataOf[i] != data) wrongData = true;
    }
    else if (isForLeader(m.type)) { if (leader(now) == me) lead(m, now); }
    else if (m.from == leader(now)) follow(m, now);
  }

  // A tap: head = 0, belly = 1. Returns false if the game had no use for it.
  bool tap(uint8_t bit, uint32_t now) {
    switch (phase) {
      case PH_MENU:
        wanted = bit; phase = PH_CALLING; phaseAt = now; callAt = now;
        return true;
      case PH_READY:
        if (!mustTap) return true;
        mustTap = false; readyBit = bit;
        reply(M_READY, readyBit, now);
        return true;
      case PH_QUESTION:
        if (mode == MELD_PEOPLE) giveAnswer(bit, now);
        return true;
      case PH_DONE: case PH_STOPPED:
        phase = PH_IDLE;
        return true;
      case PH_IDLE: return false;
      default: return true;
    }
  }

  // True while a touch is a choice or an answer: then it counts at once, even
  // if the finger stays there. Otherwise a slow finger would stop the game.
  bool wantsPress() const {
    return phase == PH_MENU || phase == PH_DONE || phase == PH_STOPPED || (phase == PH_READY && mustTap) ||
           (phase == PH_QUESTION && mode == MELD_PEOPLE);
  }

  // Belly held for two seconds: open the menu, or stop the game.
  void hold(uint32_t now) {
    if (playing()) reply(M_QUIT, 0, now);
    else { phase = phase == PH_MENU ? PH_IDLE : PH_MENU; phaseAt = now; }
  }

  void tick(uint32_t now) {
    if (twin && now - twinAt > 4000) twin = false;  // it is gone, or has a new name
    if ((int32_t)(now - helloAt) >= 0) {
      helloAt = now + (playing() ? 250 : 1000) + world->random() % 200;
      Msg m;
      m.type = M_HELLO; m.a = neighbours; m.shot = data;
      transmit(m);
    }
    if (phase == PH_CALLING && (int32_t)(now - callAt) >= 0) {
      callAt = now + 300;
      reply(M_START, 0, now, wanted);
    }
    if (phase == PH_QUESTION && mode != MELD_PEOPLE && (int32_t)(now - answerAt) >= 0) giveAnswer(answer, now);

    uint32_t age = now - phaseAt;
    if (phase == PH_MENU && age > 10000) phase = PH_IDLE;
    if (phase == PH_CALLING && age > 3000) stopped(STOP_MISSING, 1, now);
    if (phase == PH_DONE && age > 20000) phase = PH_IDLE;
    if (phase == PH_STOPPED && age > 5000) phase = PH_IDLE;
    if (playing() && step == L_NONE && now - leaderAt > 6000) stopped(STOP_LOST, 1, now);  // the leader fell silent
    leadTick(now);
  }

 private:
  enum Step : uint8_t { L_NONE, L_PREP, L_ASK, L_RESULT, L_END };

  World* world = nullptr;
  uint8_t me = 0;
  uint16_t data = 0, seq = 0;
  bool heard[3] = {false, false, false};
  uint32_t lastHeard[3] = {0, 0, 0};
  uint16_t lastSeq[3] = {0, 0, 0}, dataOf[3] = {0, 0, 0};
  uint8_t neighboursOf[3] = {0, 0, 0};
  uint32_t helloAt = 0, phaseAt = 0, callAt = 0, answerAt = 0, leaderAt = 0, twinAt = 0;
  uint8_t wanted = 0, readyBit = 0;
  uint16_t game = 0, finished = 0;                    // number of this game, and of the last one that ended
  int prepared = -1, asked = -1, shown = -1;          // rounds already handled, so repeats do no harm

  // Only used by the leader:
  Step step = L_NONE;
  Msg current;            // the message that is repeated until all have replied
  uint8_t need = 0, got = 0, bits[3] = {0, 0, 0}, spy = 0, setting = 0;
  uint32_t stepAt = 0, resendAt = 0;

  static bool isForLeader(uint8_t t) { return t == M_START || t == M_QUIT || t == M_READY || t == M_ANSWER; }

  uint8_t leader(uint32_t now) const {
    for (uint8_t i = 0; i < 3; i++) if (present(i, now)) return i;
    return me;
  }
  void transmit(Msg& m) { m.from = me; m.seq = ++seq; world->send(m); }

  // ----- every bot, also the leader -----

  void reply(uint8_t type, uint8_t bit, uint32_t now, uint8_t a = 0) {
    Msg m;
    m.type = type; m.game = game; m.mode = mode; m.round = round; m.a = a; m.b = bit; m.from = me;
    if (leader(now) == me) lead(m, now);
    else transmit(m);
  }

  void giveAnswer(uint8_t bit, uint32_t now) {
    answer = bit;
    phase = PH_ANSWERED; phaseAt = now;
    if (isPlayer()) reply(M_ANSWER, bit, now);
  }
  bool isPlayer() const { return mode != SPY || me != EVE; }  // in Spy Check Eve only listens

  void stopped(uint8_t why, uint8_t bots, uint32_t now) {
    phase = PH_STOPPED; phaseAt = now; stopReason = why; stopBots = bots; mustTap = false;
  }

  void follow(const Msg& m, uint32_t now) {
    if (m.game == finished) return;  // an echo of a game that is over
    if (m.type == M_PREP || m.type == M_ASK) {
      if (m.game != game || !playing()) {  // a new game starts
        game = m.game;
        prepared = asked = shown = -1;
        score[0] = score[1] = outcome = 0;
        repeating = false;
      }
    } else if (m.type != M_STOP && m.game != game) return;

    leaderAt = now;
    int key = m.mode * 256 + m.round;
    if (m.type == M_PREP) {
      if (key != prepared) {
        prepared = key;
        mode = (Mode)m.mode; round = m.round; readyBit = 0;
        mustTap = round == 0 && (mode == MELD_PEOPLE || (mode == SPY && me == EVE));
        phase = PH_READY; phaseAt = now;
      }
      if (!mustTap) reply(M_READY, readyBit, now);
    } else if (m.type == M_ASK) {
      if (key != asked) {
        asked = key;
        mode = (Mode)m.mode; round = m.round; mustTap = false;
        if (m.b) repeating = true;
        if (mode == SPY) {
          letter = spyBasis(m.a, me) ? 'X' : 'Z';
          answer = qmPair(m.a >> 2, m.a >> 1 & 1, m.a & 1, m.shot) >> (me & 1) & 1;
          answerAt = now + (me == BO ? 150 : 60);
        } else {
          letter = meldLetter(m.a, me);
          // In the people's rounds `answer` stays empty until somebody taps.
          answer = mode == MELD_BOTS ? qmGhz(m.a, m.shot) >> me & 1 : 0;
          answerAt = now + (me == ALLY ? 1300 : me == EVE ? 2000 : 3200);  // Ally first, Bo last
        }
        phase = PH_QUESTION; phaseAt = now;
      } else if (phase == PH_ANSWERED && isPlayer()) reply(M_ANSWER, answer, now);  // it got lost
    } else if (m.type == M_RESULT || m.type == M_DONE) {
      score[0] = m.shot & 255; score[1] = m.shot >> 8;
      outcome = m.a;
      if (m.type == M_DONE) {
        finished = m.game;
        repeating = m.b;
        mode = (Mode)m.mode;
        phase = PH_DONE; phaseAt = now;
      } else if (key != shown) {
        shown = key;
        phase = PH_RESULT; phaseAt = now;
      }
    } else if (m.type == M_STOP) {
      finished = m.game;
      stopped(m.a, m.b, now);
    }
  }

  // ----- only the leader -----

  void announce(uint8_t type, uint8_t a, uint8_t b, uint16_t shot, Step s, uint32_t now) {
    current = Msg();
    current.type = type; current.game = game_; current.mode = mode_; current.round = round_;
    current.a = a; current.b = b; current.shot = shot;
    step = s; stepAt = now; got = 0;
    resendAt = now + 250;
    transmit(current);
    follow(current, now);  // the leader plays too
  }
  uint16_t game_ = 0;  // the leader's own copy, because follow() changes the shown one
  uint8_t mode_ = 0, round_ = 0, points[2] = {0, 0};

  void prepare(uint32_t now) {
    need = mode_ != SPY ? 7 : round_ == 0 && present(EVE, now) ? 7 : 3;
    announce(M_PREP, 0, 0, 0, L_PREP, now);
  }

  void lead(const Msg& m, uint32_t now) {
    if (m.type == M_START) {
      if (step != L_NONE) return;
      uint8_t want = m.a ? 3 : 7, missing = want & ~presentMask(now);
      do game_ = (uint16_t)world->random(); while (game_ == finished || game_ == game);
      mode_ = m.a ? SPY : MELD_PEOPLE;
      round_ = 0; points[0] = points[1] = 0; spy = 0;
      // Two bots with the leader's name would both lead, and the game would hang.
      if (twin) announce(M_STOP, STOP_TWIN, 1 << me, 0, L_END, now);
      else if (missing) announce(M_STOP, STOP_MISSING, missing, 0, L_END, now);
      else if (wrongData) announce(M_STOP, STOP_DATA, 0, 0, L_END, now);
      else prepare(now);
      return;
    }
    if (step == L_NONE || step == L_END) return;
    if (m.type == M_QUIT) { announce(M_STOP, STOP_USER, 0, 0, L_END, now); return; }
    if (m.game != game_ || m.mode != mode_ || m.round != round_) return;  // too late
    if (m.type == M_READY && step == L_PREP) {
      got |= 1 << m.from;
      if (mode_ == SPY && round_ == 0 && m.from == EVE) spy = m.b & 1;
    }
    if (m.type == M_ANSWER && step == L_ASK) {
      got |= 1 << m.from;
      bits[m.from] = m.b & 1;
    }
  }

  // Spy Check hurries, but stays a moment when the answers differ.
  uint32_t showResultMs() const {
    if (mode_ != SPY) return 3000;
    return (current.a & (OUT_COMPARED | OUT_WIN)) == OUT_COMPARED ? 800 : 200;
  }

  void leadTick(uint32_t now) {
    if (step == L_NONE) return;
    if ((int32_t)(now - resendAt) >= 0) { resendAt = now + 250; transmit(current); leaderAt = now; }

    bool all = (got & need) == need;
    if (step == L_PREP || step == L_ASK) {
      uint8_t gone = need & ~presentMask(now);
      if (gone) { announce(M_STOP, STOP_LOST, gone, 0, L_END, now); return; }
      if (now - stepAt > 120000) { announce(M_STOP, STOP_SLOW, need & ~got, 0, L_END, now); return; }
    }
    // Before the bots' own rounds, leave time to read "now we play".
    bool explained = mode_ == MELD_PEOPLE || round_ > 0 || now - stepAt > 3500;
    if (step == L_PREP && all && explained) {
      // Everybody is ready. Only now draw the question and take a stored result.
      bool old = false;
      uint16_t shot = 0;
      setting = world->random() >> 7 & 3;
      if (mode_ == SPY) setting |= spy << 2;
      if (mode_ != MELD_PEOPLE) shot = world->takeShot(mode_ == SPY ? 4 + setting : setting, old);
      need = mode_ == SPY ? 3 : 7;
      announce(M_ASK, setting, old, shot, L_ASK, now);
    } else if (step == L_ASK && all) {
      uint8_t out = 0;
      if (mode_ == SPY) {
        if (bits[ALLY] == bits[BO]) out |= OUT_WIN;
        if (spySameBasis(setting)) {
          out |= OUT_COMPARED;
          points[0]++;
          if (!(out & OUT_WIN)) points[1]++;
        }
      } else if (meldWin(setting, bits[ALLY], bits[BO], bits[EVE])) {
        out = OUT_WIN;
        points[mode_ == MELD_BOTS]++;
      }
      announce(M_RESULT, out, 0, points[0] | points[1] << 8, L_RESULT, now);
    } else if (step == L_RESULT && now - stepAt > showResultMs()) {
      round_++;
      bool over = round_ >= (mode_ == SPY ? SPY_ROUNDS : MELD_ROUNDS);
      if (over && mode_ == MELD_PEOPLE) { mode_ = MELD_BOTS; round_ = 0; over = false; }
      if (!over) prepare(now);
      else announce(M_DONE, mode_ == SPY && spyAlarm(points[0], points[1]) ? OUT_ALARM : 0, repeating,
                    points[0] | points[1] << 8, L_END, now);
    } else if (step == L_END && now - stepAt > 1500) step = L_NONE;
  }
};
