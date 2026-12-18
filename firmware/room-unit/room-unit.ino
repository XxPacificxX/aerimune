// Aerimune room unit: safe student prototype
// ------------------------------------------------------------
// Board:   ESP32 dev board (any ESP32-WROOM-32 board)
// Sensor:  Sensirion SCD40 or SCD41 CO2 sensor (I2C)
// Output:  a 5 V USB fan switched by a logic-level MOSFET module
//
// What it does: measures CO2 as a stand-in for "how stale is this room's air",
// runs the same Sense -> Decide -> Respond loop as the Aerimune simulation,
// signs every reading with HMAC-SHA256, and sends it to the building hub
// (python -m aerimune.hub). If the hub can't be reached, it falls back to
// its own local rule so the room is never left without fresh air.
//
// SAFETY: low voltage only (USB 5 V). No mains wiring, no UV-C lamps and no
// biological material are part of this prototype.
//
// Libraries (Arduino Library Manager):
//   - "Sensirion I2C SCD4x" by Sensirion
//   - ESP32 board package (includes WiFi, HTTPClient and mbedtls)

#include <Arduino.h>
#include <Wire.h>
#include <WiFi.h>
#include <HTTPClient.h>
#include <SensirionI2cScd4x.h>
#include "mbedtls/md.h"

// ---- settings: change these for your setup ----------------------------
const char* WIFI_SSID     = "YOUR_WIFI_NAME";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";
const char* HUB_URL       = "http://192.168.1.50:8080/reading";  // computer running the hub
const char* DEVICE_ID     = "sensor-01";
const char* DEVICE_KEY    = "demo-key-change-me";   // must match the hub's --key
const int   FAN_PIN       = 25;                     // MOSFET module signal pin

// Decision rules (same idea as aerimune/decision.py)
const float ALERT_LINE       = 45.0;  // index 0-100
const int   CONFIRM_COUNT    = 2;     // readings in a row over the line
const float RELEASE_FRACTION = 0.5;   // switch off below half the line
// -----------------------------------------------------------------------

SensirionI2cScd4x scd4x;
long tick = 0;
int  overCount = 0;
bool alertOn = false;

// CO2 ppm -> 0-100 index. 400 ppm (outdoor air) = 0, 2000 ppm = 100.
float co2ToIndex(uint16_t ppm) {
  float idx = (ppm - 400.0f) / 16.0f;
  if (idx < 0) idx = 0;
  if (idx > 100) idx = 100;
  return roundf(idx * 10.0f) / 10.0f;   // one decimal place, matches the hub
}

// HMAC-SHA256 over the same JSON text the hub builds:
//   {"d": "<device>", "i": <index>, "t": <tick>}
String signReading(long t, float index) {
  char payload[128];
  snprintf(payload, sizeof(payload), "{\"d\": \"%s\", \"i\": %.1f, \"t\": %ld}", DEVICE_ID, index, t);
  uint8_t mac[32];
  mbedtls_md_context_t ctx;
  mbedtls_md_init(&ctx);
  mbedtls_md_setup(&ctx, mbedtls_md_info_from_type(MBEDTLS_MD_SHA256), 1);
  mbedtls_md_hmac_starts(&ctx, (const uint8_t*)DEVICE_KEY, strlen(DEVICE_KEY));
  mbedtls_md_hmac_update(&ctx, (const uint8_t*)payload, strlen(payload));
  mbedtls_md_hmac_finish(&ctx, mac);
  mbedtls_md_free(&ctx);
  char hex[65];
  for (int i = 0; i < 32; i++) sprintf(hex + 2 * i, "%02x", mac[i]);
  hex[64] = 0;
  return String(hex);
}

// Local fallback rule, used when the hub is unreachable.
void localDecide(float index) {
  if (index >= ALERT_LINE) overCount++; else overCount = 0;
  if (!alertOn && overCount >= CONFIRM_COUNT) alertOn = true;
  if (alertOn && index < ALERT_LINE * RELEASE_FRACTION) alertOn = false;
}

void setFan(bool on) {
  digitalWrite(FAN_PIN, on ? HIGH : LOW);
}

// Returns true if the hub answered; sets fan from the hub's command.
bool sendToHub(long t, float index) {
  if (WiFi.status() != WL_CONNECTED) return false;
  HTTPClient http;
  http.begin(HUB_URL);
  http.addHeader("Content-Type", "application/json");
  char body[256];
  snprintf(body, sizeof(body),
           "{\"device\":\"%s\",\"tick\":%ld,\"index\":%.1f,\"tag\":\"%s\"}",
           DEVICE_ID, t, index, signReading(t, index).c_str());
  int code = http.POST(body);
  bool ok = false;
  if (code == 200) {
    String resp = http.getString();
    alertOn = resp.indexOf("\"ventilation\": \"boost\"") >= 0;
    ok = true;
  } else {
    Serial.printf("hub refused reading: HTTP %d\n", code);
  }
  http.end();
  return ok;
}

void setup() {
  Serial.begin(115200);
  pinMode(FAN_PIN, OUTPUT);
  setFan(false);

  Wire.begin();
  scd4x.begin(Wire, SCD40_I2C_ADDR_62);
  scd4x.stopPeriodicMeasurement();
  scd4x.startPeriodicMeasurement();   // a new reading every 5 seconds

  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.println("Aerimune room unit starting");
}

void loop() {
  delay(5000);
  uint16_t co2 = 0;
  float tempC = 0, rh = 0;
  if (scd4x.readMeasurement(co2, tempC, rh) != 0 || co2 == 0) {
    Serial.println("sensor not ready");
    return;
  }
  tick++;
  float index = co2ToIndex(co2);
  if (!sendToHub(tick, index)) {
    localDecide(index);   // hub down: keep protecting the room on our own
  }
  setFan(alertOn);
  Serial.printf("t=%ld  CO2=%u ppm  index=%.1f  fan=%s\n", tick, co2, index, alertOn ? "ON" : "off");
}
