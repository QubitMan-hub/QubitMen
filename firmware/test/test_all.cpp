// Tests that run on a normal computer. No bot needed.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <set>
#include <vector>
#include "../qubitmen/game.h"
#include "../qubitmen/shots.h"

static int failures = 0;
#define CHECK(x) do { if (!(x)) { printf("FAILED line %d: %s\n", __LINE__, #x); failures++; } } while (0)

void testRules() {
  const char* want[4] = {"XXX", "XYY", "YXY", "YYX"};
  for (int s = 0; s < 4; s++) {
    for (int b = 0; b < 3; b++) CHECK(meldLetter(s, b) == want[s][b]);
    int wins = 0;
    for (int v = 0; v < 8; v++) {
      bool win = meldWin(s, v & 1, v >> 1 & 1, v >> 2 & 1);
      CHECK(win == (((v ^ v >> 1 ^ v >> 2) & 1) == (s ? 1 : 0)));
      wins += win;
    }
    CHECK(wins == 4);
  }
  // Try all 64 plans three people can agree on. The best one wins 3 of 4.
  int best = 0;
  for (int plan = 0; plan < 64; plan++) {
    int wins = 0;
    for (int s = 0; s < 4; s++) {
      int bit[3];
      for (int b = 0; b < 3; b++) bit[b] = plan >> (2 * b + (meldLetter(s, b) == 'Y')) & 1;
      wins += meldWin(s, bit[0], bit[1], bit[2]);
    }
    if (wins > best) best = wins;
  }
  CHECK(best == 3);

  CHECK(spySameBasis(0) && !spySameBasis(1) && !spySameBasis(2) && spySameBasis(3));
  CHECK(spyBasis(2, ALLY) == 1 && spyBasis(2, BO) == 0);
  CHECK(!spyAlarm(0, 0) && !spyAlarm(30, 0) && !spyAlarm(30, 3) && spyAlarm(30, 4) && spyAlarm(30, 8));
  CHECK(sleepAfterMs(100) < sleepAfterMs(300) && moodEveryMs(40) < moodEveryMs(200));
  CHECK(!fibs(0, 0) && fibs(0.02f, 199) && !fibs(0.02f, 200));
}

void testMessages() {
  Msg m, n;
  m.type = M_ASK; m.from = BO; m.seq = 0xBEEF; m.game = 0x1234; m.mode = SPY; m.round = 59; m.a = 7; m.b = 1; m.shot = 2047;
  uint8_t p[MSG_SIZE + 4] = {0};
  packMsg(m, p);
  CHECK(unpackMsg(p, MSG_SIZE, n));
  CHECK(n.type == m.type && n.from == m.from && n.seq == m.seq && n.game == m.game && n.mode == m.mode &&
        n.round == m.round && n.a == m.a && n.b == m.b && n.shot == m.shot);
  for (size_t len = 0; len < MSG_SIZE + 4; len++) if (len != MSG_SIZE) CHECK(!unpackMsg(p, len, n));
  CHECK(!unpackMsg(nullptr, MSG_SIZE, n));
  for (size_t i = 0; i < MSG_SIZE * 8; i++) {  // any single flipped bit is noticed
    p[i / 8] ^= 1 << i % 8;
    CHECK(!unpackMsg(p, MSG_SIZE, n));
    p[i / 8] ^= 1 << i % 8;
  }
  srand(1);
  int accepted = 0;
  for (int i = 0; i < 100000; i++) {
    for (auto& b : p) b = rand();
    accepted += unpackMsg(p, rand() % (MSG_SIZE + 4), n);
  }
  CHECK(accepted == 0);
  CHECK(isFresh(5, 4) && !isFresh(4, 4) && !isFresh(3, 4) && isFresh(0, 65535) && isFresh(100, 9000));
}

void testShots() {
  ShotBook book;
  uint32_t flash[SHOT_TABLES] = {0};
  bool save;
  int writes = 0;
  std::set<int> seen;
  book.load(flash);
  for (int i = 0; i < QM_SHOTS; i++) {
    CHECK(!book.repeating(3, QM_SHOTS));
    seen.insert(book.take(3, QM_SHOTS, save));
    if (save) { writes++; memcpy(flash, book.reserved, sizeof flash); }
    CHECK(flash[3] > (uint32_t)i);  // flash always knows this one is gone
  }
  CHECK(seen.size() == QM_SHOTS && writes == QM_SHOTS / SHOT_BLOCK);
  CHECK(book.repeating(3, QM_SHOTS) && !book.repeating(2, QM_SHOTS));
  CHECK(book.take(3, QM_SHOTS, save) == 0);  // starts again from the first
  // Power cut: nothing that was used comes back.
  ShotBook a, b;
  uint32_t mem[SHOT_TABLES] = {0};
  a.load(mem);
  int last = 0;
  for (int i = 0; i < 21; i++) { last = a.take(0, QM_SHOTS, save); if (save) memcpy(mem, a.reserved, sizeof mem); }
  b.load(mem);
  CHECK(b.take(0, QM_SHOTS, save) > last);
}

// ---------- three bots and a radio that loses packets ----------

struct Room;
struct TestBot : World {
  Game g;
  ShotBook book;
  Room* room = nullptr;
  int id = 0, taps = 0;
  bool on = true;
  void send(Msg& m) override;
  uint32_t random() override { return (uint32_t)rand() << 16 ^ rand(); }
  uint16_t takeShot(uint8_t t, bool& old) override {
    old = book.repeating(t, QM_SHOTS);
    bool save;
    return book.take(t, QM_SHOTS, save);
  }
};
struct Room {
  TestBot bot[3];
  uint32_t now = 1000;
  int loss, asks = 0, mixed = 0;  // loss in percent
  struct Air { int to; uint32_t at; Msg m; };
  std::deque<Air> air;
  explicit Room(int lossPercent, std::vector<int> names = {ALLY, BO, EVE}) : loss(lossPercent) {
    for (int i = 0; i < 3; i++) { bot[i].id = i; bot[i].room = this; bot[i].g.begin(&bot[i], names[i], now); }
  }
  void run(uint32_t ms, int spyTap = 0) {
    for (uint32_t end = now + ms; now < end; now += 10) {
      std::deque<Air> due;
      due.swap(air);
      for (auto& a : due) if (bot[a.to].on) bot[a.to].g.receive(a.m, now);
      for (auto& b : bot) {
        if (!b.on) continue;
        b.g.tick(now);
        if (b.g.mustTap && rand() % 100 == 0) b.g.tap(spyTap, now);
        else if (b.g.phase == PH_QUESTION && b.g.mode == MELD_PEOPLE && rand() % 100 == 0) { b.g.tap(rand() & 1, now); b.taps++; }
      }
    }
  }
};
void TestBot::send(Msg& m) {
  uint8_t p[MSG_SIZE];
  packMsg(m, p);
  Msg n;
  CHECK(unpackMsg(p, MSG_SIZE, n));
  for (int i = 0; i < 3; i++) if (i != id && rand() % 100 >= room->loss) room->air.push_back({i, room->now, n});
}

void startGame(Room& r, int bot, int kind) {
  r.bot[bot].g.hold(r.now);
  CHECK(r.bot[bot].g.phase == PH_MENU);
  r.bot[bot].g.tap(kind, r.now);
}

void testGames() {
  for (int loss : {0, 10, 30}) {
    Room r(loss);
    r.run(4000);
    startGame(r, EVE, 0);  // any bot can start it
    r.run(400000);
    // Long finished: look at the scores each bot was told.
    for (auto& b : r.bot) {
      CHECK(b.g.phase == PH_IDLE && b.g.score[0] <= MELD_ROUNDS);
      CHECK(b.taps == MELD_ROUNDS);
      CHECK(b.g.score[0] == r.bot[0].g.score[0] && b.g.score[1] == r.bot[0].g.score[1]);
      CHECK(b.g.score[1] >= 7);  // stored results win about 95 percent
    }
    printf("  mind-meld, %2d%% packets lost: people %d, bots %d of %d\n", loss, r.bot[1].g.score[0], r.bot[1].g.score[1], MELD_ROUNDS);
    uint32_t used = 0;
    for (int t = 0; t < 4; t++) used += r.bot[ALLY].book.next[t];
    CHECK(used == MELD_ROUNDS);  // one stored result per round, whatever the radio does
  }
  for (int spy = 0; spy < 2; spy++) {
    int alarms = 0, games = 20;
    for (int i = 0; i < games; i++) {
      Room r(10);
      for (int t = 4; t < 12; t++) r.bot[ALLY].book.next[t] = i * 40;
      r.run(4000);
      startGame(r, BO, 1);
      while (r.bot[BO].g.phase != PH_DONE && r.now < 300000) r.run(100, spy);
      CHECK(r.bot[BO].g.phase == PH_DONE);
      CHECK(r.bot[BO].g.score[0] > 10 && r.bot[BO].g.score[0] < 50);
      alarms += (r.bot[BO].g.outcome & OUT_ALARM) != 0;
    }
    printf("  spy check, spy %s: alarm in %d of %d games\n", spy ? "present" : "absent", alarms, games);
    CHECK(spy ? alarms >= 16 : alarms <= 2);
  }
  { // Eve is switched off: Mind-Meld says so, Spy Check still works
    Room r(0);
    r.bot[EVE].on = false;
    r.run(3000);
    startGame(r, BO, 0);
    r.run(1000);
    CHECK(r.bot[BO].g.phase == PH_STOPPED && r.bot[BO].g.stopReason == STOP_MISSING && r.bot[BO].g.stopBots == 1 << EVE);
    r.run(8000);
    startGame(r, ALLY, 1);
    r.run(6000);
    CHECK(r.bot[BO].g.playing() && r.bot[BO].g.mode == SPY);
    r.bot[BO].on = false;  // battery dies in the middle
    r.run(6000);
    CHECK(r.bot[ALLY].g.phase == PH_STOPPED && r.bot[ALLY].g.stopReason == STOP_LOST);
  }
  { // The leader dies: the others give up by themselves
    Room r(0);
    r.run(3000);
    startGame(r, ALLY, 0);
    r.run(3000);
    CHECK(r.bot[EVE].g.playing());
    r.bot[ALLY].on = false;
    r.run(8000);
    CHECK(!r.bot[BO].g.playing() && !r.bot[EVE].g.playing());
  }
  { // Somebody holds a belly in the middle of a game: everybody stops
    Room r(0);
    r.run(3000);
    startGame(r, ALLY, 0);
    r.run(3000);
    r.bot[EVE].g.hold(r.now);
    r.run(500);
    for (auto& b : r.bot) CHECK(b.g.phase == PH_STOPPED && b.g.stopReason == STOP_USER);
  }
  { // Results used up: the game goes on, but says that it repeats
    Room r(0);
    for (auto& n : r.bot[ALLY].book.next) n = QM_SHOTS;
    r.run(3000);
    startGame(r, ALLY, 0);
    while (r.bot[EVE].g.phase != PH_DONE && r.now < 300000) r.run(100);
    CHECK(r.bot[EVE].g.repeating);
  }
}

void testTwins() {
  for (int kind : {0, 1})
    for (int starter : {0, 1}) {  // two Allys and Bo: no game, and the screens say why
      Room r(0, {ALLY, BO, ALLY});
      r.run(4000);
      CHECK(r.bot[0].g.twin && r.bot[2].g.twin && !r.bot[1].g.twin);
      startGame(r, starter, kind);
      r.run(1000);
      for (auto& b : r.bot) {
        if (b.id == 2 && starter == 0) continue;  // did not hear that the other Ally wanted to play
        CHECK(b.g.phase == PH_STOPPED && b.g.stopReason == STOP_TWIN && b.g.stopBots == 1 << ALLY);
      }
      r.run(10000);
      for (auto& b : r.bot) CHECK(b.g.phase == PH_IDLE);
      // One of them gets a new name and starts again: the warning goes away, and the game runs.
      r.bot[2].g = Game();
      r.bot[2].g.begin(&r.bot[2], EVE, r.now);
      r.run(6000);
      for (auto& b : r.bot) CHECK(!b.g.twin);
      startGame(r, starter, kind);
      while (r.bot[1].g.phase != PH_DONE && r.now < 400000) r.run(100);
      for (auto& b : r.bot) CHECK(b.g.phase == PH_DONE && !b.g.twin);
    }
  Room r(0, {ALLY, BO, BO});  // two Bos: Spy Check may run or stop, but must come to an end
  r.run(4000);
  startGame(r, 0, 1);
  r.run(100000);
  for (auto& b : r.bot) CHECK(b.g.phase == PH_IDLE);
}

int main() {
  testRules();
  testMessages();
  testShots();
  testGames();
  testTwins();
  printf(failures ? "%d checks FAILED\n" : "all tests passed\n", failures);
  return failures != 0;
}
