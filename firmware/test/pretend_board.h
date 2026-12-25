// A pretend ESP32 for test_bot.cpp: just enough of it to run the real sketch on
// a computer. run_tests.py makes every library name (Wire.h ...) point here.
#pragma once
#include <cmath>
#include <cstdarg>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <functional>
#include <map>
#include <set>
#include <string>
#include <vector>

extern int failures;
#define CHECK(x) do { if (!(x)) { printf("FAILED %s line %d: %s\n", __FILE__, __LINE__, #x); failures++; } } while (0)

// ---------- What a test can set and look at ----------
struct Restart {};  // thrown when the bot restarts
struct Asleep {};   // thrown when it goes to deep sleep
inline uint32_t clockMs = 0;
inline int level[22], milliVolts[22];  // what each pin sees
inline std::map<std::string, std::string> memory;  // the flash
inline std::string onScreen;           // the texts on the screen now, joined with " / "
inline std::set<std::string> allTexts;  // every text that was ever shown
inline std::string typed, printed;     // USB: into the bot, out of the bot
inline bool radioBroken = false;
inline int notes = 0;                  // how many notes the speaker played
inline std::function<void()> person;   // called again and again: a person who taps and holds
inline std::function<void(struct WebServer&)> browser;  // called once: a phone that uploads

// ---------- Arduino ----------
#define PROGMEM
#define LOW 0
#define HIGH 1
#define OUTPUT 1
#define INPUT_PULLDOWN 2
using std::max;
using std::min;
inline uint32_t millis() { return clockMs; }
inline void delay(uint32_t ms) { clockMs += ms; if (person) person(); }
inline void pinMode(int, int) {}
inline void digitalWrite(int, int) {}
inline int digitalRead(int pin) { return level[pin]; }
inline int analogReadMilliVolts(int pin) { return milliVolts[pin]; }
inline bool ledcAttachChannel(int, int, int, int) { return true; }
inline void ledcWrite(int, uint32_t) {}
inline void ledcDetach(int) {}
inline void ledcChangeFrequency(int, uint32_t, int) { notes++; }
inline void setCpuFrequencyMhz(int) {}
inline uint32_t esp_random() { return (uint32_t)rand() << 16 ^ rand(); }

struct String : std::string {
  using std::string::string;
  String(const std::string& s) : std::string(s) {}
  explicit String(int n) : std::string(std::to_string(n)) {}
  bool startsWith(const char* s) const { return rfind(s, 0) == 0; }
  bool endsWith(const char* s) const { return size() >= strlen(s) && substr(size() - strlen(s)) == s; }
  int indexOf(const char* s) const { return (int)find(s); }
  String substring(size_t from) const { return from < size() ? substr(from) : ""; }
  void toLowerCase() { for (char& c : *this) c = tolower(c); }
  bool equalsIgnoreCase(const char* s) const { String a(*this), b(s); a.toLowerCase(); b.toLowerCase(); return a == b; }
  void trim() {
    while (size() && isspace(back())) pop_back();
    while (size() && isspace(front())) erase(0, 1);
  }
};

struct PretendUsb {
  bool plugged = false;
  bool isPlugged() const { return plugged; }
  void setTxBufferSize(int) {}
  void setTxTimeoutMs(int) {}
  void begin(int) {}
  void flush() {}
  int available() { return (int)typed.size(); }
  char read() { char c = typed[0]; typed.erase(0, 1); return c; }
  void print(const std::string& s) { printed += s; }
  void println(const std::string& s) { printed += s + "\n"; }
  void printf(const char* format, ...) {
    char text[400];
    va_list list;
    va_start(list, format);
    vsnprintf(text, sizeof text, format, list);
    va_end(list);
    printed += text;
  }
};
inline PretendUsb Serial;
struct PretendChip {
  void restart() { throw Restart(); }
  uint32_t getFreeHeap() { return 100000; }
};
inline PretendChip ESP;

struct Preferences {
  bool begin(const char*) { return true; }
  size_t putBytes(const char* key, const void* p, size_t n) { memory[key].assign((const char*)p, n); return n; }
  size_t getBytes(const char* key, void* p, size_t n) { if (memory[key].size() != n) return 0; memcpy(p, memory[key].data(), n); return n; }
  int getInt(const char* key, int other) { return memory.count(key) ? atoi(memory[key].c_str()) : other; }
  void putInt(const char* key, int v) { memory[key] = std::to_string(v); }
  uint8_t getUChar(const char* key, uint8_t other) { return getInt(key, other); }
  void putUChar(const char* key, uint8_t v) { putInt(key, v); }
  bool getBool(const char* key, bool other) { return getInt(key, other); }
  void putBool(const char* key, bool v) { putInt(key, v); }
  void remove(const char* key) { memory.erase(key); }
};

enum gpio_num_t {};
enum { ESP_GPIO_WAKEUP_GPIO_HIGH };
inline void gpio_hold_en(gpio_num_t) {}
inline void gpio_hold_dis(gpio_num_t) {}
inline void gpio_deep_sleep_hold_en() {}
inline void esp_deep_sleep_enable_gpio_wakeup(uint64_t, int) {}
inline void esp_deep_sleep_start() { throw Asleep(); }

#define NEO_GRB 0
#define NEO_KHZ800 0
struct Adafruit_NeoPixel {
  Adafruit_NeoPixel(int, int, int) {}
  void begin() {}
  void show() {}
  void clear() {}
  uint32_t Color(int r, int g, int b) { return r << 16 | g << 8 | b; }
  void setPixelColor(int, uint32_t) {}
};

// ---------- The screen. It also checks that every text fits ----------
// How wide each letter is, from space to ~, copied from the U8g2 library.
inline const uint8_t WIDTH_6X10[95] = {0}, WIDTH_5X8[95] = {0};  // here all letters are 6 or 5 wide
inline const uint8_t WIDTH_B14[95] = {
  5,5,7,11,10,16,14,4,7,7,9,11,5,6,5,5,10,10,10,10,10,10,10,10,10,10,6,6,11,11,11,10,18,14,14,14,14,13,12,15,14,5,10,14,
  11,16,14,15,13,15,14,13,11,14,13,17,12,13,12,6,5,6,10,10,5,11,12,11,12,11,7,12,11,5,5,10,5,17,11,12,12,12,7,11,6,11,9,
  15,11,11,10,8,5,8,11};
inline const uint8_t WIDTH_B24[95] = {
  9,11,16,19,18,29,24,8,11,11,13,19,9,11,9,9,18,18,18,18,18,18,18,18,18,18,11,11,19,19,19,20,33,23,24,24,24,22,20,25,23,
  9,18,24,20,27,24,25,22,26,24,22,20,24,22,31,22,22,20,11,9,11,19,18,11,18,20,18,20,18,11,20,20,9,9,19,9,30,20,20,20,20,
  13,19,11,20,19,26,19,19,17,13,9,13,19};
#define u8g2_font_6x10_tf WIDTH_6X10
#define u8g2_font_5x8_tf WIDTH_5X8
#define u8g2_font_helvB14_tf WIDTH_B14
#define u8g2_font_helvB24_tf WIDTH_B24

struct u8g2_cb_t {};
inline const u8g2_cb_t pretendTurn;
#define U8G2_R0 (&pretendTurn)
#define U8G2_R2 (&pretendTurn)
#define U8X8_PIN_NONE 255
struct U8G2 {
  uint8_t dots[1024] = {0};
  const uint8_t* font = nullptr;
  std::string texts;
  U8G2(const u8g2_cb_t*, int, int, int) {}
  void setI2CAddress(int) {}
  void setBusClock(int) {}
  void begin() {}
  void setContrast(int) {}
  void setFontPosCenter() {}
  void setPowerSave(int) {}
  void setDrawColor(int) {}
  void setFont(const uint8_t* f) { font = f; }
  void clearBuffer() { memset(dots, 0, sizeof dots); texts = ""; }
  uint8_t* getBufferPtr() { return dots; }
  void drawHLine(int x, int y, int w) { while (w--) dots[y / 8 * 128 + x++] ^= 1 << y % 8; }
  int getStrWidth(const char* s) {
    int w = 0;
    for (; *s; s++) w += font == WIDTH_6X10 ? 6 : font == WIDTH_5X8 ? 5 : font[*s - ' '];
    return w;
  }
  void drawStr(int, int y, const char* s) {
    if (getStrWidth(s) > 128 && !allTexts.count(s)) { printf("FAILED: too wide for the screen: %s\n", s); failures++; }
    allTexts.insert(s);
    texts += (texts.empty() ? "" : " / ") + std::string(s);
    for (int i = 0; s[i]; i++) dots[(y / 8 * 128 + i) % 1024] ^= s[i];  // only so that a new text is a new picture
  }
  void sendBuffer() { onScreen = texts; clockMs += 12; }  // about as slow as the real one
};
using U8G2_SH1106_128X64_NONAME_F_HW_I2C = U8G2;
using U8G2_SSD1306_128X64_NONAME_F_HW_I2C = U8G2;
struct PretendWire {
  int address = 0;
  void begin(int, int) {}
  void setTimeOut(int) {}
  void beginTransmission(int a) { address = a; }
  int endTransmission() { return address == 0x3C ? 0 : 2; }  // one screen
};
inline PretendWire Wire;

// ---------- Radio: nobody else is in the air, unless a test puts a message in ----------
enum { WIFI_OFF, WIFI_STA, WIFI_AP, WIFI_POWER_8_5dBm, WIFI_SECOND_CHAN_NONE, ESP_OK = 0, ESP_FAIL = -1, pdTRUE = 1 };
struct PretendWifi {
  void persistent(bool) {}
  void mode(int) {}
  void setTxPower(int) {}
  void softAP(const char*, const char*, int, int, int) {}
};
inline PretendWifi WiFi;
struct esp_now_recv_info_t {};
struct esp_now_peer_info_t { uint8_t peer_addr[6]; int channel; };
using QueueHandle_t = std::deque<std::vector<uint8_t>>*;
inline void (*radioListener)(const esp_now_recv_info_t*, const uint8_t*, int) = nullptr;
inline size_t queueItem = 0;
inline QueueHandle_t xQueueCreate(int, size_t size) { queueItem = size; return new std::deque<std::vector<uint8_t>>; }
inline void xQueueSend(QueueHandle_t q, const void* item, int) { q->emplace_back((const uint8_t*)item, (const uint8_t*)item + queueItem); }
inline int xQueueReceive(QueueHandle_t q, void* item, int) {
  if (q->empty()) return 0;
  memcpy(item, q->front().data(), queueItem);
  q->pop_front();
  return pdTRUE;
}
inline int esp_wifi_set_channel(int, int) { return ESP_OK; }
inline int esp_now_init() { return radioBroken ? ESP_FAIL : ESP_OK; }
inline void esp_now_deinit() {}
inline void esp_now_register_recv_cb(decltype(radioListener) f) { radioListener = f; }
inline int esp_now_add_peer(const esp_now_peer_info_t*) { return ESP_OK; }
inline int esp_now_send(const uint8_t*, const uint8_t*, size_t) { return ESP_OK; }

// ---------- Update mode ----------
#define UPDATE_SIZE_UNKNOWN 0xFFFFFFFF
struct PretendUpdate {
  bool begin(uint32_t) { return true; }
  size_t write(uint8_t*, size_t n) { return n; }
  bool end(bool) { return true; }
  void abort() {}
};
inline PretendUpdate Update;
enum { HTTP_GET, HTTP_POST, UPLOAD_FILE_START, UPLOAD_FILE_WRITE, UPLOAD_FILE_END, UPLOAD_FILE_ABORTED };
struct HTTPUpload { int status = 0; String filename; uint8_t buf[8]; size_t currentSize = 8; };
struct WebServer {
  HTTPUpload now;
  std::function<void()> finish, receive;
  int page = 0;  // number of the last page sent: 200 is good, 400 is an error
  explicit WebServer(int) {}
  void on(const char*, int, std::function<void()>) {}
  void on(const char*, int, std::function<void()> f, std::function<void()> r) { finish = f; receive = r; }
  void begin() {}
  void send(int code, const char*, const char*) { page = code; }
  void send_P(int code, const char*, const char*) { page = code; }
  HTTPUpload& upload() { return now; }
  // Like the real one, this does not return before the whole file is through.
  void handleClient() { if (browser) { auto b = browser; browser = nullptr; b(*this); } }
};
