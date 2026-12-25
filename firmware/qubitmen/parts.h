// The parts of the body: touch pads, light, speaker, servo, battery, magnetic
// sensors. Each has a tick() that returns at once; nothing here waits.
#pragma once
#include <Adafruit_NeoPixel.h>
#include <Arduino.h>
#include "pins.h"
#include "rules.h"

// ---------- Touch: finds taps and long holds ----------
class Touch {
 public:
  explicit Touch(uint8_t pin) : pin(pin) {}
  bool down = false;                                   // finger is on it now
  bool pressed = false, tapped = false, held = false;  // true for one loop only
  void begin() { pinMode(pin, INPUT_PULLDOWN); }
  void tick(uint32_t now) {
    pressed = tapped = held = false;
    bool raw = now > 1000 && digitalRead(pin);  // the pads need a moment to settle after switch-on
    if (raw != lastRaw) { lastRaw = raw; rawSince = now; }
    if (now - rawSince < 25 || raw == down) {  // not steady yet, or no change
      if (down && !holdDone && now - downSince > 2000) held = holdDone = true;
      return;
    }
    down = raw;
    if (down) { downSince = now; holdDone = false; pressed = true; }
    else if (!holdDone) tapped = true;
  }
  void ignoreThisTouch() { holdDone = true; }  // no tap or hold from this one any more

 private:
  uint8_t pin;
  bool lastRaw = false, holdDone = true;
  uint32_t rawSince = 0, downSince = 0;
};

// ---------- Belly light: soft cyan, a gentle glow, never bright ----------
class Light {
 public:
  Light() : led(1, PIN_LIGHT, NEO_GRB + NEO_KHZ800) {}
  void begin() { led.begin(); led.show(); }
  // How strong it glows, 0..1. It slides there softly.
  void glow(float strength, bool breathe = true) { want = strength; breathing = breathe; }
  void tick(uint32_t now) {
    if (now - last < 33) return;
    last = now;
    level += (want - level) * 0.08f;
    float b = level * (breathing ? 0.8f + 0.2f * sinf(now / 700.0f) : 1);
    b = b * b * 0.3f;  // the square looks even to the eye; 0.3 keeps it soft and under 20 mA
    uint32_t c = led.Color(90 * b, 225 * b, 245 * b);
    if (c == shown) return;
    shown = c;
    led.setPixelColor(0, c);
    led.show();
  }
  void off() { led.clear(); led.show(); }

 private:
  Adafruit_NeoPixel led;
  float want = 0.5f, level = 0;
  bool breathing = true;
  uint32_t last = 0, shown = 1;
};

// ---------- Speaker and servo ----------
// They never work at the same time: a chirp waits until the servo is done, and
// the servo waits until the chirp is done. That keeps the peak current low.
struct Note { uint16_t hz, ms; };  // hz 0 = pause, ms 0 = end

class Speaker {
 public:
  float pitch = 1;      // Bo lower, Eve higher
  bool allowed = true;  // false while the servo moves
  void begin() { pinMode(PIN_SPEAKER, OUTPUT); digitalWrite(PIN_SPEAKER, LOW); }
  void play(const Note* tune) { next = tune; waitingSince = millis(); }
  bool busy() const { return attached; }
  void stop() {
    if (attached) { ledcWrite(PIN_SPEAKER, 0); ledcDetach(PIN_SPEAKER); }
    attached = false; next = nullptr;
    begin();
  }
  void tick(uint32_t now) {
    if (!attached) {
      if (!next || !allowed) {
        if (next && (int32_t)(now - waitingSince) > 1500) next = nullptr;  // too late to make sense
        return;
      }
      attached = ledcAttachChannel(PIN_SPEAKER, 1000, 10, 2);  // channel 2: not on the servo's timer
      if (!attached) { next = nullptr; begin(); return; }
      noteEnd = now;
    }
    if ((int32_t)(now - noteEnd) < 0) return;
    if (!next || next->ms == 0) {  // finished: the pin goes LOW, so the transistor is off
      stop();
      return;
    }
    if (next->hz) ledcChangeFrequency(PIN_SPEAKER, next->hz * pitch, 10);
    ledcWrite(PIN_SPEAKER, next->hz ? 200 : 0);  // 200 of 1024: on for a fifth of the time
    noteEnd = now + next->ms;
    next++;
  }

 private:
  const Note* next = nullptr;
  bool attached = false;
  uint32_t noteEnd = 0, waitingSince = 0;
};

class Servo {
 public:
  bool allowed = true;  // false while the speaker sounds
  static constexpr float LIMIT = 40;  // degrees each way
  // Turn to this angle (0 = middle) at an easy speed.
  void turn(float degrees, float degreesPerSecond = 45) {
    goal = clampf(degrees, -LIMIT, LIMIT);
    speed = clampf(degreesPerSecond, 5, 70);
    waiting = true;
  }
  bool moving() const { return attached; }
  bool idle() const { return !attached && !waiting; }
  float angle() const { return at; }
  uint32_t stillSince = 0;

  void tick(uint32_t now) {
    if (waiting && !attached && allowed) {
      attached = ledcAttachChannel(PIN_SERVO, 50, 14, 0);
      waiting = false;
      from = at; startAt = now;
      // The curve below is twice as fast in the middle as on average.
      runMs = 1 + 2000 * fabsf(goal - from) / speed;
    }
    if (!attached) return;
    if (waiting) { waiting = false; from = at; startAt = now; runMs = 1 + 2000 * fabsf(goal - from) / speed; }
    float t = clampf((now - startAt) / (float)runMs, 0, 1);
    at = from + (goal - from) * t * t * (3 - 2 * t);  // starts and stops softly
    // 1500 microseconds is the middle; an SG90 needs about 10.3 per degree.
    ledcWrite(PIN_SERVO, (uint32_t)((1500 + at * 10.3f) * 16384 / 20000));
    if (now - startAt > runMs + 300) release(now);
  }
  // No signal: the servo rests, does not buzz and saves the battery.
  void release(uint32_t now) {
    if (attached) ledcDetach(PIN_SERVO);
    attached = false;
    pinMode(PIN_SERVO, OUTPUT);
    digitalWrite(PIN_SERVO, LOW);
    stillSince = now;
  }

 private:
  bool attached = false, waiting = false;
  float at = 0, from = 0, goal = 0, speed = 45;
  uint32_t startAt = 0, runMs = 1;
};

// ---------- Battery ----------
class Battery {
 public:
  static constexpr float LOW_V = 3.55f, EMPTY_V = 3.40f, NONE_V = 2.50f;
  float volts = 0;
  // Below NONE_V there is no battery at all: the board runs from USB on the bench.
  // USB and battery are never used together. A computer on the USB socket means: no battery.
  // (A brain that is not in its board yet reads nonsense on this pin.)
  bool found() const { return !Serial.isPlugged() && volts > NONE_V; }
  bool low() const { return found() && volts < LOW_V; }
  bool empty() const { return emptyCount >= 5; }
  static float read() {
    uint32_t mv = 0;
    for (int i = 0; i < 8; i++) mv += analogReadMilliVolts(PIN_BATTERY);
    return mv / 8 * 2 / 1000.0f;  // times 2: two equal resistors halve the voltage
  }
  void begin() { volts = read(); }
  // Call only while servo and speaker rest, because they pull the voltage down.
  void tick(uint32_t now) {
    if (now - last < 2000) return;
    last = now;
    float v = read();
    volts = found() && v > NONE_V ? volts * 0.7f + v * 0.3f : v;
    if (found() && volts < EMPTY_V) emptyCount++;
    else emptyCount = 0;
  }

 private:
  uint32_t last = 0;
  uint8_t emptyCount = 0;
};

// ---------- Magnetic sensor: is somebody standing next to me? ----------
class Hall {
 public:
  // A neighbour's magnet (8 x 3 mm, N35) adds about 85 mV when the bots touch and
  // 58 mV at 2 mm. Warming up moves the rest value by 10 to 20 mV: do not go below 35 and 20.
  static const int NEAR_MV = 40, AWAY_MV = 22;
  Hall(uint8_t pin) : pin(pin) {}
  bool used = false, neighbour = false;
  int baseline = 0, value = 0;
  int read() const {
    int sum = 0;
    for (int i = 0; i < 64; i++) sum += analogReadMilliVolts(pin);
    return sum / 64;
  }
  // A connected sensor rests near 1650 mV and its own magnet moves it by about 300 mV.
  bool connected() const { return !used || (value > 500 && value < 2800); }
  // `saved` is what "calibrate" stored earlier, 0 if never. If today's value is
  // very different, a neighbour is probably there already: trust the saved one.
  void calibrate(int saved) {
    value = read();
    baseline = saved > 0 && abs(value - saved) > NEAR_MV ? saved : value;
  }
  // Call only when the servo is still and in the middle.
  void sense() {
    if (!used) return;
    value = read();
    int change = abs(value - baseline);
    if (change > NEAR_MV) neighbour = true;
    if (change < AWAY_MV) neighbour = false;
  }
  // For the bench test. A dead sensor never changes, so wait for a change.
  void watch() { restNow = read(); most = 0; }
  bool changed() {
    if (!used) return true;
    value = read();
    most = max(most, abs(value - restNow));
    return most > NEAR_MV;
  }

 private:
  uint8_t pin;
  int restNow = 0, most = 0;
};
