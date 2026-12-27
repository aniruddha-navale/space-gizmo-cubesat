# Control

| File | What it is |
| --- | --- |
| `motor.slx` | Simulink model: reads the BNO055, runs the PID loop, drives the motor, receives targets by UDP |
| `gizmo_groundstation.m` | Ground station: `sendTarget(angle)` and a 10 second temperature readout |

**Sensor start-up.** A triggered subsystem writes 12 (0x0C) once to register 0x3D, which puts the BNO055 in full sensor fusion mode.

![Sensor start-up subsystem](simulink_sensor_startup.png)

**Debugging example.** With the wrong I2C byte order the angles jumped between about -2000 and +2000. Setting the read block to little endian fixed it.

| Before | After |
| --- | --- |
| ![Scope with wrong byte order](scope_wrong_byte_order.png) | ![Scope and display after the fix](scope_after_byte_order_fix.png) |

In the second picture the scope is zoomed in, so the lines leave the view. The yellow display shows the angles: heading 343°, roll 19.5°, pitch -35.9°.

The screenshots are from the build, so small details differ from the saved model.
