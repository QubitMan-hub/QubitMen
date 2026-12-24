// The eyes. Everything is drawn from horizontal lines on a 128x64 picture, so
// the same code runs on the bots and in the test program on a computer.
#pragma once
#include <math.h>
#include <stdint.h>
#include "rules.h"

const int SCREEN_W = 128, SCREEN_H = 64;

// The only thing a screen must be able to do for us.
struct Canvas {
  virtual void line(int x, int y, int w, bool on) = 0;  // always inside the screen
  bool clipped = false;                                 // set if something stuck out
  void row(int x0, int x1, int y, bool on = true) {     // x1 is not included
    if (x1 <= x0) return;
    if (y < 0 || y >= SCREEN_H || x0 < 0 || x1 > SCREEN_W) clipped = true;
    if (y < 0 || y >= SCREEN_H) return;
    if (x0 < 0) x0 = 0;
    if (x1 > SCREEN_W) x1 = SCREEN_W;
    if (x1 > x0) line(x0, y, x1 - x0, on);
  }
};

enum Mood : uint8_t { CALM, CURIOUS, HAPPY, THINKING, SURPRISED, WIN, LOSE, SLEEPY, ASLEEP, MOODS };

enum Shape : uint8_t { BAR, ARCH, SMILE_LID };  // open eye, happy arch, sleeping curve

struct EyeLook {
  Shape shape;
  float w, h, r;   // size and corner radius
  float lid;       // 0 = open, 0.5 = upper half covered by a flat lid
  float slant;     // sad lid: outer corner this many pixels lower
  float dy;        // sits this much lower (or higher if negative)
};

// One line per mood, one block per bot. Change the characters here.
static const EyeLook LOOKS[3][MOODS] = {
  { // Ally: tall rounded bars, wide awake
    {BAR,       22, 46, 11, 0,    0,  0},   // CALM
    {BAR,       24, 52, 12, 0,    0,  0},   // CURIOUS
    {ARCH,      34, 22,  9, 0,    0,  0},   // HAPPY
    {BAR,       20, 32, 10, 0,    0, -8},   // THINKING
    {BAR,       30, 56, 15, 0,    0,  0},   // SURPRISED
    {ARCH,      36, 24, 10, 0,    0,  0},   // WIN
    {BAR,       22, 38, 11, 0.15, 9,  5},   // LOSE
    {BAR,       22, 46, 11, 0.55, 0,  0},   // SLEEPY
    {SMILE_LID, 32, 10,  5, 0,    0,  8},   // ASLEEP
  },
  { // Bo: one big eye per screen, half closed, flat on top
    {BAR,       84, 56, 24, 0.45, 0,  0},
    {BAR,       84, 56, 26, 0.22, 0,  0},
    {ARCH,      84, 36, 14, 0,    0,  0},
    {BAR,       72, 48, 22, 0.45, 0, -16},
    {BAR,       60, 58, 29, 0,    0,  0},
    {ARCH,      88, 40, 16, 0,    0,  0},
    {BAR,       80, 50, 24, 0.55, 0,  4},
    {BAR,       84, 56, 22, 0.68, 0,  0},
    {SMILE_LID, 76, 16,  7, 0,    0,  8},
  },
  { // Eve: small slits that open when something is interesting
    {BAR,       34, 10,  5, 0,    0,  0},
    {BAR,       32, 30, 13, 0,    0,  0},
    {ARCH,      34, 20,  8, 0,    0,  0},
    {BAR,       28, 14,  7, 0,    0, -8},
    {BAR,       32, 42, 16, 0,    0,  0},
    {ARCH,      36, 24, 10, 0,    0,  0},
    {BAR,       32, 20,  9, 0.1,  6,  5},
    {BAR,       34,  5,  2.5, 0,  0,  4},
    {SMILE_LID, 32, 11,  5, 0,    0,  8},
  },
};

inline int px(float v) { return (int)floorf(v + 0.5f); }

inline void drawDisc(Canvas& c, float cx, float cy, float r) {
  for (int y = px(cy - r); y < px(cy + r); y++) {
    float dy = y + 0.5f - cy, d = r * r - dy * dy;
    if (d > 0) c.row(px(cx - sqrtf(d)), px(cx + sqrtf(d)), y);
  }
}

// A rounded bar. `open` goes to 0 in a blink. side -1 = left eye, 1 = right, 0 = single.
inline void drawBar(Canvas& c, float cx, float cy, const EyeLook& e, float open, int side) {
  float bottom = cy + e.h / 2, top = cy - e.h / 2 + e.lid * e.h;
  float middle = top + 0.6f * (bottom - top);
  top = middle - (middle - top) * open;
  bottom = middle + (bottom - middle) * open;
  if (bottom - top < 4) { top = middle - 2; bottom = middle + 2; }
  float half = (bottom - top) / 2;
  float rBottom = fminf(e.r, half);
  float rTop = e.lid > 0.05f ? fminf(5, half) : rBottom;  // a lid has a flat edge
  for (int y = px(top); y < px(bottom); y++) {
    float mid = y + 0.5f, inset = 0, d = 0, r = 0;
    if (mid < top + rTop) { r = rTop; d = top + rTop - mid; }
    if (mid > bottom - rBottom) { r = rBottom; d = mid - (bottom - rBottom); }
    if (d > 0) inset = r - sqrtf(fmaxf(0, r * r - d * d));
    float x0 = cx - e.w / 2 + inset, x1 = cx + e.w / 2 - inset;
    if (e.slant > 0 && side != 0) {  // sad lid: a straight cut, lower on the outside
      float cut = (mid - top) / (e.slant * open + 0.01f) * e.w;  // width that is visible
      if (side < 0) x0 = fmaxf(x0, cx + e.w / 2 - cut);
      else x1 = fminf(x1, cx - e.w / 2 + cut);
    }
    c.row(px(x0), px(x1), y);
  }
}

// A thick curve with round ends. up = happy arch, down = sleeping eye.
inline void drawCurve(Canvas& c, float cx, float cy, const EyeLook& e, bool up) {
  float thick = e.r / 2, rx = e.w / 2 - thick, ry = e.h - 2 * thick;
  for (int i = 0; i <= 48; i++) {
    float a = 3.14159f * i / 48;
    float y = up ? cy + e.h / 2 - thick - ry * sinf(a) : cy - e.h / 2 + thick + ry * sinf(a);
    drawDisc(c, cx - rx * cosf(a), y, thick);
  }
}

inline void drawEye(Canvas& c, float cx, float cy, const EyeLook& e, float open, int side) {
  if (e.shape == BAR) drawBar(c, cx, cy, e, open, side);
  else drawCurve(c, cx, cy, e, e.shape == ARCH);
}

// A small four-pointed star, for winning.
inline void drawStar(Canvas& c, int cx, int cy, int r) {
  for (int dy = -r; dy <= r; dy++) {
    int left = r - (dy < 0 ? -dy : dy);
    int w = left * left / (r > 0 ? r : 1) / 2;
    if (dy == 0) w = r;
    c.row(cx - w, cx + w + 1, cy + dy);
  }
}

// The living face: blinks, looks around, moves softly from one look to the next.
class Face {
 public:
  Mood mood = CALM;

  void begin(uint8_t bot, uint32_t seed) { who = bot % 3; rng = seed | 1; }

  // Changing the mood happens behind a quick blink, like a real eye.
  void set(Mood m) {
    if (m == next) return;
    next = m;
    if (blinkAt == 0) blinkAt = now ? now : 1;
  }
  // Look somewhere on purpose: -1..1 each way, for a while.
  void lookAt(float x, float y, uint32_t ms) { wantX = x; wantY = y; lookUntil = now + ms; }
  float lookX() const { return wantX; }

  void draw(Canvas& c, uint32_t ms) {
    float dt = (ms - now) / 1000.0f;
    if (dt > 0.2f) dt = 0.2f;
    now = ms;
    wander();
    float ease = 1 - expf(-dt * (who == BO ? 4 : 9));  // Bo is slower
    x += (wantX - x) * ease;
    y += (wantY - y) * ease;

    float open = blink();
    const EyeLook& e = LOOKS[who][mood];
    // How far the eyes can move and still fit on the screen.
    int count = who == BO ? 1 : 2;
    float gap = count == 1 ? 0 : 26;
    float roomX = fminf(SCREEN_W / 2 - 2 - gap - e.w / 2, 12);
    float roomY = fminf(SCREEN_H / 2 - 1 - e.h / 2, 8);
    float cx = SCREEN_W / 2 + (mood == ASLEEP ? 0 : x * roomX);
    float covered = e.lid * e.h;  // this much is hidden by the lid, so move up into the middle
    float cy = SCREEN_H / 2 + clampf(e.dy - covered * 0.4f + y * 6, -roomY - covered, roomY - 2);
    if (mood == THINKING) cy = SCREEN_H / 2 + e.dy;                            // leave space for the dots
    if (mood == WIN) cy += fmaxf(-roomY, -3) * fabsf(sinf(now / 160.0f));      // a small hop
    if (mood == ASLEEP) cy += 1.5f * sinf(now / 900.0f);                       // breathing
    cx = px(cx); cy = px(cy);

    if (count == 1) drawEye(c, cx, cy, e, open, 0);
    else {
      EyeLook other = e;
      if (mood == THINKING) { other.h *= 0.7f; other.r = fminf(other.r, other.h / 2); }  // one eye squints
      drawEye(c, cx - gap, cy, e, open, -1);
      drawEye(c, cx + gap, cy, other, open, 1);
    }
    if (mood == THINKING)  // one, two, three dots
      for (int i = 0; i <= (int)(now / 350 % 3); i++) drawDisc(c, 52 + 12 * i, 56, 3);
    if (mood == WIN) {
      int s = 3 + (int)(now / 200 % 3);
      drawStar(c, 10, 12, s);
      drawStar(c, 117, 50, 8 - s);
    }
  }

 private:
  uint8_t who = 0;
  Mood next = CALM;
  uint32_t now = 0, rng = 1, blinkAt = 0, nextBlink = 1500, lookUntil = 0;
  float x = 0, y = 0, wantX = 0, wantY = 0;

  uint32_t random() { rng ^= rng << 13; rng ^= rng >> 17; rng ^= rng << 5; return rng; }

  void wander() {
    if ((int32_t)(now - lookUntil) < 0) return;
    bool middle = random() % 3 == 0;  // often look straight ahead again
    wantX = middle ? 0 : ((int)(random() % 201) - 100) / 100.0f;
    wantY = middle ? 0 : ((int)(random() % 201) - 100) / 160.0f;
    lookUntil = now + 900 + random() % (who == BO ? 5000 : who == EVE ? 1800 : 3000);
  }

  // 1 = open, 0 = shut. The new mood is put in place while the eye is shut.
  float blink() {
    const float half = who == BO ? 190 : 75;  // milliseconds to close
    if (blinkAt == 0) {
      if ((int32_t)(now - nextBlink) < 0) return 1;
      blinkAt = now;
    }
    float t = (now - blinkAt) / half;
    if (t >= 1) mood = next;
    if (t >= 2) {
      blinkAt = 0;
      nextBlink = now + 2200 + random() % 4000;
      return 1;
    }
    return t < 1 ? 1 - t : t - 1;
  }
};
