// Draws every mood of every bot into picture files (PBM), and checks that
// nothing ever sticks out of the 128x64 screen.
#include <cstdio>
#include <cstring>
#include <string>
#include "../qubitmen/faces.h"

struct Picture : Canvas {
  uint8_t dot[SCREEN_H][SCREEN_W];
  void clear() { memset(dot, 0, sizeof dot); }
  void line(int x, int y, int w, bool on) override { while (w--) dot[y][x++] = on; }
};

int main(int argc, char** argv) {
  const std::string folder = argc > 1 ? argv[1] : ".";
  static const char* const NAMES[MOODS] = {"calm", "curious", "happy", "thinking", "surprised",
                                           "win", "lose", "sleepy", "asleep"};
  Picture p;
  int bad = 0;
  for (int bot = 0; bot < 3; bot++)
    for (int m = 0; m < MOODS; m++) {
      Face f;
      f.begin(bot, 1234 + bot * 7 + m);
      f.set((Mood)m);
      for (uint32_t t = 1; t < 60000; t += 40) {  // one minute of life
        p.clear();
        f.draw(p, t);
        int lit = 0;
        for (auto& r : p.dot) for (uint8_t d : r) lit += d;
        if (p.clipped || lit < 20) bad++;
        p.clipped = false;
      }
      // The picture to look at: gaze straight ahead, eyes open.
      Face g;
      g.begin(bot, 1);
      g.lookAt(0, 0, 100000);
      g.set((Mood)m);
      for (uint32_t t = 1; t <= 1050; t += 10) { p.clear(); g.draw(p, t); }
      FILE* out = fopen((folder + "/" + BOT_NAMES[bot] + "_" + std::to_string(m) + "_" + NAMES[m] + ".pbm").c_str(), "w");
      if (!out) { printf("cannot write to %s\n", folder.c_str()); return 1; }
      fprintf(out, "P1\n%d %d\n", SCREEN_W, SCREEN_H);
      for (auto& r : p.dot) { for (uint8_t d : r) fputs(d ? "0 " : "1 ", out); fputc('\n', out); }
      fclose(out);
    }
  printf("%s: %d bad pictures\n", bad ? "FAILED" : "ok", bad);
  return bad != 0;
}
