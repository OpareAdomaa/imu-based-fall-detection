# IMU-Based Stumble and Fall Detection System

A simulated prototype that uses an MPU6050 inertial measurement unit (IMU) and an Arduino Uno to flag unusual movement and detect potential falls. It was built and tested in the [Wokwi](https://wokwi.com) simulator, not on physical hardware.

## How it works

About twice a second, the Arduino reads the MPU6050 over I2C and calculates:

- **Total acceleration:** `sqrt(ax² + ay² + az²)`, in g
- **Total angular velocity:** `sqrt(gx² + gy² + gz²)`, in °/s
- **Roll and pitch:** estimated from the accelerometer and compared with a fixed upright reference of 0°

Each reading is then classified:

| Classification | Condition | LED |
|---|---|---|
| Normal movement | No threshold reached | Off |
| Unusual movement | Acceleration ≥ 1.5 g, **or** angular velocity ≥ 80 °/s, **or** tilt change ≥ 45° | On |
| Potential fall | Acceleration ≥ 2.5 g, **and** angular velocity ≥ 100 °/s, **and** tilt change ≥ 45° | Unchanged |
| Confirmed fall | Potential-fall conditions met on two consecutive readings | On |

The confirmation message prints once per event. When the fall conditions clear, the system resets and can detect another fall.

## Circuit

| Component | Pin | Arduino Uno |
|---|---|---|
| MPU6050 | VCC | 5V |
| MPU6050 | GND | GND |
| MPU6050 | SDA | A4 |
| MPU6050 | SCL | A5 |
| Red LED | Anode (+) | Pin 8, through a 1 kΩ resistor |
| Red LED | Cathode (−) | GND |

![Wokwi circuit](screenshots/circuit.png)

## Running the simulation

The original project is on Wokwi: [IMU-Based Stumble and Fall Detection System](https://wokwi.com/projects/484741970573059073). To run it from this repository instead:

1. Create a new Arduino Uno project on [Wokwi](https://wokwi.com).
2. Replace the contents of `sketch.ino` and `diagram.json` with the files in this repository.
3. Start the simulation and open the Serial Monitor.
4. Click the MPU6050 and move its sliders to simulate movement.

To simulate a fall, set acceleration to X = 2, Y = 2, Z = 0 and one rotation axis to 250.

## Testing

All tests were run on the final code in Wokwi, by setting the MPU6050 sliders to the values below.

| Test | Acceleration X, Y, Z (g) | Rotation (°/s) | Expected result | Wokwi result |
|---|---|---|---|---|
| Stationary | 0, 0, 1 | 0 | Normal movement | Passed |
| Ordinary movement | 0, 0.2, 1.2 | 50 on one axis | Normal movement | Passed |
| High rotation only | 0, 0, 1 | 120 on one axis | Unusual movement | Passed |
| High acceleration only | 1.5, 1.5, 2 | 0 | Unusual movement | Passed |
| Simulated fall | 2, 2, 0 | 250 on one axis | Potential fall, then confirmed | Passed |
| Fall conditions held | 2, 2, 0 | 250 on one axis | Confirmation printed only once | Passed |
| Recovery, then second fall | Fall, upright, fall | 250, 0, 250 | Confirmed, normal, confirmed again | Passed |

**Normal movement**

![Serial Monitor showing normal movement](screenshots/normal-movement.png)

**Confirmed fall**

![Serial Monitor showing a confirmed fall](screenshots/fall-confirmed.png)

## Limitations

- The system has only been tested in simulation, with slider values rather than recordings of real movement.
- The thresholds are experimental and not clinically validated. This is not a medical device.
- Readings are about 500 ms apart, and a fall needs two in a row. A real impact is usually much shorter and could be missed.
- The sensor uses its default ranges of ±2 g and ±250 °/s per axis, which could cut off the peaks of a real fall.
- Any tilt of 45° or more counts as unusual movement, so lying down normally also turns on the LED.
- The LED does not distinguish unusual movement from a confirmed fall. Only the Serial Monitor does.
- Roll and pitch come from the accelerometer alone, so fast movement distorts them.
- The fixed upright reference assumes one mounting position. A real wearable would need calibration.

## Future improvements

- Build and test the system with a physical Arduino and MPU6050.
- Sample faster, use wider sensor ranges, and detect a fall as a sequence: impact, change of orientation, then stillness.
- Combine accelerometer and gyroscope data (sensor fusion) for better orientation estimates.
- Tune the thresholds using recorded movement data.
- Add a separate fall alarm and wireless notifications.

## Repository contents

| File | Purpose |
|---|---|
| `sketch.ino` | Arduino source code |
| `diagram.json` | Wokwi circuit |
| `screenshots/` | Circuit and test screenshots |
| `README.md` | Project documentation |
