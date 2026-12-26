// GatiPramaan ESP32 firmware. One program, two roles.
//   ROLE_GATE    : radar + LED display + log     (at the village entry)
//   ROLE_WITNESS : radar + log, no display       (about 150 m further in)
// STATUS: core logic is tested on a laptop. This file has NOT yet run on a board.
#include <Arduino.h>
#include <Wire.h>
#include <SPI.h>
#include <LittleFS.h>
#include <WiFi.h>
#include <WebServer.h>
#include <RTClib.h>
#include <MD_Parola.h>
#include <MD_MAX72xx.h>
#include "gp_core.hpp"

#ifndef ROLE_WITNESS
#define ROLE_GATE 1
#endif
constexpr int RADAR_RX = 16, RADAR_TX = 17, LED_CS = 5;
constexpr int LIMIT_KMH = 50;                 // set to the notified limit
constexpr uint64_t SEED = 2027;               // publish before the trial
constexpr uint32_t TRIAL_START = 1798761600;  // trial day 1, 00:00 as set in the RTC
const char* AP_PASS = "change-me-please";     // change before use

RTC_DS3231 rtc;
WebServer server(80);
gp::Parser parser;
gp::Tracker tracker;
std::vector<gp::Target> targets;
#ifdef ROLE_GATE
MD_Parola led(MD_MAX72XX::FC16_HW, LED_CS, 4);
int shown = -1;
#endif
int32_t base_s = 0;
uint32_t base_ms = 0, last_frame = 0, last_sync = 0, last_tick = 0;

// Seconds since the trial began. Negative during the blank baseline days.
int32_t trial_s() { return base_s + (int32_t)((millis() - base_ms) / 1000); }
bool display_on() { int32_t t = trial_s(); return t >= 0 && gp::sign_on(t, SEED); }
void sync_clock() {
  base_s = (int32_t)(rtc.now().unixtime() - TRIAL_START);
  base_ms = last_sync = millis();
}
void log_event(int32_t t, int speed) {      // baseline goes to its own file
  File f = LittleFS.open(t < 0 ? "/baseline.csv" : "/log.csv", "a");
  if (f) { f.printf("%ld,%d\n", (long)t, speed); f.close(); }
}
void send_file(const char* path) {
  File f = LittleFS.open(path, "r");
  if (f) { server.streamFile(f, "text/csv"); f.close(); }
  else server.send(404, "text/plain", "no log yet");
}
void show(int speed) {
#ifdef ROLE_GATE
  if (speed == shown) return;
  shown = speed;
  led.displayClear();
  if (speed) led.print(String(speed));
#endif
}
void setup() {
  Serial.begin(115200);
  Serial1.begin(115200, SERIAL_8N1, RADAR_RX, RADAR_TX);
  Wire.begin();
  bool ok = rtc.begin() && LittleFS.begin(true);
  if (!ok || rtc.lostPower()) Serial.println("CHECK CLOCK/STORAGE: do not start the trial");
  sync_clock();
#ifdef ROLE_GATE
  led.begin(); led.setIntensity(8); led.displayClear();
#endif
  WiFi.softAP("GatiPramaan", AP_PASS);        // phone downloads the log on site
  server.on("/log.csv", [] { send_file("/log.csv"); });
  server.on("/baseline.csv", [] { send_file("/baseline.csv"); });
  server.begin();
}
void emit(const std::vector<gp::Event>& ev) {
  int32_t now = trial_s(); double nowd = millis() / 1000.0;
  for (auto& e : ev) log_event(now - (int32_t)(nowd - e.t), e.speed);
}
void loop() {
  while (Serial1.available())
    if (parser.feed(Serial1.read(), targets)) {
      last_frame = millis();
      emit(tracker.update(millis() / 1000.0, targets));
      show(gp::display_speed(targets, LIMIT_KMH, display_on()));
    }
  if (millis() - last_tick > 200) {
    last_tick = millis();
    // No frames for 1 s: close tracks and blank the sign. Never show an old speed.
    if (millis() - last_frame > 1000) { targets.clear(); emit(tracker.update(millis() / 1000.0, targets)); show(0); }
  }
  if (millis() - last_sync > 600000UL) sync_clock();
  server.handleClient();
}
