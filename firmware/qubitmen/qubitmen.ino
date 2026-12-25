// QubitMen: three desk robots, one program.
//
// The bots contain no qubits. They replay stored measurement results, which are
// in quantum_data.h (made by quantum/make_header.py, do not edit it by hand).
//
//   pins.h        wiring                    faces.h        the eyes
//   parts.h       touch, light, servo ...   screen.h       the displays
//   rules.h       the rules of the games    game.h         how a game runs
//   message.h     the radio message         radio.h        ESP-NOW
//   shots.h       every result used once    update_mode.h  load new results
//   pages.h       the text on the screens

#include <Preferences.h>
#include <driver/gpio.h>
#include <esp_sleep.h>
#include "faces.h"
#include "game.h"
#include "pages.h"
#include "parts.h"
#include "pins.h"
#include "quantum_data.h"
#include "radio.h"
#include "screen.h"
#include "shots.h"
#include "update_mode.h"

// Who am I, until told otherwise with "name ally" over USB. 0 Ally, 1 Bo, 2 Eve.
#ifndef QM_NAME
#define QM_NAME 0
#endif

uint8_t me = QM_NAME;
Preferences flash;
ShotBook shots;
Game game;
Face face;
Screen screen;
Touch head(PIN_HEAD), belly(PIN_BELLY);
Light light;
Speaker speaker;
Servo servo;
Battery battery;
Hall hallLeft(PIN_HALL_LEFT), hallRight(PIN_HALL_RIGHT);
UpdateMode updateMode;

// ---------- Sounds ----------
const Note HELLO_TUNE[] = {{880, 70}, {0, 30}, {1175, 90}, {0, 0}};
const Note TAP_TUNE[] = {{1320, 40}, {0, 0}};
const Note HAPPY_TUNE[] = {{1047, 50}, {1319, 50}, {1568, 80}, {0, 0}};
const Note WIN_TUNE[] = {{1047, 70}, {1319, 70}, {1568, 70}, {2093, 140}, {0, 0}};
const Note LOSE_TUNE[] = {{784, 120}, {0, 30}, {587, 200}, {0, 0}};
const Note ALARM_TUNE[] = {{988, 90}, {0, 60}, {988, 90}, {0, 60}, {988, 90}, {0, 0}};

// ---------- Memory that survives switching off ----------
struct SavedShots { uint32_t data; uint32_t used[SHOT_TABLES]; };

void saveShots() {
  SavedShots s;
  s.data = dataFingerprint();
  memcpy(s.used, shots.reserved, sizeof s.used);
  flash.putBytes("shots", &s, sizeof s);
}
void loadShots() {
  SavedShots s;
  // New results in the program: start counting from zero again.
  if (flash.getBytes("shots", &s, sizeof s) == sizeof s && s.data == dataFingerprint()) shots.load(s.used);
}

// ---------- What the game may ask of this bot ----------
struct ThisBot : World {
  void send(Msg& m) override { radioSend(m); }
  uint32_t random() override { return esp_random(); }
  uint16_t takeShot(uint8_t table, bool& repeating) override {
    repeating = shots.repeating(table, QM_SHOTS);
    bool mustSave;
    uint16_t shot = shots.take(table, QM_SHOTS, mustSave);
    if (mustSave) saveShots();  // about once in 16 rounds
    return shot;
  }
} thisBot;

// ---------- A short note on the screen ----------
char note1[24] = "", note2[24] = "";
uint32_t noteUntil = 0;
void say(const char* line1, const char* line2, uint32_t ms) {
  snprintf(note1, sizeof note1, "%s", line1);
  snprintf(note2, sizeof note2, "%s", line2);
  noteUntil = millis() + ms;
}
bool noteShown(uint32_t now) { return (int32_t)(noteUntil - now) > 0; }

// ---------- Everyday life, when no game is running ----------
uint32_t lastTouch = 0, moodAt = 0, moodEnd = 0, turnAt = 15000, turnBack = 0, fibAt = 0, cardSince = 0;
uint32_t calibrateAt = 1, batteryNoteAt = 0, sleepAt = 0, senseAt = 0;
bool cardOpen = false, radioOk = false;
Mood briefMood = CALM;

void feel(Mood m, uint32_t ms) { briefMood = m; moodEnd = millis() + ms; }

void wakeUp(uint32_t now) {
  if (now - lastTouch > sleepAfterMs(QM_CARDS[me].t1_us)) feel(SURPRISED, 900);
  lastTouch = now;
}

// Turn the whole body a little. The sides are flat, so next to a neighbour a big
// turn would push it away. Eve cannot feel neighbours, so she always turns little.
void turnBody(float degrees) {
  float limit = game.neighbours ? 3 : me == EVE ? 5 : 30;
  servo.turn(clampf(degrees, -limit, limit), me == BO ? 20 : 40);
}

// In idle, a tap makes the bot say which bit it read: head 0, belly 1. Like a
// real qubit it sometimes reads wrong, exactly as often as its readout error.
void petted(uint8_t bit) {
  bool fib = fibs(QM_CARDS[me].readout_error, esp_random());
  char felt[24];
  snprintf(felt, sizeof felt, "I felt my %s", (bit ^ fib) ? secondPad(me) : "head");
  say((bit ^ fib) ? "1" : "0", felt, 1100);
  fibAt = fib ? millis() + 1100 : 0;
  feel(HAPPY, 3000);
  speaker.play(HAPPY_TUNE);
}

Mood idleMood(uint32_t now) {
  if ((int32_t)(moodEnd - now) > 0) return briefMood;
  uint32_t quiet = now - lastTouch, limit = sleepAfterMs(QM_CARDS[me].t1_us);
  if (battery.low()) return SLEEPY;
  if (quiet > limit * 2 && me != EVE) return ASLEEP;  // Eve never stops listening
  if (quiet > limit) return SLEEPY;
  if ((int32_t)(now - moodAt) >= 0) {  // a passing mood
    moodAt = now + moodEveryMs(QM_CARDS[me].t2_us);
    static const Mood SOME[4] = {CURIOUS, THINKING, HAPPY, CURIOUS};
    feel(SOME[esp_random() % 4], 2500);
  }
  return CALM;
}

void idleLife(uint32_t now) {
  if (fibAt && (int32_t)(now - fibAt) >= 0) {
    fibAt = 0;
    char line[24];
    snprintf(line, sizeof line, "I do that %.1f%%", QM_CARDS[me].readout_error * 100);
    say("Oops, wrong!", line, 2000);
  }
  Mood m = idleMood(now);
  face.set(m);
  light.glow(m == ASLEEP ? 0.25f : m == SLEEPY ? 0.4f : m == HAPPY ? 0.9f : 0.6f);
  if (m != ASLEEP && m != SLEEPY && !turnBack && (int32_t)(now - turnAt) >= 0) {
    float to = (int)(esp_random() % 61) - 30;
    face.lookAt(to > 0 ? 1 : -1, 0, 2500);  // the eyes go first, then the body
    turnBody(to);
    turnBack = now + 5000;
  }
  if (turnBack && (int32_t)(now - turnBack) >= 0) {
    turnBody(0);
    turnBack = 0;
    turnAt = now + 20000 + esp_random() % 30000;
  }
}

// ---------- Feeling a neighbour ----------
void learnRest() {  // how the magnet sensors feel with nobody near
  calibrateAt = 0;
  hallLeft.calibrate(flash.getInt("hallL", 0));
  hallRight.calibrate(flash.getInt("hallR", 0));
}

void senseNeighbours(uint32_t now) {
  bool still = servo.idle() && fabsf(servo.angle()) < 1 && now - servo.stillSince > 400;
  if (!still || now - senseAt < 250) return;
  senseAt = now;
  if (calibrateAt) {
    if ((int32_t)(now - calibrateAt) >= 0) learnRest();
    return;
  }
  bool left = hallLeft.neighbour, right = hallRight.neighbour;
  hallLeft.sense();
  hallRight.sense();
  bool came = (hallLeft.neighbour && !left) || (hallRight.neighbour && !right);
  bool went = (left && !hallLeft.neighbour) || (right && !hallRight.neighbour);
  game.neighbours = hallLeft.neighbour | hallRight.neighbour << 1;
  if (game.phase != PH_IDLE || !(came || went)) return;
  wakeUp(now);
  bool side = hallRight.neighbour != right;  // which side changed
  face.lookAt(side ? 1 : -1, 0, 2500);
  feel(came ? HAPPY : CURIOUS, 2500);
  if (came) speaker.play(HELLO_TUNE);
}

// ---------- What happens when the game moves on ----------
void followGame(uint32_t now) {
  static Phase lastPhase = PH_IDLE;
  static int lastRound = -1;
  int roundKey = game.mode * 256 + game.round;
  bool changed = game.phase != lastPhase || (game.playing() && roundKey != lastRound);
  lastPhase = game.phase;
  lastRound = roundKey;
  if (game.phase == PH_IDLE) return;
  lastTouch = now;
  if (!changed) return;
  cardOpen = false;
  noteUntil = now;
  bool spy = game.mode == SPY, won = game.outcome & OUT_WIN;
  switch (game.phase) {
    case PH_MENU: speaker.play(TAP_TUNE); break;
    case PH_READY:
      if (servo.angle() != 0) turnBody(0);
      if (game.round == 0) speaker.play(HELLO_TUNE);
      face.set(CURIOUS);
      light.glow(0.6f);
      break;
    case PH_QUESTION:
      face.set(spy ? CURIOUS : THINKING);
      light.glow(0.6f);
      break;
    case PH_ANSWERED:
      if (!spy) speaker.play(TAP_TUNE);
      // Bright = 1, dim = 0. Not for people: the light would tell the others.
      if (game.mode != MELD_PEOPLE) light.glow(game.answer ? 1.0f : 0.35f, false);
      break;
    case PH_RESULT:
      if (spy) break;
      face.set(won ? WIN : LOSE);
      light.glow(won ? 1.0f : 0.25f);
      speaker.play(won ? WIN_TUNE : LOSE_TUNE);
      if (won) turnBody(game.round & 1 ? 8 : -8);
      break;
    case PH_DONE: {
      bool good = spy ? !(game.outcome & OUT_ALARM) : game.score[1] >= game.score[0];
      face.set(good ? WIN : SURPRISED);
      light.glow(0.8f);
      speaker.play(spy && !good ? ALARM_TUNE : WIN_TUNE);
      turnBody(0);
      break;
    }
    case PH_STOPPED: face.set(LOSE); light.glow(0.3f); speaker.play(LOSE_TUNE); break;
    default: face.set(CURIOUS); break;
  }
}

// ---------- Drawing ----------
void drawScreen(uint32_t now) {
  static uint32_t last = 0, phaseSince = 0;
  static int shownKey = -1;
  // 20 pictures a second. Fewer while the servo or speaker needs exact timing.
  if (now - last < (servo.moving() || speaker.busy() ? 100u : 50u)) return;
  last = now;
  int key = game.phase * 65536 + game.mode * 256 + game.round;
  if (key != shownKey) { shownKey = key; phaseSince = now; }
  screen.clear();
  if (game.phase != PH_IDLE) drawGame(screen, game, face, me, now, now - phaseSince);
  else if (cardOpen) cardOpen = drawBirthCard(screen, me, now - cardSince);
  else if (noteShown(now)) drawNote(screen, note1, note2);
  else face.draw(screen, now);
  screen.show();
}

// ---------- Bench test: type "test" on USB and follow the words ----------
// The servo and the speaker only get power from the battery, and USB and battery
// are never used together. So on USB "test" is only saved, and it runs by itself
// the next time the bot is switched on with its battery. Nobody can read USB
// then: everything the builder must know has to be on the screen.
int benchStep = -1;
char benchFaults[22] = "";  // shown on the screen at the end
uint32_t benchAt = 0;

void bench(uint32_t now) {
  if (benchStep < 0) return;
  static int entered = -1;
  bool first = entered != benchStep;
  if (first) { entered = benchStep; benchAt = now; }
  uint32_t age = now - benchAt;
  bool next = false;
  auto report = [](const char* part, bool ok) {
    Serial.printf("  %-8s %s\n", part, ok ? "ok" : "PLEASE CHECK");
    size_t used = strlen(benchFaults);
    if (!ok) snprintf(benchFaults + used, sizeof benchFaults - used, "%s%s", used ? ", " : "", part);
  };
  switch (benchStep) {
    case 0:
      if (first) {
        benchFaults[0] = 0;
        Serial.printf("Bench test of %s\n", BOT_NAMES[me]);
        report("screen", screen.found > 0);
        if (me == BO) Serial.println(screen.found == 2 ? "  two screen addresses found" : "  one address: check by eye that BOTH screens light up");
      }
      screen.clear();
      for (int y = 0; y < SCREEN_H; y++) screen.row(0, SCREEN_W, y);  // all dots on
      screen.show();
      next = age > 1500;
      break;
    case 1:
      if (first) { Serial.println("  light:   it should glow soft cyan now"); say("Light", "do I glow?", 2500); }
      light.glow(1);
      next = age > 2500;
      break;
    case 2:
      if (first) { Serial.println("  speaker: you should hear four notes"); say("Speaker", "listen", 1500); speaker.play(WIN_TUNE); }
      next = age > 1500;
      break;
    case 3:
      if (first) { Serial.println("  servo:   I turn to one side, the other, the middle"); say("Servo", "do I turn?", 7000); servo.turn(-25); }
      if (age > 2500 && age < 2600) servo.turn(25);
      if (age > 5500 && age < 5600) servo.turn(0);
      next = age > 7500;
      break;
    case 4:
      if (first) { Serial.println("  tap my HEAD"); say("Tap my head", "10 seconds", 10000); }
      // It must feel a new touch: a pad that is stuck is "down" all the time.
      if (head.pressed || age > 10000) { report("head", head.pressed); next = true; }
      break;
    case 5:
      if (first) {
        char tap[24];
        snprintf(tap, sizeof tap, "Tap my %s", secondPad(me));
        Serial.printf("  %s\n", tap);
        say(tap, "10 seconds", 10000);
      }
      if (belly.pressed || age > 10000) { report(secondPad(me), belly.pressed); next = true; }
      break;
    case 6: {
      if (me == EVE) { next = true; break; }
      static uint32_t readAt = 0, askedAt = 0;
      static bool rightSide = false, good = true;
      // One side at a time, so that two swapped sensors are noticed.
      auto ask = [&](bool right) {
        rightSide = right;
        askedAt = readAt = now;
        hallLeft.watch(); hallRight.watch();
        Serial.printf("  magnets: hold another bot against my %s side\n", right ? "right" : "left");
        say("Magnets", right ? "friend here  --->" : "<---  friend here", 15000);
      };
      if (first) {
        if (calibrateAt) learnRest();  // now, before the friend comes
        good = true;
        ask(me != BO);
      }
      if (now - readAt < 250) break;
      readAt = now;
      bool left = hallLeft.changed(), right = hallRight.changed();
      if (hallLeft.used) Serial.printf("    left  %d mV\n", hallLeft.value);
      Serial.printf("    right %d mV\n", hallRight.value);
      bool felt = rightSide ? right : left;
      if (!felt && now - askedAt < 12000) break;
      if (!felt) {
        good = false;
        if (me == BO && (left || right)) Serial.println("    The other side felt it. Are the two sensors swapped?");
      }
      if (!rightSide) { ask(true); break; }
      report("magnets", good);
      next = true;
      break;
    }
    case 7:
      if (first) {
        float volts = Battery::read();
        char line[24];
        snprintf(line, sizeof line, "Battery %.2f V", volts);
        say(line, "3.4 to 4.2 is right", 3000);
        report("battery", volts > Battery::EMPTY_V && volts < 4.5f);  // much more: a resistor is loose
      }
      next = age > 3000;
      break;
    case 8:
      if (first) {
        char names[24];
        showNames(names, sizeof names, game.presentMask(now) & ~(1 << me));
        report("radio", radioOk);
        say("I hear", names[0] ? names : "no other bot", 3000);
      }
      if (age < 3000) break;
      Serial.println("Done.");
      say(benchFaults[0] ? "Check these" : "All good", benchFaults[0] ? benchFaults : "test finished", 15000);
      next = true;
  }
  if (next) benchStep = benchStep == 8 ? -1 : benchStep + 1;
  if (benchStep < 0) entered = -1;
}

// ---------- Commands over USB ----------
void printStatus(uint32_t now) {
  const QmCard& c = QM_CARDS[me];
  char names[24];
  showNames(names, sizeof names, game.presentMask(now));
  Serial.printf("I am %s. Bots in the air: %s\n", BOT_NAMES[me], names);
  Serial.printf("Results: %s, %s, job %s, %s\n", QM_SOURCE, QM_BACKEND, QM_JOB, QM_DATE);
  Serial.printf("Card: %s qubit %d, T1 %.0f us, T2 %.0f us, readout error %.2f%%\n", c.chip, c.qubit, c.t1_us, c.t2_us, c.readout_error * 100);
  Serial.printf("Battery %.2f V%s   screens %d\n", battery.volts, battery.found() ? "" : " (none)", screen.found);
  if (hallLeft.used) Serial.printf("Magnet left  %d mV, rest %d, neighbour %s\n", hallLeft.value, hallLeft.baseline, hallLeft.neighbour ? "yes" : "no");
  if (hallRight.used) Serial.printf("Magnet right %d mV, rest %d, neighbour %s\n", hallRight.value, hallRight.baseline, hallRight.neighbour ? "yes" : "no");
  Serial.print("Used results of " + String(QM_SHOTS) + ":");
  for (int i = 0; i < SHOT_TABLES; i++) Serial.printf(" %lu", (unsigned long)shots.next[i]);
  Serial.printf("   (only Ally counts)\nFree memory %lu bytes, on for %lu s\n", (unsigned long)ESP.getFreeHeap(), (unsigned long)(now / 1000));
  if (game.twin) Serial.println("PROBLEM: another bot has my name. Give one of us a new name.");
  if (game.wrongData) Serial.println("PROBLEM: another bot holds different results. Load the same program into all.");
}

void command(String line, uint32_t now) {
  line.trim();
  line.toLowerCase();
  if (line == "status") printStatus(now);
  else if (line == "test") {
    if (battery.found()) { benchStep = 0; game.phase = PH_IDLE; cardOpen = false; }
    else {
      flash.putBool("test", true);
      Serial.println("Saved. Now unplug USB, plug in the battery and switch me on. The test runs by itself, on my screen.");
    }
  }
  else if (line == "calibrate") {
    if (!servo.idle() || fabsf(servo.angle()) > 1) { Serial.println("I am turning. Try again in a moment."); return; }
    hallLeft.calibrate(0);
    hallRight.calibrate(0);
    if (!hallLeft.connected() || !hallRight.connected()) {
      Serial.println("NOT saved: a magnet sensor does not answer. Is the face plugged in?");
      return;
    }
    if (hallLeft.used) flash.putInt("hallL", hallLeft.baseline);
    if (hallRight.used) flash.putInt("hallR", hallRight.baseline);
    Serial.println("Saved: this is how it feels when nobody stands next to me.");
  } else if (line.startsWith("name")) {
    String want = line.substring(4);
    want.trim();
    for (uint8_t i = 0; i < 3; i++)
      if (want.equalsIgnoreCase(BOT_NAMES[i])) {
        flash.putUChar("name", i);
        Serial.printf("I am %s now. Starting again.\n", BOT_NAMES[i]);
        Serial.flush();
        ESP.restart();
      }
    Serial.println("Use: name ally, name bo or name eve");
  } else if (line.length())
    Serial.println("help       this list\n"
                   "name ally  give me a name (ally, bo or eve) and keep it\n"
                   "status     who I am, battery, sensors, results\n"
                   "calibrate  learn the magnet sensors, with nobody next to me\n"
                   "test       try every part, one by one");
}

void readSerial(uint32_t now) {
  static String line;
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') { command(line, now); line = ""; }
    else if (line.length() < 40) line += c;
  }
}

// ---------- Battery empty: protect it ----------
void sleepNow() {
  light.off();
  screen.sleep();
  servo.release(millis());
  speaker.stop();
  esp_now_deinit();
  WiFi.mode(WIFI_OFF);
  gpio_hold_en((gpio_num_t)PIN_SPEAKER);  // keep these LOW while asleep
  gpio_hold_en((gpio_num_t)PIN_SERVO);
#if !SOC_GPIO_SUPPORT_HOLD_SINGLE_IO_IN_DSLP
  gpio_deep_sleep_hold_en();
#endif
  // A touch on the head wakes it. If the battery is still empty, it sleeps again.
  esp_deep_sleep_enable_gpio_wakeup(1ULL << PIN_HEAD, ESP_GPIO_WAKEUP_GPIO_HIGH);
  esp_deep_sleep_start();
}

void watchBattery(uint32_t now) {
  if (servo.idle() && !speaker.busy()) battery.tick(now);
  if (battery.empty() && !sleepAt) {
    say("I am empty", "please charge me", 4000);
    game.phase = PH_IDLE;
    sleepAt = now + 3500;
  }
  if (sleepAt && (int32_t)(now - sleepAt) >= 0) sleepNow();
  bool tell = !sleepAt && benchStep < 0 && game.phase == PH_IDLE && (int32_t)(now - batteryNoteAt) >= 0;
  if (tell && (battery.low() || !battery.found())) {
    if (battery.found()) say("Battery low", "please charge me", 3000);
    else say("No battery", "only normal on USB", 3000);  // or the two 100 k resistors at GPIO0 are not connected
    batteryNoteAt = now + 60000;
  }
}

// ---------- Update mode: hold head and belly just after switching on ----------
bool wantsUpdate(uint32_t now) {
  static uint32_t both = 0;
  if (now > 6000) return false;
  if (!head.down || !belly.down) { both = 0; return false; }
  if (!both) both = now;
  if (now - both < 1000) return false;
  if (battery.low()) {
    say("Battery low", "charge before update", 4000);
    head.ignoreThisTouch(); belly.ignoreThisTouch();
    return false;
  }
  return true;
}

void drawUpdate() {
  char pass[24];
  snprintf(pass, sizeof pass, "%s", updateMode.password);
  screen.clear();
  screen.small("Join this Wi-Fi:", 6);
  screen.small(updateMode.wifiName, 19);
  screen.medium(pass, 37);
  screen.small(updateMode.state, 57);
  screen.show();
}

void updateLoop(uint32_t now) {
  static uint32_t last = 0;
  updateMode.tick(now);
  light.tick(now);
  if (now - last < 300) return;
  last = now;
  drawUpdate();
}

// ---------- Start ----------
void setup() {
  setCpuFrequencyMhz(80);  // enough, and saves battery
  gpio_hold_dis((gpio_num_t)PIN_SPEAKER);
  gpio_hold_dis((gpio_num_t)PIN_SERVO);
  speaker.begin();  // first of all: keep the speaker switched off
  servo.release(0);
  Serial.setTxBufferSize(2048);
  Serial.begin(115200);
  Serial.setTxTimeoutMs(0);  // never wait for a computer that is not there

  flash.begin("qubitmen");
  me = flash.getUChar("name", QM_NAME) % 3;
  loadShots();
  speaker.pitch = me == BO ? 0.6f : me == EVE ? 1.4f : 1;
  hallLeft.used = me == BO;
  hallRight.used = me != EVE;

  head.begin();
  belly.begin();
  battery.begin();
  screen.begin(me);
  light.begin();
  face.begin(me, esp_random());
  radioOk = radioBegin();
  if (!radioOk) Serial.println("The radio did not start.");
  uint32_t now = millis();
  game.begin(&thisBot, me, now);
  lastTouch = now;
  moodAt = now + 8000;
  servo.turn(0);  // find the middle
  calibrateAt = now + 1500;
  batteryNoteAt = now + 3500;  // after my name
  say(BOT_NAMES[me], QM_IS_REAL ? "REAL stored results" : "SIMULATED results", 3000);
  speaker.play(HELLO_TUNE);
  Serial.printf("QubitMen: I am %s. Type help.\n", BOT_NAMES[me]);
  if (battery.found() && flash.getBool("test", false)) {  // asked for over USB, see bench()
    flash.remove("test");
    benchStep = 0;
  }
}

void loop() {
  uint32_t now = millis();
  if (updateMode.on) { updateLoop(now); delay(2); return; }

  head.tick(now);
  belly.tick(now);
  if (wantsUpdate(now)) {
    esp_now_deinit();
    servo.release(now);
    speaker.stop();
    updateMode.draw = drawUpdate;
    updateMode.begin(me);
    return;
  }

  Msg m;
  while (radioReceive(m)) game.receive(m, now);
  if (game.news) { game.news = false; feel(CURIOUS, 2500); }  // the others are up to something

  bool benchOn = benchStep >= 0;
  if (!benchOn && !sleepAt) {
    if (game.wantsPress() && (head.pressed || belly.pressed)) {
      wakeUp(now);
      game.tap(belly.pressed, now);
      head.ignoreThisTouch(); belly.ignoreThisTouch();
    } else if (head.tapped || belly.tapped) {
      wakeUp(now);
      uint8_t bit = belly.tapped;
      if (cardOpen) cardOpen = false;
      else if (!game.tap(bit, now)) petted(bit);
    }
    if (belly.held) { wakeUp(now); game.hold(now); }
    if (head.held && !game.playing()) {
      wakeUp(now);
      game.phase = PH_IDLE;
      cardOpen = true; cardSince = now;
      speaker.play(TAP_TUNE);
    }
  }
  game.tick(now);
  followGame(now);
  if (game.phase == PH_IDLE && !benchOn) idleLife(now);
  if (game.twin && !benchOn && game.phase == PH_IDLE && !noteShown(now) && now % 20000 < 50) say("Two of me!", "name one over USB", 3000);

  // Servo and speaker take turns.
  servo.allowed = !speaker.busy();
  servo.tick(now);
  speaker.allowed = !servo.moving();
  speaker.tick(now);

  light.tick(now);
  if (!benchOn) senseNeighbours(now);
  watchBattery(now);
  bench(now);
  if (benchStep != 0) drawScreen(now);
  readSerial(now);
  delay(2);  // lets the Wi-Fi task breathe
}
