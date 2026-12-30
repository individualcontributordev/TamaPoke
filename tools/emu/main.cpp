// Windowless driver: feeds a touch script to the real sketch and saves frames.
#include "Arduino.h"
#include "Arduino_GFX_Library.h"
#include "Preferences.h"
#include "pet.h"
#include <iostream>
#include <sstream>
#include <string>
uint32_t g_seed = 0xC0FFEE;
FakeSerial Serial; FakeESP ESP; FakeWire Wire;
volatile int g_touchX = 0, g_touchY = 0; volatile bool g_touchDown = false;
static uint32_t g_ms = 1000;
uint32_t millis() { return g_ms; }
void emuSetTimeScale(uint32_t) {}
uint32_t emuTimeScale() { return 1; }
void FakeESP::restart() { exit(0); }
static std::string g_line;
int FakeSerial::available() { return (int)g_line.size(); }
String FakeSerial::readStringUntil(char) { String s(g_line); g_line.clear(); return s; }
extern Arduino_Canvas *gfx;
extern Pet pet;
extern uint8_t starterRegion, starterPage;
extern uint32_t confirmUntil;
void setup(); void loop();
void emuSetSpriteDir(const char *);
static void run(uint32_t ms) { for (uint32_t t = 0; t < ms; t += 20) { g_ms += 20; if (g_touchDown) emuFireInterrupt(); loop(); } }
static void press(int x, int y) { g_touchX = x; g_touchY = y; g_touchDown = true; emuFireInterrupt(); }
static void lift() { g_touchDown = false; emuFireInterrupt(); run(400); }
static void shot(const std::string &name) {
  FILE *f = fopen((name + ".ppm").c_str(), "wb");
  fprintf(f, "P6 466 466 255\n");
  const uint16_t *b = gfx->buffer();
  for (int y = 0; y < 466; y++) for (int x = 0; x < 466; x++) {
    uint16_t c = b[y * 466 + x];
    uint8_t p[3] = { (uint8_t)((c >> 11) * 255 / 31), (uint8_t)(((c >> 5) & 63) * 255 / 63), (uint8_t)((c & 31) * 255 / 31) };
    if ((x - 233) * (x - 233) + (y - 233) * (y - 233) > 233 * 233) p[0] = p[1] = p[2] = 0;
    fwrite(p, 1, 3, f);
  }
  fclose(f);
}
static int value(const std::string &key) {
  if (key == "species") return pet.speciesId;
  if (key == "egg") return pet.isEgg();
  if (key == "starter") return pet.awaitingStarter();
  if (key == "region") return starterRegion;
  if (key == "page") return starterPage;
  if (key == "confirm") return confirmUntil != 0;
  if (key == "ceremony") return pet.ceremony;
  if (key == "dex") return pet.registeredCount();
  fprintf(stderr, "unknown key %s\n", key.c_str());
  exit(2);
}
void startBattleWith(int16_t forcedDex, uint8_t forcedLevel, int8_t forcedShiny);  // in the sketch

int main() {
  if (const char *dir = getenv("EMU_SPRITES")) emuSetSpriteDir(dir);
  setup(); run(500);
  int lineNo = 0, failures = 0;
  std::string line;
  while (std::getline(std::cin, line)) {
    lineNo++;
    std::istringstream in(line); std::string cmd, a; int x, y, x2, y2; in >> cmd;
    if (cmd == "tap") { in >> x >> y; press(x, y); run(100); lift(); }
    else if (cmd == "hold") { in >> x >> y >> x2; press(x, y); run(x2); lift(); }
    else if (cmd == "press") { in >> x >> y; press(x, y); }
    else if (cmd == "lift") lift();
    else if (cmd == "swipe") { in >> x >> y >> x2 >> y2; press(x, y); run(60); g_touchX = x2; g_touchY = y2; run(100); lift(); }
    else if (cmd == "wait") { in >> x; run(x); }
    else if (cmd == "shiny") { in >> x; pet.shiny = x != 0; }
    else if (cmd == "stone") { int k, n; in >> k >> n; if (k >= 1 && k <= STONE_COUNT) pet.stones[k - 1] = n; }
    else if (cmd == "bond") { in >> x; pet.bond = x; }
    else if (cmd == "species") { in >> x; pet.speciesId = x; run(200); }
    else if (cmd == "age") { in >> x; pet.ageMinutes = x; run(200); }  // minutes; 60 per level
    else if (cmd == "battle") { int d, l; in >> d >> l; startBattleWith(d, l, 0); run(200); }
    else if (cmd == "serial") { std::getline(in, a); g_line = a.substr(1); run(200); }
    else if (cmd == "shot") { in >> a; shot(a); }
    else if (cmd == "expect") {
      while (in >> a) {
        size_t eq = a.find('=');
        std::string key = a.substr(0, eq);
        int want = atoi(a.c_str() + eq + 1), got = value(key);
        if (got != want) { printf("FAIL line %d: %s is %d, expected %d\n", lineNo, key.c_str(), got, want); failures++; }
      }
    }
    else if (!cmd.empty() && cmd[0] != '#') { fprintf(stderr, "line %d: unknown command %s\n", lineNo, cmd.c_str()); return 2; }
  }
  return failures ? 1 : 0;
}
