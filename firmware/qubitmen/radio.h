// ESP-NOW: short radio messages from bot to bot. No router, no internet.
// Everything is broadcast on one fixed channel, so there is nothing to pair:
// switch the bots on and they find each other. Messages are not secret.
#pragma once
#include <WiFi.h>
#include <esp_now.h>
#include <esp_wifi.h>
#include "message.h"

const uint8_t RADIO_CHANNEL = 6;
static const uint8_t EVERYBODY[6] = {255, 255, 255, 255, 255, 255};
static QueueHandle_t radioInbox = nullptr;

// Runs inside the Wi-Fi task: check, put it in the queue, done.
inline void onRadio(const esp_now_recv_info_t*, const uint8_t* data, int len) {
  Msg m;
  if (len > 0 && unpackMsg(data, (size_t)len, m)) xQueueSend(radioInbox, &m, 0);
}

inline bool radioBegin() {
  radioInbox = xQueueCreate(16, sizeof(Msg));
  WiFi.persistent(false);  // nothing about Wi-Fi goes into flash
  WiFi.mode(WIFI_STA);
  WiFi.setTxPower(WIFI_POWER_8_5dBm);  // plenty across a desk, and a low peak current
  esp_wifi_set_channel(RADIO_CHANNEL, WIFI_SECOND_CHAN_NONE);
  if (!radioInbox || esp_now_init() != ESP_OK) return false;
  esp_now_register_recv_cb(onRadio);
  esp_now_peer_info_t peer = {};
  memcpy(peer.peer_addr, EVERYBODY, 6);
  peer.channel = RADIO_CHANNEL;
  return esp_now_add_peer(&peer) == ESP_OK;
}

inline void radioSend(const Msg& m) {
  uint8_t p[MSG_SIZE];
  packMsg(m, p);
  esp_now_send(EVERYBODY, p, MSG_SIZE);  // if it fails, the game repeats it anyway
}

inline bool radioReceive(Msg& m) { return radioInbox && xQueueReceive(radioInbox, &m, 0) == pdTRUE; }
