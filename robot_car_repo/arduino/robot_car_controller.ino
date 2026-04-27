#include <Servo.h>
#include <Arduino.h>

#define motorStandby 3
#define ENA 5
#define ENB 6
#define IN1 7
#define IN2 8
#define IN3 9
#define IN4 11

#define PINServo 10
#define trig 13
#define echo 12

Servo myservo;
const int SERVO_CENTER = 100;

void sendLine(const String &message) { Serial.println(message); }

int clampInt(int value, int low, int high) {
  if (value < low) return low;
  if (value > high) return high;
  return value;
}

void setMotorSpeed(int motorID, int speed) {
  speed = clampInt(speed, -255, 255);
  int pwm = abs(speed);

  if (pwm == 0) {
    if (motorID == 1) {
      analogWrite(ENA, 0);
      digitalWrite(IN1, LOW);
      digitalWrite(IN2, LOW);
    } else if (motorID == 2) {
      analogWrite(ENB, 0);
      digitalWrite(IN3, LOW);
      digitalWrite(IN4, LOW);
    } else {
      sendLine("ERR:BAD_MOTOR_ID");
      return;
    }
    sendLine("OK:MOT:" + String(motorID) + ",0");
    return;
  }

  digitalWrite(motorStandby, HIGH);

  if (motorID == 1) {
    if (speed > 0) {
      digitalWrite(IN1, HIGH);
      digitalWrite(IN2, LOW);
    } else {
      digitalWrite(IN1, LOW);
      digitalWrite(IN2, HIGH);
    }
    analogWrite(ENA, pwm);
    sendLine("OK:MOT:1," + String(speed));
  } else if (motorID == 2) {
    if (speed > 0) {
      digitalWrite(IN3, HIGH);
      digitalWrite(IN4, LOW);
    } else {
      digitalWrite(IN3, LOW);
      digitalWrite(IN4, HIGH);
    }
    analogWrite(ENB, pwm);
    sendLine("OK:MOT:2," + String(speed));
  } else {
    sendLine("ERR:BAD_MOTOR_ID");
  }
}

void stopMotors() {
  analogWrite(ENA, 0);
  analogWrite(ENB, 0);
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, LOW);
  digitalWrite(motorStandby, LOW);
  sendLine("OK:STOP");
}

void setServoAngle(int angle) {
  int servoCommand = SERVO_CENTER + angle;
  if (servoCommand < 0) servoCommand = 0;
  if (servoCommand > 180) servoCommand = 180;
  myservo.write(servoCommand);
  sendLine("OK:SRV:" + String(angle));
}

void handleMotorCommand(const String &command) {
  int colonIndex = command.indexOf(':');
  int commaIndex = command.indexOf(',');
  if (colonIndex < 0 || commaIndex < 0 || commaIndex <= colonIndex) {
    sendLine("ERR:MOT_PARSE");
    return;
  }
  int motorID = command.substring(colonIndex + 1, commaIndex).toInt();
  int speed = command.substring(commaIndex + 1).toInt();
  setMotorSpeed(motorID, speed);
}

void setup() {
  pinMode(motorStandby, OUTPUT);
  pinMode(ENA, OUTPUT);
  pinMode(ENB, OUTPUT);
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);
  pinMode(trig, OUTPUT);
  pinMode(echo, INPUT);

  Serial.begin(9600);
  Serial.setTimeout(50);

  myservo.attach(PINServo, 500, 2400);
  myservo.write(SERVO_CENTER);

  stopMotors();
  delay(500);
  sendLine("READY");
}

void loop() {
  if (Serial.available() <= 0) return;
  String command = Serial.readStringUntil(';');
  command.trim();
  if (command.length() == 0) return;
  sendLine("RX:" + command);
  if (command.startsWith("MOT:")) {
    handleMotorCommand(command);
  } else if (command == "STOP") {
    stopMotors();
  } else {
    sendLine("ERR:UNKNOWN_CMD");
  }
}
