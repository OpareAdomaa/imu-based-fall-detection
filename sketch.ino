#include <Wire.h>
#include <math.h>

const int MPU = 0x68;
const int ledPin = 8;

// Accelerometer variables
int16_t AccX, AccY, AccZ;

// Gyroscope variables
int16_t GyroX, GyroY, GyroZ;

// Fall detection variables
int fallConfirmationCount = 0;
bool fallAlreadyConfirmed = false;

// Fixed upright baseline
const float baselineRoll = 0.0;
const float baselinePitch = 0.0;

// Detection thresholds
const float ORIENTATION_THRESHOLD = 45.0;
const float ACCELERATION_THRESHOLD = 2.5;
const float GYROSCOPE_THRESHOLD = 100.0;


void readMPU6050() {

  Wire.beginTransmission(MPU);
  Wire.write(0x3B);
  Wire.endTransmission(false);

  Wire.requestFrom(MPU, 14, true);

  if (Wire.available() >= 14) {

    AccX = Wire.read() << 8 | Wire.read();
    AccY = Wire.read() << 8 | Wire.read();
    AccZ = Wire.read() << 8 | Wire.read();

    // Skip temperature readings
    Wire.read();
    Wire.read();

    GyroX = Wire.read() << 8 | Wire.read();
    GyroY = Wire.read() << 8 | Wire.read();
    GyroZ = Wire.read() << 8 | Wire.read();
  }
}


// Calculate roll angle
float calculateRoll() {

  float y = AccY / 16384.0;
  float z = AccZ / 16384.0;

  return atan2(y, z) * 180.0 / PI;
}


// Calculate pitch angle
float calculatePitch() {

  float x = AccX / 16384.0;
  float y = AccY / 16384.0;
  float z = AccZ / 16384.0;

  return atan2(-x, sqrt(pow(y, 2) + pow(z, 2)))
         * 180.0 / PI;
}


void setup() {

  Serial.begin(9600);
  Wire.begin();

  pinMode(ledPin, OUTPUT);

  // Wake up MPU6050
  Wire.beginTransmission(MPU);
  Wire.write(0x6B);
  Wire.write(0);
  Wire.endTransmission();

  delay(1000);

  Serial.println("MPU6050 Fall Detection Started");

  Serial.print("Fixed Baseline Roll: ");
  Serial.println(baselineRoll);

  Serial.print("Fixed Baseline Pitch: ");
  Serial.println(baselinePitch);
}


void loop() {

  readMPU6050();

  delay(500);

  // Convert acceleration readings to g
  float accX = AccX / 16384.0;
  float accY = AccY / 16384.0;
  float accZ = AccZ / 16384.0;

  // Calculate total acceleration
  float totalAcceleration = sqrt(
    pow(accX, 2) +
    pow(accY, 2) +
    pow(accZ, 2)
  );

  // Convert gyroscope readings to degrees per second
  float gyroX = GyroX / 131.0;
  float gyroY = GyroY / 131.0;
  float gyroZ = GyroZ / 131.0;

  // Calculate total gyroscope magnitude
  float totalGyroscope = sqrt(
    pow(gyroX, 2) +
    pow(gyroY, 2) +
    pow(gyroZ, 2)
  );

  // Calculate current orientation
  float roll = calculateRoll();
  float pitch = calculatePitch();

  // Calculate orientation changes
  float rollChange = fabs(roll - baselineRoll);
  float pitchChange = fabs(pitch - baselinePitch);

  bool orientationChanged =
    rollChange >= ORIENTATION_THRESHOLD ||
    pitchChange >= ORIENTATION_THRESHOLD;

  // Display sensor readings
  Serial.print("Acceleration: ");
  Serial.print(totalAcceleration);

  Serial.print(" g | Gyroscope: ");
  Serial.print(totalGyroscope);

  Serial.println(" deg/s");

  Serial.print("Roll: ");
  Serial.print(roll);

  Serial.print(" | Pitch: ");
  Serial.println(pitch);

  Serial.print("Roll Change: ");
  Serial.print(rollChange);

  Serial.print(" | Pitch Change: ");
  Serial.println(pitchChange);

  // Combined fall detection
  if (
    totalAcceleration >= ACCELERATION_THRESHOLD &&
    totalGyroscope >= GYROSCOPE_THRESHOLD &&
    orientationChanged
  ) {

    fallConfirmationCount++;

    // Confirm fall only once
    if (fallConfirmationCount >= 2 && !fallAlreadyConfirmed) {

      Serial.println("FALL CONFIRMED!");

      digitalWrite(ledPin, HIGH);

      fallAlreadyConfirmed = true;

    }

    // First qualifying reading
    else if (fallConfirmationCount == 1) {

      Serial.println("POTENTIAL FALL - CONFIRMING...");

    }

  }

  else {

    // Reset detection when conditions are no longer met
    fallConfirmationCount = 0;
    fallAlreadyConfirmed = false;

    if (
      totalAcceleration >= 1.5 ||
      totalGyroscope >= 80 ||
      orientationChanged
    ) {

      Serial.println("UNUSUAL MOVEMENT DETECTED!");
      digitalWrite(ledPin, HIGH);

    } else {

      Serial.println("NORMAL MOVEMENT");
      digitalWrite(ledPin, LOW);

    }

  }

  Serial.println("--------------------------");
}
