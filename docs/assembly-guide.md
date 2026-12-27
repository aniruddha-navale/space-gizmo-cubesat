# CubeSat 1U assembly guide


## Parts checklist

Seven parts go inside the 1U box; the breadboard, DHT11 and desk peripherals stay out.

| Part | Role | Goes inside |
| --- | --- | --- |
| Raspberry Pi 4B | On-board computer (OBC): reads the sensor, drives the motor | Yes |
| BNO055 (Adafruit, blue) | Heading for attitude control + chip temperature (payload) | Yes |
| H-bridge (DFRobot dual, heatsink) | Switches battery power to the motor, both directions | Yes |
| Power module (blue button, yellow jumpers) | Turns the 9V battery into 5V for the motor; on/off switch | Yes |
| Motor + flywheel on partition plate | Reaction wheel | Yes |
| Power bank + USB-C cable | Powers the Pi | Yes |
| 9V battery | Powers the motor via the power module | Yes |
| Breadboard, DHT11, 10 kΩ resistor | Dropped payload; BNO055 gives temperature instead | No |
| Monitor, keyboard, HDMI cable | Setup only; MATLAB reaches the Pi over WiFi | No |
| Spare jumper wires | Only connected wires go in | No |

The power module stays because the motor has run at 5V; a small hobby motor can overheat on 9V direct.

## Final layout (as built)

The finished Gizmo uses this layout. It differs from the first plan below: the wheel is at the top, and the H-bridge and power module are mounted on the plates instead of the side walls.

| Level, from the top | What is there |
| --- | --- |
| Cover | Top plate, screwed on |
| Partition plate (white) | Motor and flywheel |
| Second plate (black) | BNO055 and power module, mounted underneath |
| First plate (white) | Raspberry Pi 4B on top, H-bridge underneath |
| Bottom | Power bank and 9 V battery |

Build the plates into one stack on the M3 rods outside the frame, then slide the stack in above the batteries and close the cover.

![Plates stacked on the M3 rods](../photos/13_plate_stack.jpg)

## Stack layout (first plan)

The wheel sits mid-stack near the centre of mass, the usual place for a CubeSat's attitude control unit, with power at the bottom and the computer on top.

| Level | What goes there |
| --- | --- |
| Top | Raspberry Pi 4B, flat on the top plate. BNO055 beside it, flat, chip side up, as far from the motor as possible |
| Side walls | H-bridge and power module, standing up |
| Middle | Motor and flywheel on the partition plate, shaft centred under the string |
| Bottom | Power bank, centred. 9 V battery beside it or on a side wall |

The H-bridge and power module stand on the side walls because they do not fit flat beside the Pi on a 9 × 9 cm plate. If the frame has fixed slots for the partition plate at another height, use those: the wheel works at any height as long as it spins flat and centred.

## Wiring table

The Pi uses six header pins plus one ground link; every other connection runs between the power parts and the motor.

Pin 1 is the header end nearest the Pi's red power light. Inner row (away from the board edge) = odd pins 1, 3, 5…; outer row (board edge) = even pins 2, 4, 6…

| From | To | Signal |
| --- | --- | --- |
| BNO055 Vin | Pi pin 2 (5V) | Sensor power |
| BNO055 GND | Pi pin 6 (GND) | Sensor ground |
| BNO055 SDA | Pi pin 3 (GPIO 2) | I2C data |
| BNO055 SCL | Pi pin 5 (GPIO 3) | I2C clock |
| Pi pin 11 (GPIO 17) | H-bridge E1 | Motor speed (PWM) |
| Pi pin 7 (GPIO 4) | H-bridge M1 | Motor direction |
| Pi GND (e.g. pin 9) | Power module / H-bridge GND | Shared ground for the control signals |
| 9V battery | Power module DC-IN | Motor supply |
| Power module 5V and GND | H-bridge VS and GND (screwed in) | Motor power |
| H-bridge M1 output (2-screw terminal, + side) | Motor red / black | Drives the wheel |
| Power bank USB-C | Pi USB-C port | Pi power |

Leave the BNO055's 3Vo, RST, PS0, PS1, INT and ADR pins unconnected.

Open questions before packing:

- [ ] Confirm the H-bridge M1 wire really goes to Pi pin 7; without it the wheel spins only one way.
- [ ] Confirm the red wire from the Pi to the power module sits on a GND pin, not 3.3V or 5V.

## Assembly steps

These steps follow the first plan. For the final build, use the same checks with the layout shown under "Final layout (as built)".

Build from the bottom up, with the power bank unplugged and the power module switched off, and check each level before the next.

1. **Bottom level: power bank.** Slide it into the bottom bay and push it to the centre.
   - Check: the box does not lean when set on the table.
2. **Cable route.** Run the Pi's USB-C cable up one corner post and tape it there; coil spare length on the Pi level. A 10–20 cm cable saves space.
   - Check: no cable crosses the wheel level.
3. **Middle level: reaction wheel.** Fit the partition plate with the motor; flywheel on the shaft, shaft in the centre of the plate, wheel spinning flat.
   - Check: spin the flywheel by hand; it touches nothing.
4. **9V battery.** Beside the power bank if it fits, otherwise taped to a side wall near the H-bridge.
5. **Side walls: H-bridge and power module.** Mount both standing up on the inside walls between the wheel and the Pi (tape or small screws). Motor wires to the H-bridge M1 output, power module 5V/GND into VS/GND.
   - Check: every screw terminal is tight; tug each wire gently.
6. **Top level: Raspberry Pi.** Lay it flat on the top plate; SD card and USB-C easy to reach.
7. **Top level: BNO055.** In the strip beside the Pi (about 3 cm), flat, chip side up, edges aligned with the frame, as far from the motor as possible.
   - Check: it does not wobble or slide.
8. **Wire the Pi.** Make the connections in the wiring table; tape jumpers along the frame.
   - Check: tick both open questions in the wiring table.
9. **Power up.** Plug in the power bank, then switch on the power module.
   - Check: Pi red light on, power module green light on, H-bridge PWR light on.

## Final test

The CubeSat passes when it hangs level, turns itself to a commanded heading and holds it.

1. **Balance.** Tie the string to the centre of the top plate and let the box hang. It tilts → shift the power bank or 9V battery toward the high side.
2. **Network.** Laptop and Pi on the same WiFi network; find the Pi address with `hostname -I`.
3. **Start the model.** In motor.slx: HARDWARE tab → Run with IO. The time counter must count slowly (1, 2, 3…), not in thousands.
4. **Sensor check.** On the angle display, roll and pitch read within about ±5°; TempDisplay reads room temperature (about 23 °C).
5. **Hold 90°.** ErrorDisplay shrinks toward 0 within a few seconds.
6. **Ground station command.** In the MATLAB Command Window, define `sendTarget` once (PowerShell UDP, sends from port 9091), then type `sendTarget(180)`, wait, `sendTarget(45)`.
   - Pass: TargetDisplay shows 180 then 45, and the box turns to each.
7. **Save.** Ctrl+S in Simulink; note the working PID gain P (0.03 in testing) for the report.

## Troubleshooting

Every fix below was needed at least once during the build.

| Symptom | Cause | Fix |
| --- | --- | --- |
| Time counter races into thousands, displays show 0 | Started with Run in the SIMULATION tab (Normal mode) | Stop; HARDWARE tab → Run with IO |
| "Port 18734 is busy" | A `raspi` object is still open in MATLAB | `clear rpi`, then Run with IO |
| "Error connecting to SSH server" | SSH off, or Pi on another network | `sudo systemctl enable --now ssh`; Pi and laptop both on the same WiFi network |
| `i2cdetect -y 1` shows no 28 | Pin 5 left in PWM mode, or loose wire | `sudo reboot`; re-seat the 4 BNO055 wires |
| Angles stuck at 0 | Sensor never left config mode | Constant 12 in the Subsystem must be uint8; `i2cget -y 1 0x28 0x3D` should show 0x0c |
| Angles jump between −2000 and +2000 | Wrong byte order | I2C Read block: LittleEndian |
| Roll or pitch far from 0 | Sensor not mounted flat | Mount flat, chip side up |
| Temperature shows −96 or −105 | Most likely BNO055 clock stretching at 100 kHz I2C, see [results](../results) | Not tested on Gizmo yet: add `dtparam=i2c_arm_baudrate=25000` to /boot/firmware/config.txt and reboot. If errors remain, try 10000 |
| Box turns away from target, wheel speeds up | Controller sign reversed | `set_param('motor/PID','P','-0.03')` |
| Error stays at about 15° | Gain too weak to beat motor friction | Raise P (0.03 worked) |
| Wheel only spins one way | M1 not wired to pin 7 | Connect Pi pin 7 → H-bridge M1 |
| `sendTarget` error "Only one usage of each socket address" | Port 9090 already used on the laptop | Use the sender on port 9091 (current setup) |
