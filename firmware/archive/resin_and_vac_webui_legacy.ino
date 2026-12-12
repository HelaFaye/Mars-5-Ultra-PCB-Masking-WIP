// ARCHIVED LEGACY SNAPSHOT — DO NOT BUILD OR FLASH.
// This was the original ZIP firmware, retained for historical comparison only.
// It starts an open fallback access point and exposes unauthenticated actuator
// endpoints. It also enables unqualified automatic vacuum and servo flipping.
// The canonical PlatformIO source is ../platformio/src/main.cpp, whose current
// baseline hard-disables all actuator and network functions.

#include <WiFi.h>
#include <WebServer.h>
#include <ESPmDNS.h>
#include <Preferences.h>
#include <AccelStepper.h>

const char* WIFI_SSID = "YOUR_WIFI_SSID";
const char* WIFI_PASS = "YOUR_WIFI_PASSWORD";
const char* AP_SSID = "Mars5-Dispenser";

#define STEP_PIN 1
#define DIR_PIN 2
#define EN_PIN 10
#define BTN_SMALL 4
#define BTN_MED 5
#define BTN_LARGE 6
#define BTN_PRIME 7
#define VAC_PIN 8
#define BTN_VAC 9
#define TRIG_Z_HOME 11
#define TRIG_UV_ON 12
#define SERVO_GRIP_PIN 13
#define SERVO_FLIP_PIN 14
#define GRIP_OPEN_DEG 25
#define GRIP_CLOSED_DEG 115
#define FLIP_HOME_DEG 0
#define FLIP_WIPE_DEG 90
#define FLIP_FINISH_DEG 180

Preferences prefs;
float stepsPerUl = 28.5;
float suckBackUl = 45.0;
float filmThickness = 35.0;
AccelStepper pump(AccelStepper::DRIVER, STEP_PIN, DIR_PIN);
WebServer server(80);
bool vacState = false;
bool flipperEnabled = true;
bool syncAutoVac = true;
int currentGripDeg = GRIP_OPEN_DEG;
int currentFlipDeg = FLIP_HOME_DEG;
unsigned long autoVacDelayMs = 100;
unsigned long lastVacBtn = 0;
unsigned long uvOnSinceMs = 0;
unsigned long vacArmAtMs = 0;
bool uvWasActive = false;

void writeServoDeg(uint8_t pin, uint8_t ch, int deg) {
  int clamped = constrain(deg, 0, 180);
  uint32_t us = map(clamped, 0, 180, 500, 2400);
  uint32_t duty = (us * 16383UL) / 20000UL;
#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcWrite(pin, duty);
#else
  ledcWrite(ch, duty);
#endif
}
void setGripAngle(int deg) { currentGripDeg = deg; if (flipperEnabled) writeServoDeg(SERVO_GRIP_PIN, 0, deg); }
void setFlipAngle(int deg) { currentFlipDeg = deg; if (flipperEnabled) writeServoDeg(SERVO_FLIP_PIN, 1, deg); }

enum PumpPhase { PUMP_IDLE, PUMP_FORWARD, PUMP_PAUSE, PUMP_RETRACT, PUMP_PRIMING };
PumpPhase pumpPhase = PUMP_IDLE;
unsigned long phaseTimer = 0;
long pendingRetractSteps = 0;
bool prevSmall = HIGH, prevMed = HIGH, prevLarge = HIGH;

void setVacuum(bool enable) { vacState = enable; digitalWrite(VAC_PIN, vacState ? HIGH : LOW); }
bool isCarriageAtContact() { return digitalRead(TRIG_Z_HOME) == LOW; }

bool startDispense(float target_ul) {
  if (pumpPhase != PUMP_IDLE || target_ul <= 0 || target_ul > 2500) return false;
  digitalWrite(EN_PIN, LOW);
  delay(5);
  long forwardSteps = (long)((target_ul + suckBackUl) * stepsPerUl);
  pendingRetractSteps = (long)(suckBackUl * stepsPerUl);
  pump.setCurrentPosition(0);
  pump.moveTo(forwardSteps);
  pumpPhase = PUMP_FORWARD;
  return true;
}
bool startPrime(float sec) {
  if (pumpPhase != PUMP_IDLE || sec <= 0 || sec > 15) return false;
  digitalWrite(EN_PIN, LOW);
  delay(5);
  pump.setSpeed(1800);
  pendingRetractSteps = (long)(suckBackUl * stepsPerUl);
  phaseTimer = millis() + (unsigned long)(sec * 1000.0);
  pumpPhase = PUMP_PRIMING;
  return true;
}
void updatePumpStateMachine() {
  switch (pumpPhase) {
    case PUMP_IDLE: break;
    case PUMP_FORWARD:
      pump.run();
      if (pump.distanceToGo() == 0) { phaseTimer = millis() + 150; pumpPhase = PUMP_PAUSE; }
      break;
    case PUMP_PAUSE:
      if (millis() >= phaseTimer) { pump.move(-pendingRetractSteps); pumpPhase = PUMP_RETRACT; }
      break;
    case PUMP_PRIMING:
      pump.runSpeed();
      if (millis() >= phaseTimer) { pump.move(-pendingRetractSteps); pumpPhase = PUMP_RETRACT; }
      break;
    case PUMP_RETRACT:
      pump.run();
      if (pump.distanceToGo() == 0) { digitalWrite(EN_PIN, HIGH); pumpPhase = PUMP_IDLE; }
      break;
  }
}

const char INDEX_HTML[] PROGMEM = R"rawliteral(
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mars 5 Ultra PCB Station</title></head><body>
<!-- The original archive's web UI was only a placeholder. -->
</body></html>
)rawliteral";

void handleRoot() { server.send_P(200, "text/html", INDEX_HTML); }
void handleCfg() {
  server.send(200, "application/json", "{\"s\":" + String(stepsPerUl, 1) + ",\"sb\":" + String(suckBackUl, 0) + ",\"t\":" + String(filmThickness, 0) + ",\"vac\":" + String(vacState ? "true" : "false") + ",\"zHome\":" + String(isCarriageAtContact() ? "true" : "false") + ",\"uvOn\":" + String(digitalRead(TRIG_UV_ON) == LOW ? "true" : "false") + ",\"sync\":" + String(syncAutoVac ? "true" : "false") + ",\"flipper\":" + String(flipperEnabled ? "true" : "false") + ",\"gripDeg\":" + String(currentGripDeg) + ",\"flipDeg\":" + String(currentFlipDeg) + "}");
}
void handleVac() { setVacuum(server.hasArg("state") ? server.arg("state") == "1" : !vacState); server.send(200, "application/json", "{\"vac\":" + String(vacState ? "true" : "false") + "}"); }
void handleSync() {
  if (server.hasArg("auto")) syncAutoVac = (server.arg("auto") == "1");
  server.send(200, "application/json", "{\"sync\":" + String(syncAutoVac ? "true" : "false") + ",\"zHome\":" + String(isCarriageAtContact() ? "true" : "false") + "}");
}
void handleFlip() {
  if (!flipperEnabled) { server.send(400, "text/plain", "Flipper disabled in firmware config"); return; }
  if (isCarriageAtContact()) { server.send(409, "text/plain", "Carriage at Z=0 endstop; raise Z to park before flipping"); return; }
  String cmd = server.arg("cmd");
  if (cmd == "clamp") setGripAngle(GRIP_CLOSED_DEG);
  else if (cmd == "release") setGripAngle(GRIP_OPEN_DEG);
  else if (cmd == "wash_pos") { setGripAngle(GRIP_CLOSED_DEG); delay(250); setVacuum(false); setFlipAngle(FLIP_WIPE_DEG); }
  else if (cmd == "flip180") { setGripAngle(GRIP_CLOSED_DEG); setFlipAngle(FLIP_FINISH_DEG); delay(450); setVacuum(true); setGripAngle(GRIP_OPEN_DEG); }
  else if (cmd == "home") { setFlipAngle(FLIP_HOME_DEG); setGripAngle(GRIP_OPEN_DEG); }
  else { server.send(400, "text/plain", "Unknown flip command"); return; }
  server.send(200, "application/json", "{\"gripDeg\":" + String(currentGripDeg) + ",\"flipDeg\":" + String(currentFlipDeg) + ",\"vac\":" + String(vacState ? "true" : "false") + "}");
}
void handleDose() {
  if (isCarriageAtContact()) { server.send(409, "text/plain", "Carriage at Z=0 endstop; raise Z before dispensing"); return; }
  float ul = server.arg("ul").toFloat();
  if (ul <= 0 || ul > 2500) { server.send(400, "text/plain", "Out of range (1-2500 uL)"); return; }
  if (!startDispense(ul)) { server.send(409, "text/plain", "Pump busy"); return; }
  server.send(200, "text/plain", "Dispensing " + String(ul, 0) + " uL");
}
void handlePrime() {
  float sec = server.arg("sec").toFloat();
  if (sec <= 0 || sec > 15) { server.send(400, "text/plain", "Prime range 0.1-15s"); return; }
  if (!startPrime(sec)) { server.send(409, "text/plain", "Pump busy"); return; }
  server.send(200, "text/plain", "Priming " + String(sec, 1) + "s");
}
void handleSave() {
  if (server.hasArg("s")) stepsPerUl = server.arg("s").toFloat();
  if (server.hasArg("sb")) suckBackUl = server.arg("sb").toFloat();
  if (server.hasArg("t")) filmThickness = server.arg("t").toFloat();
  prefs.begin("pump", false); prefs.putFloat("s", stepsPerUl); prefs.putFloat("sb", suckBackUl); prefs.putFloat("t", filmThickness); prefs.end();
  server.send(200, "text/plain", "Saved to Flash");
}
void updateSyncTriggers() {
  if (!syncAutoVac) return;
  bool uvNow = (digitalRead(TRIG_UV_ON) == LOW);
  if (uvNow && !uvWasActive) uvOnSinceMs = millis();
  else if (!uvNow && uvWasActive && millis() - uvOnSinceMs >= 800) {
    vacArmAtMs = millis() + autoVacDelayMs;
    Serial.println("[SYNC] UV exposure end detected; vacuum armed");
  }
  uvWasActive = uvNow;
  if (vacArmAtMs > 0 && millis() >= vacArmAtMs) { vacArmAtMs = 0; setVacuum(true); }
}
void setup() {
  Serial.begin(115200);
  prefs.begin("pump", true);
  stepsPerUl = prefs.getFloat("s", 28.5); suckBackUl = prefs.getFloat("sb", 45.0); filmThickness = prefs.getFloat("t", 35.0);
  prefs.end();
  pinMode(EN_PIN, OUTPUT); digitalWrite(EN_PIN, HIGH);
  pinMode(VAC_PIN, OUTPUT); digitalWrite(VAC_PIN, LOW);
  for (int p : {BTN_SMALL, BTN_MED, BTN_LARGE, BTN_PRIME, BTN_VAC, TRIG_Z_HOME, TRIG_UV_ON}) pinMode(p, INPUT_PULLUP);
#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcAttach(SERVO_GRIP_PIN, 50, 14); ledcAttach(SERVO_FLIP_PIN, 50, 14);
#else
  ledcSetup(0, 50, 14); ledcAttachPin(SERVO_GRIP_PIN, 0);
  ledcSetup(1, 50, 14); ledcAttachPin(SERVO_FLIP_PIN, 1);
#endif
  setGripAngle(GRIP_OPEN_DEG); setFlipAngle(FLIP_HOME_DEG);
  pump.setMaxSpeed(2400); pump.setAcceleration(4000);
  WiFi.mode(WIFI_STA); WiFi.begin(WIFI_SSID, WIFI_PASS);
  unsigned long t0 = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - t0 < 7000) delay(250);
  if (WiFi.status() == WL_CONNECTED) MDNS.begin("resin-pump");
  else { WiFi.mode(WIFI_AP); WiFi.softAP(AP_SSID); }
  server.on("/", handleRoot); server.on("/cfg", handleCfg); server.on("/vac", handleVac); server.on("/sync", handleSync);
  server.on("/flip", handleFlip); server.on("/dose", handleDose); server.on("/prime", handlePrime); server.on("/cal", handleDose); server.on("/save", handleSave);
  server.begin();
}
void loop() {
  server.handleClient();
  updateSyncTriggers();
  if (digitalRead(BTN_VAC) == LOW && millis() - lastVacBtn > 350) { lastVacBtn = millis(); setVacuum(!vacState); }
  updatePumpStateMachine();
  bool sNow = digitalRead(BTN_SMALL), mNow = digitalRead(BTN_MED), lNow = digitalRead(BTN_LARGE);
  if (!isCarriageAtContact()) {
    if (prevSmall == HIGH && sNow == LOW) startDispense(120);
    if (prevMed == HIGH && mNow == LOW) startDispense(280);
    if (prevLarge == HIGH && lNow == LOW) startDispense(550);
  }
  prevSmall = sNow; prevMed = mNow; prevLarge = lNow;
  if (pumpPhase == PUMP_IDLE && digitalRead(BTN_PRIME) == LOW) {
    digitalWrite(EN_PIN, LOW); pump.setSpeed(1800);
    while (digitalRead(BTN_PRIME) == LOW) { pump.runSpeed(); server.handleClient(); }
    pump.move(-(long)(suckBackUl * stepsPerUl)); pumpPhase = PUMP_RETRACT;
  }
}
