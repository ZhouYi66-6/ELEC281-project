// ELEC281 sonar: UNO R4 WiFi + HC-SR04 + positional SG90 servo.
// Starts IDLE. Commands, terminated by newline: SCAN, RANGE, STOP.
// Power the servo from the checked external supply, with common ground.
#include <Servo.h>

constexpr uint8_t TRIG_PIN = 7;
constexpr uint8_t ECHO_PIN = 8;
constexpr uint8_t SERVO_PIN = 9;
constexpr int MIN_ANGLE = 30;
constexpr int MAX_ANGLE = 150;
constexpr int ANGLE_STEP = 5;
constexpr unsigned long SETTLE_MS = 90;  // Tune using actual mount tests.
constexpr unsigned long FIRST_SETTLE_MS = 600;
constexpr unsigned long TRIGGER_INTERVAL_MS = 65; // HC-SR04: over 60 ms.
constexpr unsigned long ECHO_TIMEOUT_US = 25000;
constexpr int SERVO_MIN_US = 1000; // Conservative initial pulse window.
constexpr int SERVO_MAX_US = 2000; // Calibrate physical angles before reporting them.
static_assert(MIN_ANGLE >= 0 && MAX_ANGLE <= 180 && MIN_ANGLE < MAX_ANGLE,
              "Invalid scan limits");
static_assert(ANGLE_STEP > 0 && (MAX_ANGLE - MIN_ANGLE) % ANGLE_STEP == 0,
              "Step must divide the scan sector");

Servo scanner;
enum Mode { IDLE, SCANNING, RANGING };
void startMode(Mode requested); // Keep Arduino's generated prototypes after Mode.
Mode mode = IDLE;
int angle = 90;
int direction = 1;
unsigned long scanId = 0; // One ID per full outward-and-return cycle.
unsigned long movedAt = 0;
unsigned long settleTime = FIRST_SETTLE_MS;
unsigned long lastTrigger = 0;
char command[16];
uint8_t commandLength = 0;
bool commandOverflow = false;

void startMode(Mode requested) {
  mode = requested;
  scanId = 0;
  direction = 1;
  angle = requested == SCANNING ? MIN_ANGLE : 90;
  if (requested == IDLE) {
    scanner.detach(); // Stops control pulses; does not cut external power.
  } else {
    if (!scanner.attached()) scanner.attach(SERVO_PIN, SERVO_MIN_US, SERVO_MAX_US);
    scanner.write(angle);
    movedAt = millis();
    settleTime = FIRST_SETTLE_MS;
  }
  if (Serial) {
    Serial.print("#SESSION,");
    Serial.println(mode == SCANNING ? "SCAN" : mode == RANGING ? "RANGE" : "STOP");
    Serial.println("timestamp_ms,scan_id,angle_deg,distance_cm,status");
  }
}

void readCommands() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\r') continue;
    if (c == '\n') {
      command[commandLength] = '\0';
      if (commandOverflow) {
        Serial.println("#ERROR,COMMAND_TOO_LONG");
      } else if (strcmp(command, "SCAN") == 0) {
        startMode(SCANNING);
      } else if (strcmp(command, "RANGE") == 0) {
        startMode(RANGING);
      } else if (strcmp(command, "STOP") == 0) {
        startMode(IDLE);
      } else if (commandLength > 0) {
        Serial.println("#ERROR,USE_SCAN_RANGE_OR_STOP");
      }
      commandLength = 0;
      commandOverflow = false;
    } else if (commandLength < sizeof(command) - 1 && !commandOverflow) {
      command[commandLength++] = c;
    } else {
      commandOverflow = true;
    }
  }
}

const char* measureDistance(float &distance) {
  // A line already high cannot be a new, correctly associated echo.
  if (digitalRead(ECHO_PIN) == HIGH) return "ECHO_HIGH";
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(3);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  unsigned long duration = pulseIn(ECHO_PIN, HIGH, ECHO_TIMEOUT_US);
  if (duration == 0) return digitalRead(ECHO_PIN) == HIGH ? "ECHO_HIGH" : "NO_ECHO";
  distance = duration / 58.0f;
  return distance >= 2.0f && distance <= 400.0f ? "VALID" : "OUT_OF_RANGE";
}

void setup() {
  pinMode(TRIG_PIN, OUTPUT);
  digitalWrite(TRIG_PIN, LOW);
  pinMode(ECHO_PIN, INPUT);
  Serial.begin(115200);
  // Do not wait indefinitely for a computer or attach the servo at boot.
}

void loop() {
  readCommands();
  if (mode == IDLE) return;
  unsigned long now = millis();
  // Unsigned subtraction remains valid across millis() rollover.
  if (now - movedAt < settleTime || now - lastTrigger < TRIGGER_INTERVAL_MS) return;

  lastTrigger = now;
  float distance = 0.0f;
  const char* status = measureDistance(distance);
  if (Serial) {
    Serial.print(now);
    Serial.print(','); Serial.print(scanId);
    Serial.print(','); Serial.print(angle);
    Serial.print(',');
    if (strcmp(status, "VALID") == 0) Serial.print(distance, 1);
    Serial.print(','); Serial.println(status);
  }

  if (mode == SCANNING) {
    if (angle == MAX_ANGLE) direction = -1;
    else if (angle == MIN_ANGLE && direction < 0) {
      direction = 1;
      ++scanId;
    }
    angle += direction * ANGLE_STEP;
    scanner.write(angle);
  }
  movedAt = millis();
  settleTime = SETTLE_MS;
}
