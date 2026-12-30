"""Plot a Wokwi Serial Monitor log from sketch.ino.

Usage:
    python plot_log.py [log file] [output image]

Defaults: data/wokwi_log.txt -> screenshots/stumble-fall-plot.png

The log is the Serial Monitor text copied from Wokwi. Each reading in it looks like:
    Acceleration: 1.00 g | Gyroscope: 0.00 deg/s
    Roll: 0.00 | Pitch: 0.00
    Roll Change: 0.00 | Pitch Change: 0.00
    NORMAL MOVEMENT
    --------------------------
"""

import re
import sys

import matplotlib.pyplot as plt

# Readings are plotted by number, not time: sketch.ino waits 500 ms per loop, but
# printing over serial adds more, so the real spacing is somewhat over 0.5 s.
STEP = 1

# Thresholds copied from sketch.ino
STUMBLE_ACC, STUMBLE_GYRO = 1.5, 80.0
FALL_ACC, FALL_GYRO = 2.5, 100.0

READING = re.compile(r"Acceleration:\s*([-\d.]+)\s*g\s*\|\s*Gyroscope:\s*([-\d.]+)")

# Status line printed by sketch.ino -> label used in the plot
STATUS_LABELS = {
    "NORMAL MOVEMENT": "Normal",
    "UNUSUAL MOVEMENT DETECTED!": "Stumble (unusual movement)",
    "POTENTIAL FALL - CONFIRMING...": "Potential fall",
    "FALL CONFIRMED!": "Confirmed fall",
}
COLORS = {
    "Stumble (unusual movement)": "#f4b183",
    "Potential fall": "#ffd966",
    "Confirmed fall": "#e06666",
}


def parse_log(path):
    """Return lists of acceleration (g), angular velocity (deg/s) and status per reading."""
    acc, gyro, status = [], [], []
    with open(path, encoding="utf-8", errors="replace") as file:
        for line in file:
            line = line.strip()
            match = READING.search(line)
            if match:
                acc.append(float(match.group(1)))
                gyro.append(float(match.group(2)))
                status.append(None)
            elif line in STATUS_LABELS and status:
                status[-1] = STATUS_LABELS[line]

    # While fall conditions are held after a confirmation, sketch.ino prints no
    # status line, so those readings take the previous fall state.
    for i, value in enumerate(status):
        if value is None:
            previous = status[i - 1] if i > 0 else None
            status[i] = "Confirmed fall" if previous in ("Potential fall", "Confirmed fall") else "Normal"
    return acc, gyro, status


def shade_events(axis, status):
    """Shade the background wherever a stumble or fall was reported."""
    for i, value in enumerate(status):
        if value in COLORS:
            # Centre each shaded block on its reading
            center = i * STEP
            half = STEP / 2
            axis.axvspan(center - half, center + half, color=COLORS[value], alpha=0.6, lw=0)


def main():
    log_path = sys.argv[1] if len(sys.argv) > 1 else "data/wokwi_log.txt"
    out_path = sys.argv[2] if len(sys.argv) > 2 else "screenshots/stumble-fall-plot.png"

    acc, gyro, status = parse_log(log_path)
    if not acc:
        print(f"No readings found in '{log_path}'. Is it the Wokwi Serial Monitor output?")
        sys.exit(1)

    time = [i * STEP for i in range(len(acc))]
    fig, (ax_acc, ax_gyro) = plt.subplots(2, 1, figsize=(10, 6), sharex=True)

    for axis in (ax_acc, ax_gyro):
        shade_events(axis, status)

    ax_acc.plot(time, acc, color="black", lw=1.5)
    ax_acc.axhline(STUMBLE_ACC, color="#c55a11", ls="--", lw=1, label=f"Stumble threshold ({STUMBLE_ACC} g)")
    ax_acc.axhline(FALL_ACC, color="#990000", ls="--", lw=1, label=f"Fall threshold ({FALL_ACC} g)")
    ax_acc.set_ylabel("Total acceleration (g)")
    ax_acc.legend(loc="upper left", fontsize=8)

    ax_gyro.plot(time, gyro, color="black", lw=1.5)
    ax_gyro.axhline(STUMBLE_GYRO, color="#c55a11", ls="--", lw=1, label=f"Stumble threshold ({STUMBLE_GYRO:.0f} °/s)")
    ax_gyro.axhline(FALL_GYRO, color="#990000", ls="--", lw=1, label=f"Fall threshold ({FALL_GYRO:.0f} °/s)")
    ax_gyro.set_ylabel("Total angular velocity (°/s)")
    ax_gyro.set_xlabel("Reading number (readings are a little over 0.5 s apart)")
    ax_gyro.legend(loc="upper left", fontsize=8)

    # Legend for the shaded event regions
    patches = [plt.Rectangle((0, 0), 1, 1, color=c, alpha=0.6) for c in COLORS.values()]
    fig.legend(patches, COLORS.keys(), loc="upper right", fontsize=8, ncol=3)

    fig.suptitle("Wokwi simulation log: slider inputs, not real human motion", x=0.02, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(out_path, dpi=150)

    counts = {label: status.count(label) for label in dict.fromkeys(status)}
    print(f"Readings: {len(acc)} | per status: {counts}")
    print(f"Plot saved to: {out_path}")


if __name__ == "__main__":
    main()
