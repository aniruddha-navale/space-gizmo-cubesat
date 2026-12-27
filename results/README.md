# Results

## Temperature payload (measured)

Ten readings from the BNO055, printed by [`gizmo_groundstation.m`](../control/gizmo_groundstation.m). Data: [`temperature_log.csv`](temperature_log.csv).

![Ten logged temperature readings, seven false and three valid](temperature_log.png)

Seven of the ten readings were false. The false value (-96 °C) and the valid one (32 °C) differ by exactly 128, which is the highest bit of the 8-bit reading. An earlier false reading of -105 °C fits the same pattern (23 °C).

This is a documented problem between the BNO055 and the Raspberry Pi, linked to how the Pi handles I2C clock stretching:

- [Ed Nisley](https://softsolder.com/2018/08/22/raspberry-pi-3-i2c-vs-bosch-bno055-absolute-orientation-sensor/) found the Pi reading a false 1 in this bit. A 25 kHz bus fixed it for him, while 50 kHz still gave occasional errors.
- [Adafruit](https://learn.adafruit.com/raspberry-pi-i2c-clock-stretching-fixes) shows -106 °C instead of 22 °C and suggests 10 kHz.

We believe our readings had the same cause, but we did not measure the bus, and we have not yet tested the slower speed on Gizmo.

## Controller gain (calculated)

![Calculated motor command against heading error for P = 0.01 and P = 0.03](motor_command_vs_error.png)

These curves come from the controller equation, not from logged data. At a 15° error, P = 0.01 gives only 15% motor power, and Gizmo stopped there. P = 0.03 gives 45%, and Gizmo reached the target.

## What is missing

The heading was not logged during the tests, so there is no measured settling time or final error.
