// All wiring in one place. The three bots are wired the same way.
// Board: ESP32-C3 SuperMini. GPIO2, 8 and 9 decide how the chip boots: leave them free.
#pragma once

#define PIN_BATTERY    0   // battery voltage, halved by two equal resistors
#define PIN_HALL_LEFT  1   // magnetic sensor, left side  (Bo only)
#define PIN_HALL_RIGHT 3   // magnetic sensor, right side (Ally and Bo)
#define PIN_HEAD       4   // TTP223 touch pad, HIGH when touched
#define PIN_BELLY      5   // TTP223 touch pad, HIGH when touched. On Eve it sits on her right side
#define PIN_SDA        6   // screens
#define PIN_SCL        7
#define PIN_SERVO     20   // SG90 signal
#define PIN_SPEAKER   10   // speaker transistor, LOW when silent (this pin is quiet at switch-on)
#define PIN_LIGHT     21   // one WS2812B. The chip prints a few letters here at switch-on: one short flash is normal

// Set to 1 if the screens sit upside down in your print.
#define SCREEN_UPSIDE_DOWN 0
