// Runs the real sketch on the pretend board, one situation per run, because a
// bot can only start once: test_bot 0, test_bot 1 ... Without a number it says how many there are.
#include "../qubitmen/qubitmen.ino"

int failures = 0;

// ---------- Helpers ----------
const int REST = 1650, FRIEND = 58;  // a magnet sensor in millivolts, and what a neighbour adds 2 mm away
bool shows(const char* text) { return onScreen.find(text) != std::string::npos; }
bool wasShown(const char* text) { return allTexts.count(text); }
void run(uint32_t ms) { for (uint32_t end = clockMs + ms; (int32_t)(end - clockMs) > 0;) loop(); }
void waitFor(const char* text) {
  for (int i = 0; i < 6000 && !shows(text); i++) run(20);
  CHECK(shows(text));
}
void start(Bot bot, float volts) {
  diceState = 7;
  memory["name"] = std::to_string(bot);
  milliVolts[PIN_BATTERY] = volts * 500;
  milliVolts[PIN_HALL_LEFT] = milliVolts[PIN_HALL_RIGHT] = REST;
  setup();
}

// ---------- The bench test, saved over USB and run on battery ----------
enum Fault { NONE, HEAD_DEAD, HEAD_STUCK, BELLY_DEAD, BELLY_STUCK, LEFT_DEAD, RIGHT_DEAD, NO_FRIEND, SWAPPED, LOOSE_RESISTOR, NO_RADIO };

// Does what the screen asks, half a second later, except where something is broken.
void helper(Bot bot, Fault fault) {
  static uint32_t since = 0;
  static std::string last;
  if (onScreen != last) { last = onScreen; since = clockMs; }
  uint32_t age = clockMs - since;
  bool tap = age > 500 && age < 700;
  level[PIN_HEAD] = fault == HEAD_STUCK || (fault != HEAD_DEAD && shows("Tap my head") && tap);
  level[PIN_BELLY] = fault == BELLY_STUCK || (fault != BELLY_DEAD && (shows("Tap my belly") || shows("Tap my side")) && tap);
  bool now = age > 1000 && age < 3000, left = shows("<---  friend") && now, right = shows("friend here  --->") && now;
  if (fault == SWAPPED) std::swap(left, right);
  if (fault == NO_FRIEND || bot == EVE) left = right = false;
  milliVolts[PIN_HALL_LEFT] = REST + (left && fault != LEFT_DEAD ? FRIEND : 0);
  milliVolts[PIN_HALL_RIGHT] = REST - (right && fault != RIGHT_DEAD ? FRIEND : 0);
}

void benchTest(Bot bot, Fault fault, const char* want) {
  memory["test"] = "1";
  radioBroken = fault == NO_RADIO;
  person = [=] { helper(bot, fault); };
  // A loose resistor to GND: the bot reads the full voltage and thinks it is double.
  start(bot, fault == LOOSE_RESISTOR ? 5.2f : 3.9f);
  CHECK(!memory.count("test"));  // it runs once, not at every start
  waitFor(fault ? "Check these" : "All good");
  if (onScreen != want) { printf("FAILED: %s, fault %d: want '%s', got '%s'\n", BOT_NAMES[bot], fault, want, onScreen.c_str()); failures++; }
  CHECK(wasShown(fault == LOOSE_RESISTOR ? "Battery 5.20 V" : "Battery 3.90 V"));
  CHECK(wasShown("I hear"));
  if (bot == EVE) for (auto& text : allTexts) CHECK(text.find("belly") == std::string::npos);
}

// ---------- From USB, without a battery ----------
void fromUsb(float pin) {
  Serial.plugged = true;
  start(ALLY, pin);  // the brain alone, not in its board: the battery pin reads anything
  run(2500);
  CHECK(shows(QM_IS_REAL ? "REAL stored results" : "SIMULATED results"));
  run(2500);
  CHECK(shows("No battery / only normal on USB"));
  typed = "calibrate\ntest\n";
  run(1000);
  CHECK(memory["hallR"] == std::to_string(REST) && memory["test"] == "1");
  CHECK(printed.find("unplug USB") != std::string::npos);
}
void bareBrain() {  // no board, no sensors: it must stay awake and must not learn nonsense
  Serial.plugged = true;
  start(ALLY, 3.0f);
  milliVolts[PIN_HALL_RIGHT] = 40;
  run(5000);  // it says hello first
  typed = "calibrate\n";
  run(60000);
  CHECK(!memory.count("hallR") && printed.find("NOT saved") != std::string::npos);
  CHECK(!shows("sleep"));
}
void brokenBatteryWire() {  // on battery, but GPIO0 reads nothing: the test cannot start, and says why
  memory["test"] = "1";
  start(BO, 0);
  run(5000);
  CHECK(shows("No battery") && memory.count("test"));
}
void emptyBattery() {
  start(EVE, 3.3f);
  bool asleep = false;
  try { run(60000); } catch (Asleep&) { asleep = true; }
  CHECK(asleep && wasShown("I am empty"));
}

// ---------- A sensor that learned its rest value while a friend was there ----------
void restValueAfterTest() {
  memory["test"] = "1";
  person = [] { helper(BO, NONE); };
  start(BO, 3.9f);
  waitFor("Magnets");
  CHECK(hallLeft.baseline == REST && hallRight.baseline == REST);  // learned before the friend comes
  waitFor("All good");
  person = [] { milliVolts[PIN_HALL_RIGHT] = REST + FRIEND; };  // the friend stays
  run(12000);  // it looks around first, and feels only when it stands still again
  CHECK(hallRight.neighbour && !hallLeft.neighbour);
}

// ---------- Update mode ----------
enum Upload { GOOD_FILE, WRONG_FILE, CONNECTION_LOST };
void upload(Upload what) {
  start(BO, 3.9f);
  person = [] { level[PIN_HEAD] = level[PIN_BELLY] = clockMs > 2000 && clockMs < 4000; };
  run(5000);
  CHECK(updateMode.on && shows("QubitMen-Bo") && shows("192.168.4.1"));
  int page = 0;
  uint32_t loadedAt = 0;
  browser = [&](WebServer& server) {  // the clock ticks on, all inside one loop()
    server.now.filename = what == WRONG_FILE ? "photo.bin" : "qubitmen.ino.bin";
    for (int step : {UPLOAD_FILE_START, UPLOAD_FILE_WRITE, what == CONNECTION_LOST ? UPLOAD_FILE_ABORTED : UPLOAD_FILE_END}) {
      clockMs += 3000;
      server.now.status = step;
      server.receive();
      if (step == UPLOAD_FILE_START) CHECK(shows("loading..."));
    }
    if (what != CONNECTION_LOST) server.finish();
    page = server.page;
    loadedAt = clockMs += 20;
  };
  uint32_t stayed = 0;
  try {
    loop();
    run(1000);
    CHECK(shows(what == GOOD_FILE ? "done, restarting" : "failed, try again"));
    run(20 * 60000);
  } catch (Restart&) { stayed = clockMs - loadedAt; }
  CHECK(page == (what == GOOD_FILE ? 200 : what == WRONG_FILE ? 400 : 0));
  if (what == GOOD_FILE) CHECK(stayed > 1400 && stayed < 1700);
  else CHECK(shows("failed, try again") && stayed > 14 * 60000 && stayed < 16 * 60000);
}

// ---------- Another bot with my name ----------
void twin() {
  start(ALLY, 3.9f);
  run(5000);
  Msg m;
  m.from = ALLY; m.shot = dataFingerprint();
  uint8_t p[MSG_SIZE];
  for (int i = 0; i < 25; i++) {
    m.seq++;
    packMsg(m, p);
    radioListener(nullptr, p, MSG_SIZE);
    run(1000);
  }
  CHECK(game.twin && wasShown("Two of me!"));
  run(8000);  // it got a new name
  allTexts.clear();
  run(60000);
  CHECK(!game.twin && !wasShown("Two of me!"));
}

// ---------- A tune that must wait for the servo ----------
void waitingTune() {
  static const Note TUNE[] = {{1000, 50}, {0, 0}};
  for (uint32_t late = 0; late < 5; late++) {  // the clock ticks on inside one loop
    Speaker sp;
    Servo sv;
    clockMs = 100000;
    notes = 0;
    for (int i = 0; i < 1000; i++) {
      uint32_t now = millis();
      if (i == 0) { clockMs += late; sp.play(TUNE); sv.turn(8, 40); }
      sv.allowed = !sp.busy(); sv.tick(now);
      sp.allowed = !sv.moving(); sp.tick(now);
      CHECK(!(sv.moving() && sp.busy()));
      clockMs = now + 5;
    }
    CHECK(notes == 1);
  }
}

// ---------- Every screen of the games: does each text fit? ----------
void gameTexts() {
  screen.begin(ALLY);
  Game g;
  g.score[0] = 10; g.score[1] = 10;
  for (int bot = 0; bot < 3; bot++) {
    face.begin(bot, 1);
    g.begin(&thisBot, bot, 0);
    for (int i = 0; i < 9 * 3 * 2 * 2 * 8 * 6 * 6; i++) {
      int n = i;
      auto pick = [&n](int choices) { int c = n % choices; n /= choices; return c; };
      g.phase = (Phase)pick(9); g.mode = (Mode)pick(3); g.mustTap = pick(2); g.repeating = pick(2);
      g.outcome = pick(8); g.stopReason = pick(6);
      uint32_t age = pick(6) * 1200;
      g.round = age ? 9 : 0; g.letter = age ? 'X' : 'Y';
      g.stopBots = g.stopReason == STOP_SLOW ? 7 : 1 << ALLY | 1 << EVE;  // the longest that can happen
      screen.clear();
      drawGame(screen, g, face, bot, 1000, age);
    }
    for (int page = 0; page < 3; page++) { screen.clear(); drawBirthCard(screen, bot, page * 4500); }
  }
  CHECK(wasShown("have the same name:") && wasShown("into all three of us") && wasShown("round 10 of 10"));
}

// ---------- A quiet life ----------
void quietLife(Bot bot) {
  start(bot, 3.9f);
  person = [] {
    level[PIN_HEAD] = clockMs / 1000 % 40 == 20 && clockMs % 1000 < 200;
    level[PIN_BELLY] = clockMs / 1000 % 40 == 30 && clockMs % 1000 < 200;
  };
  run(10 * 60000);
  CHECK(wasShown("0") && wasShown("1") && wasShown("I felt my head") && wasShown(bot == EVE ? "I felt my side" : "I felt my belly"));
  CHECK(!wasShown("No battery") && !wasShown("Battery low"));
}

int main(int argc, char** argv) {
  const std::vector<std::pair<const char*, std::function<void()>>> tests = {
    {"bench test, Ally, all fine", [] { benchTest(ALLY, NONE, "All good / test finished"); }},
    {"bench test, Bo, all fine", [] { benchTest(BO, NONE, "All good / test finished"); }},
    {"bench test, Eve, all fine", [] { benchTest(EVE, NONE, "All good / test finished"); }},
    {"bench test, head pad dead", [] { benchTest(ALLY, HEAD_DEAD, "Check these / head"); }},
    {"bench test, head pad stuck", [] { benchTest(ALLY, HEAD_STUCK, "Check these / head"); }},
    {"bench test, belly pad stuck", [] { benchTest(BO, BELLY_STUCK, "Check these / belly"); }},
    {"bench test, Eve's side pad stuck", [] { benchTest(EVE, BELLY_STUCK, "Check these / side"); }},
    {"bench test, Eve's side pad dead", [] { benchTest(EVE, BELLY_DEAD, "Check these / side"); }},
    {"bench test, magnet sensor dead", [] { benchTest(ALLY, RIGHT_DEAD, "Check these / magnets"); }},
    {"bench test, Bo's left one dead", [] { benchTest(BO, LEFT_DEAD, "Check these / magnets"); }},
    {"bench test, Bo's right one dead", [] { benchTest(BO, RIGHT_DEAD, "Check these / magnets"); }},
    {"bench test, Bo's two are swapped", [] { benchTest(BO, SWAPPED, "Check these / magnets"); }},
    {"bench test, nobody came near", [] { benchTest(BO, NO_FRIEND, "Check these / magnets"); }},
    {"bench test, radio did not start", [] { benchTest(EVE, NO_RADIO, "Check these / radio"); }},
    {"bench test, loose battery resistor", [] { benchTest(EVE, LOOSE_RESISTOR, "Check these / battery"); }},
    {"rest value survives the test", restValueAfterTest},
    {"USB without a battery", [] { fromUsb(0); }},
    {"USB, battery pin reads nonsense", [] { fromUsb(3.0f); }},
    {"bare brain on USB", bareBrain},
    {"broken battery wire is reported", brokenBatteryWire},
    {"empty battery goes to sleep", emptyBattery},
    {"update mode, good file", [] { upload(GOOD_FILE); }},
    {"update mode, wrong file", [] { upload(WRONG_FILE); }},
    {"update mode, connection lost", [] { upload(CONNECTION_LOST); }},
    {"'Two of me' comes and goes", twin},
    {"a tune waits for the servo", waitingTune},
    {"every text of the games fits", gameTexts},
    {"ten quiet minutes, Ally", [] { quietLife(ALLY); }},
    {"ten quiet minutes, Bo", [] { quietLife(BO); }},
    {"ten quiet minutes, Eve", [] { quietLife(EVE); }},
  };
  if (argc < 2) { printf("%d\n", (int)tests.size()); return 0; }
  size_t which = atoi(argv[1]);
  tests.at(which).second();
  printf("  %-6s %s\n", failures ? "FAILED" : "ok", tests[which].first);
  return failures != 0;
}
