# IMU-Based Stumble and Fall Detection System

A simulated prototype that uses an MPU6050 inertial measurement unit (IMU) and an Arduino Uno to flag unusual movement and detect potential falls. It was built and tested in the [Wokwi](https://wokwi.com) simulator, not on physical hardware.

**▶ [Run the simulation in Wokwi](https://wokwi.com/projects/484741970573059073)** (opens in your browser, nothing to install).

## How it works

About twice a second, the Arduino reads the MPU6050 over I2C and calculates:

- **Total acceleration:** `sqrt(ax² + ay² + az²)`, in g
- **Total angular velocity:** `sqrt(gx² + gy² + gz²)`, in °/s
- **Roll and pitch:** estimated from the accelerometer and compared with a fixed upright reference of 0°

Each reading is then classified:

| Classification | Condition | LED |
|---|---|---|
| Normal movement | No threshold reached | Off |
| Unusual movement (possible stumble) | Acceleration ≥ 1.5 g, **or** angular velocity ≥ 80 °/s, **or** tilt change ≥ 45° | On |
| Potential fall | Acceleration ≥ 2.5 g, **and** angular velocity ≥ 100 °/s, **and** tilt change ≥ 45° | Unchanged |
| Confirmed fall | Potential-fall conditions met on two consecutive readings | On |

The confirmation message prints once per event. When the fall conditions clear, the system resets and can detect another fall.

### Stumble vs. fall

- **Stumble (unusual movement):** a single signal crosses a lower threshold: a jolt, a fast rotation *or* a large tilt. A stumble is treated as this kind of short, partial disturbance from which the person may recover. On the Serial Monitor it appears as `UNUSUAL MOVEMENT DETECTED!`.
- **Fall:** all three signals cross higher thresholds *at the same time* (strong impact, fast rotation *and* the body tipped over), and this lasts for two readings in a row. Requiring all three together, twice, is meant to stop a single jolt or a quick turn from being reported as a fall.

### Why these thresholds

The values were **chosen by experiment in Wokwi**, so that ordinary movement, a stumble and a fall separate cleanly in the slider tests below. They were not derived from recorded human movement or taken from a published study.

One consequence of the sensor's default ±2 g range per axis: the 2.5 g fall threshold can only be passed when **at least two axes** are near their limit (for example √(2² + 2²) ≈ 2.83 g). That is why the fall test uses X = 2, Y = 2.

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

## What each event looks like in the data

One Wokwi run went through: still → stumble (rotation sliders raised) → still → fall → upright. The full Serial Monitor output is in [`data/wokwi_log.txt`](data/wokwi_log.txt) (323 readings; the copy ends partway through the last one), and the plot below is drawn from it.

![Total acceleration and angular velocity during a simulated stumble and fall](screenshots/stumble-fall-plot.png)

*Slider inputs in a simulator, not recorded human motion. How long each event lasts only reflects how long the sliders were held.*

Readings taken from the log:

| Event | Total acceleration | Total angular velocity | Roll / pitch | Serial Monitor output |
|---|---|---|---|---|
| Still | 1.00 g | 0.00 °/s | 0° / 0° | `NORMAL MOVEMENT` |
| Stumble | 1.00 g | 111–210 °/s | 0° / 0° | `UNUSUAL MOVEMENT DETECTED!` on all 114 readings |
| Still again | 1.00 g | 6.00 °/s | 0° / 0° | `NORMAL MOVEMENT` |
| Fall | 2.83 g | 430.15 °/s | 90° / −45° | `POTENTIAL FALL - CONFIRMING...`, then `FALL CONFIRMED!`, then nothing more for the next 6 readings |
| Upright | 1.00 g | 6.00 °/s | 0° / 0° | `NORMAL MOVEMENT` |

What this shows:

- **A stumble is not a fall.** During the stumble the angular velocity went well above the 100 °/s fall threshold, but acceleration stayed at 1 g and the tilt did not change. No fall was reported, because a fall needs all three signals together.
- **A fall is reported once.** It was confirmed on the second qualifying reading and not repeated while the fall conditions lasted.
- **The 6 °/s after the stumble** is because the rotation sliders were left at 2, 4 and 4 °/s rather than exactly 0 (√(2² + 4² + 4²) = 6). It is well below every threshold.

To redraw the plot from a new log, paste the Serial Monitor output into `data/wokwi_log.txt` and run:

```bash
pip install -r requirements.txt
python plot_log.py
```

## Limitations

- The system has only been tested in simulation, with slider values rather than recordings of real movement.
- The thresholds are experimental and not clinically validated. This is not a medical device.
- Readings are a little over 500 ms apart (a 500 ms delay plus serial printing time), and a fall needs two in a row. A real impact is usually much shorter and could be missed.
- The sensor uses its default ranges of ±2 g and ±250 °/s per axis, which could cut off the peaks of a real fall.
- Any tilt of 45° or more counts as unusual movement, so lying down normally also turns on the LED.
- The LED does not distinguish unusual movement from a confirmed fall. Only the Serial Monitor does.
- Roll and pitch come from the accelerometer alone, so fast movement distorts them.
- The fixed upright reference assumes one mounting position. A real wearable would need calibration.

## Next steps

- **Real hardware:** build and test the system with a physical Arduino and MPU6050 worn on the body.
- **Test on a dataset:** tune and evaluate the thresholds on a public fall dataset such as [SisFall](https://pmc.ncbi.nlm.nih.gov/articles/PMC5298771/) (Sucerquia et al., *Sensors*, 2017), which contains recorded falls and daily activities, and report how many falls are detected and how many false alarms occur.
- **Vibrotactile feedback:** add a small vibration motor that warns the wearer after a stumble, separately from the fall alarm.
- Sample faster, use wider sensor ranges, and detect a fall as a sequence: impact, change of orientation, then stillness.
- Combine accelerometer and gyroscope data (sensor fusion) for better orientation estimates.
- Add a separate fall alarm and wireless notifications.

## Repository contents

| File | Purpose |
|---|---|
| `sketch.ino` | Arduino source code |
| `diagram.json` | Wokwi circuit |
| `screenshots/` | Circuit, test screenshots and the stumble/fall plot |
| `data/wokwi_log.txt` | Serial Monitor output from one simulated stumble and fall |
| `plot_log.py` | Draws the plot from the log (Python + matplotlib) |
| `requirements.txt` | Python dependency for `plot_log.py` |
| `README.md` | Project documentation |
