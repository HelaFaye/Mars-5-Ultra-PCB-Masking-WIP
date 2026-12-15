// Mars 5 Ultra PCB station — ESP32-S3 local controller baseline.
//
// SAFETY: no pump, vacuum, servo, network, or printer actuation is enabled by
// this baseline. Do not change MARS5_ENABLE_ACTUATORS until the power path,
// board pinout, driver current, fluid handling, physical E-stop, and actuator
// fault behavior have been reviewed and bench-qualified.

#include <Arduino.h>
#include <driver/gpio.h>
#include <Preferences.h>
#include <AccelStepper.h>
#include <math.h>

#ifndef MARS5_ENABLE_ACTUATORS
#define MARS5_ENABLE_ACTUATORS 0
#endif

static_assert(MARS5_ENABLE_ACTUATORS == 0,
              "Actuator enable requires a separate reviewed hardware-safety change");

namespace pins {
constexpr uint8_t step = 1;
constexpr uint8_t direction = 2;
constexpr uint8_t enable = 10; // Board-specific assignment; verify exact SuperMini revision.
constexpr uint8_t buttonSmall = 4;
constexpr uint8_t buttonMedium = 5;
constexpr uint8_t buttonLarge = 6;
constexpr uint8_t buttonPrime = 7;
constexpr uint8_t vacuumOutput = 8;
constexpr uint8_t buttonVacuum = 9;
}

namespace calibration {
constexpr float defaultStepsPerUl = 28.5f;
constexpr float defaultSuckBackUl = 45.0f;
constexpr float defaultFilmThicknessUm = 35.0f;
constexpr float minStepsPerUl = 5.0f;
constexpr float maxStepsPerUl = 100.0f;
constexpr float maxSuckBackUl = 150.0f;
constexpr float minFilmThicknessUm = 15.0f;
constexpr float maxFilmThicknessUm = 80.0f;
}

Preferences preferences;
AccelStepper pump(AccelStepper::DRIVER, pins::step, pins::direction);

float stepsPerUl = calibration::defaultStepsPerUl;
float suckBackUl = calibration::defaultSuckBackUl;
float filmThicknessUm = calibration::defaultFilmThicknessUm;

enum class PumpPhase : uint8_t {
  Idle,
  Forward,
  Pause,
  Retract,
  Priming,
};

PumpPhase pumpPhase = PumpPhase::Idle;
unsigned long phaseDeadlineMs = 0;
long pendingRetractSteps = 0;

bool validCalibration() {
  return isfinite(stepsPerUl) &&
         stepsPerUl >= calibration::minStepsPerUl &&
         stepsPerUl <= calibration::maxStepsPerUl &&
         isfinite(suckBackUl) &&
         suckBackUl >= 0.0f &&
         suckBackUl <= calibration::maxSuckBackUl &&
         isfinite(filmThicknessUm) &&
         filmThicknessUm >= calibration::minFilmThicknessUm &&
         filmThicknessUm <= calibration::maxFilmThicknessUm;
}

void loadCalibration() {
  // Read-only open fails with NOT_FOUND until the namespace has been written;
  // the Arduino core logs that as an error. Treat it as "no stored calibration".
  if (!preferences.begin("pump", true)) {
    stepsPerUl = calibration::defaultStepsPerUl;
    suckBackUl = calibration::defaultSuckBackUl;
    filmThicknessUm = calibration::defaultFilmThicknessUm;
    Serial.println("[INFO] No stored pump calibration; defaults loaded in RAM.");
    return;
  }
  stepsPerUl = preferences.getFloat("s", calibration::defaultStepsPerUl);
  suckBackUl = preferences.getFloat("sb", calibration::defaultSuckBackUl);
  filmThicknessUm = preferences.getFloat("t", calibration::defaultFilmThicknessUm);
  preferences.end();

  if (!validCalibration()) {
    stepsPerUl = calibration::defaultStepsPerUl;
    suckBackUl = calibration::defaultSuckBackUl;
    filmThicknessUm = calibration::defaultFilmThicknessUm;
    Serial.println("[SAFE] Invalid stored calibration; defaults loaded in RAM.");
  }
}

void forceSafeOutputs() {
  // EN is active-low on the assumed driver wiring: HIGH disables the driver.
  // Latch the safe level BEFORE pinMode() enables the output driver. The output
  // latch resets to 0, and Arduino's digitalWrite() is ignored until pinMode()
  // has registered the pin, so pinMode-then-digitalWrite drove EN low (driver
  // enabled) between the two calls. qemu_esp32 with the board EN pull-up
  // modelled showed a ~1 ms low pulse at boot (2026-12-15, emulated time).
  // gpio_set_level() writes the latch regardless of direction, and pinMode()'s
  // gpio_config() leaves it unchanged.
  gpio_set_level(static_cast<gpio_num_t>(pins::enable), 1);
  gpio_set_level(static_cast<gpio_num_t>(pins::vacuumOutput), 0);
  pinMode(pins::enable, OUTPUT);
  digitalWrite(pins::enable, HIGH);
  pinMode(pins::vacuumOutput, OUTPUT);
  digitalWrite(pins::vacuumOutput, LOW);
  pumpPhase = PumpPhase::Idle;
}

bool startDispense(float volumeUl) {
#if MARS5_ENABLE_ACTUATORS
  if (!validCalibration() || !isfinite(volumeUl) ||
      volumeUl <= 0.0f || volumeUl > 2500.0f ||
      pumpPhase != PumpPhase::Idle) {
    return false;
  }
  digitalWrite(pins::enable, LOW);
  delay(5);
  const long forwardSteps = static_cast<long>((volumeUl + suckBackUl) * stepsPerUl);
  pendingRetractSteps = static_cast<long>(suckBackUl * stepsPerUl);
  pump.setCurrentPosition(0);
  pump.moveTo(forwardSteps);
  pumpPhase = PumpPhase::Forward;
  return true;
#else
  (void)volumeUl;
  return false;
#endif
}

bool startPrime(float seconds) {
#if MARS5_ENABLE_ACTUATORS
  if (!validCalibration() || !isfinite(seconds) ||
      seconds <= 0.0f || seconds > 15.0f ||
      pumpPhase != PumpPhase::Idle) {
    return false;
  }
  digitalWrite(pins::enable, LOW);
  delay(5);
  pump.setSpeed(1800.0f);
  pendingRetractSteps = static_cast<long>(suckBackUl * stepsPerUl);
  phaseDeadlineMs = millis() + static_cast<unsigned long>(seconds * 1000.0f);
  pumpPhase = PumpPhase::Priming;
  return true;
#else
  (void)seconds;
  return false;
#endif
}

void setVacuum(bool enabled) {
#if MARS5_ENABLE_ACTUATORS
  digitalWrite(pins::vacuumOutput, enabled ? HIGH : LOW);
#else
  (void)enabled;
  digitalWrite(pins::vacuumOutput, LOW);
#endif
}

void updatePumpStateMachine() {
#if MARS5_ENABLE_ACTUATORS
  switch (pumpPhase) {
    case PumpPhase::Idle:
      break;
    case PumpPhase::Forward:
      pump.run();
      if (pump.distanceToGo() == 0) {
        phaseDeadlineMs = millis() + 150;
        pumpPhase = PumpPhase::Pause;
      }
      break;
    case PumpPhase::Pause:
      if (millis() >= phaseDeadlineMs) {
        pump.move(-pendingRetractSteps);
        pumpPhase = PumpPhase::Retract;
      }
      break;
    case PumpPhase::Priming:
      pump.runSpeed();
      if (millis() >= phaseDeadlineMs) {
        pump.move(-pendingRetractSteps);
        pumpPhase = PumpPhase::Retract;
      }
      break;
    case PumpPhase::Retract:
      pump.run();
      if (pump.distanceToGo() == 0) {
        digitalWrite(pins::enable, HIGH);
        pumpPhase = PumpPhase::Idle;
      }
      break;
  }
#else
  forceSafeOutputs();
#endif
}

void setup() {
  // Drive the driver-enable and vacuum outputs to their safe levels before any
  // serial, delay or NVS work. In qemu_esp32 (2026-12-15, -icount shift=3) this
  // drives EN ~46 ms of emulated time earlier than the former order (after
  // Serial.begin, delay(50) and the NVS read); emulated time is not wall-clock.
  // The interval from reset to this line (ROM, bootloader, core start-up) still
  // needs a hardware pull on the driver's EN input; firmware cannot cover it.
  forceSafeOutputs();
  Serial.begin(115200);
  delay(50);
  loadCalibration();

  pinMode(pins::buttonSmall, INPUT_PULLUP);
  pinMode(pins::buttonMedium, INPUT_PULLUP);
  pinMode(pins::buttonLarge, INPUT_PULLUP);
  pinMode(pins::buttonPrime, INPUT_PULLUP);
  pinMode(pins::buttonVacuum, INPUT_PULLUP);

  pump.setMaxSpeed(2400.0f);
  pump.setAcceleration(4000.0f);
  forceSafeOutputs();  // Re-assert after peripheral setup.

  Serial.println();
  Serial.println("Mars 5 Ultra PCB station controller");
  Serial.println("[SAFE] Network services are not compiled into this baseline.");
  Serial.println("[SAFE] Actuator enable is hard-disabled; no pump, vacuum, or servo command is accepted.");
  Serial.println("[INFO] Firmware compilation does not qualify the board pinout or external wiring.");
}

void loop() {
  // Local controls are sampled but intentionally do not actuate hardware.
  // A later actuator implementation must add a physical normally-closed E-stop,
  // a verified board/power design, fault handling, and non-blocking state logic.
  updatePumpStateMachine();
  delay(5);
}
