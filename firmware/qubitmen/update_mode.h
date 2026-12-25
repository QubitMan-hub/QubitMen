// Update mode: the bot opens its own Wi-Fi hotspot with one web page, where you
// load a new program file. The stored quantum results are part of that file, so
// this is how fresh results get in without opening the body.
#pragma once
#include <Update.h>
#include <WebServer.h>
#include <WiFi.h>
#include "rules.h"

static const char UPDATE_PAGE[] PROGMEM = R"(<!DOCTYPE html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>QubitMen update</title>
<style>body{font:18px/1.5 system-ui,sans-serif;max-width:26em;margin:2em auto;padding:0 1em;color:#1c2733}
button,input{font:inherit;margin:.5em 0}button{padding:.5em 1.5em}</style>
<h1>Refuel me</h1><p>Choose the file <b>qubitmen.ino.bin</b>, then press the button.
Keep me switched on until I start again.</p>
<form method="post" action="/update" enctype="multipart/form-data">
<input type="file" name="file" accept=".bin" required><br><button>Load it</button></form></html>)";

class UpdateMode {
 public:
  bool on = false;
  char wifiName[24] = "", password[9] = "";
  const char* state = "192.168.4.1";  // the last line on the screen
  void (*draw)() = nullptr;           // draws the screen now: during an upload the main loop stands still

  void begin(uint8_t bot) {
    on = true;
    startedAt = millis();
    WiFi.mode(WIFI_AP);
    WiFi.setTxPower(WIFI_POWER_8_5dBm);
    // A new random password every time, made by the chip's random generator (the
    // radio is on now, so it is truly random). No letters that look alike.
    static const char LETTERS[] = "abcdefghkmnpqrstuvwxyz23456789";
    for (int i = 0; i < 8; i++) password[i] = LETTERS[esp_random() % (sizeof(LETTERS) - 1)];
    password[8] = 0;
    snprintf(wifiName, sizeof wifiName, "QubitMen-%s", BOT_NAMES[bot]);
    WiFi.softAP(wifiName, password, 1, 0, 1);  // one guest at a time
    server.on("/", HTTP_GET, [this] { server.send_P(200, "text/html", UPDATE_PAGE); });
    server.on("/update", HTTP_POST, [this] { finish(); }, [this] { receive(); });
    server.begin();
  }

  void tick(uint32_t now) {
    server.handleClient();
    if (restartAt && (int32_t)(now - restartAt) >= 0) ESP.restart();
    // An upload runs inside handleClient(), so startedAt can be later than now.
    if ((int32_t)(now - startedAt) > 15 * 60 * 1000) ESP.restart();  // forgotten: back to normal
  }

 private:
  WebServer server{80};
  uint32_t startedAt = 0, restartAt = 0;
  bool good = false;

  // Export Compiled Binary makes several files. Only one belongs here.
  static bool rightFile(const String& name) {
    return name.startsWith("qubitmen") && name.endsWith(".bin") && name.indexOf("merged") < 0 &&
           name.indexOf("bootloader") < 0 && name.indexOf("partitions") < 0;
  }

  void receive() {
    HTTPUpload& u = server.upload();
    if (u.status == UPLOAD_FILE_START) {
      startedAt = millis();
      state = "loading...";
      if (draw) draw();
      good = rightFile(u.filename) && Update.begin(UPDATE_SIZE_UNKNOWN);
    } else if (u.status == UPLOAD_FILE_WRITE) {
      if (good && Update.write(u.buf, u.currentSize) != u.currentSize) good = false;
    } else if (u.status == UPLOAD_FILE_END) {
      good = good && Update.end(true);  // also checks that the file is whole and for this chip
    } else {  // the connection was lost
      Update.abort();
      good = false;
      state = "failed, try again";
    }
  }
  void finish() {
    if (good) {
      state = "done, restarting";
      server.send(200, "text/plain", "Loaded. I am starting again.");
      restartAt = millis() + 1500;
    } else {
      state = "failed, try again";
      Update.abort();
      server.send(400, "text/plain", "That did not work, and nothing was changed. Go back and choose qubitmen.ino.bin.");
      startedAt = millis();
    }
    good = false;
  }
};
