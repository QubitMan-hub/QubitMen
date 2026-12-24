// The screens. Ally: one SH1106. Eve: one SSD1306. Bo: two SSD1306, one eye on
// each. If both of Bo's screens have the same address they show the same picture.
#pragma once
#include <U8g2lib.h>
#include <Wire.h>
#include "faces.h"
#include "pins.h"

class Screen : public Canvas {
 public:
  uint8_t found = 0;  // how many addresses answered

  void begin(uint8_t bot) {
    Wire.begin(PIN_SDA, PIN_SCL);
    Wire.setTimeOut(20);
    const u8g2_cb_t* turn = SCREEN_UPSIDE_DOWN ? U8G2_R2 : U8G2_R0;
    for (uint8_t address = 0x3C; address <= 0x3D; address++) {
      Wire.beginTransmission(address);
      if (Wire.endTransmission() != 0) continue;
      U8G2* s;
      if (bot == ALLY) s = new U8G2_SH1106_128X64_NONAME_F_HW_I2C(turn, U8X8_PIN_NONE, PIN_SCL, PIN_SDA);
      else s = new U8G2_SSD1306_128X64_NONAME_F_HW_I2C(turn, U8X8_PIN_NONE, PIN_SCL, PIN_SDA);
      s->setI2CAddress(address * 2);
      s->setBusClock(400000);
      s->begin();
      s->setContrast(140);
      s->setFontPosCenter();
      panel[found++] = s;
    }
  }

  void clear() { if (found) panel[0]->clearBuffer(); }
  void line(int x, int y, int w, bool on) override {
    if (!found) return;
    panel[0]->setDrawColor(on);
    panel[0]->drawHLine(x, y, w);
  }
  // Text in the middle of the screen. y is the middle of the line.
  void text(const char* s, int y, const uint8_t* font) {
    if (!found) return;
    panel[0]->setDrawColor(1);
    panel[0]->setFont(font);
    panel[0]->drawStr((SCREEN_W - panel[0]->getStrWidth(s)) / 2, y, s);
  }
  void small(const char* s, int y) { text(s, y, u8g2_font_6x10_tf); }
  void medium(const char* s, int y) { text(s, y, u8g2_font_helvB14_tf); }
  void big(const char* s, int y) { text(s, y, u8g2_font_helvB24_tf); }

  // Sends the picture, but only if it changed: that saves time and battery.
  void show() {
    if (!found) return;
    const uint8_t* b = panel[0]->getBufferPtr();
    uint32_t h = 2166136261u;
    for (int i = 0; i < SCREEN_W * SCREEN_H / 8; i++) h = (h ^ b[i]) * 16777619u;
    if (h == shown) return;
    shown = h;
    if (found == 2) memcpy(panel[1]->getBufferPtr(), b, SCREEN_W * SCREEN_H / 8);
    for (uint8_t i = 0; i < found; i++) panel[i]->sendBuffer();
  }
  void sleep() { for (uint8_t i = 0; i < found; i++) panel[i]->setPowerSave(1); }

 private:
  U8G2* panel[2] = {nullptr, nullptr};
  uint32_t shown = 0;
};
