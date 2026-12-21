# LuxSat-1 structure report

Material PETG, 1.27 g/cm3. Component sizes and masses are typical values: measure your kit and update COMPONENTS in the script if they differ.

## STL files

| Part | Size X x Y x Z (mm) | Watertight |
| --- | --- | --- |
| frame.stl | 100.0 x 100.0 x 113.5 | yes |
| shelf.stl | 93.4 x 93.4 x 3.0 | yes |
| partition.stl | 93.4 x 93.4 x 25.0 | yes |
| flywheel.stl | 70.0 x 70.0 x 8.0 | yes |
| lid.stl | 100.0 x 100.0 x 7.0 | yes |
| spacers.stl | 36.0 x 16.0 x 31.0 | yes |
| fit_test.stl (print first) | 70.0 x 30.0 x 15.0 | yes |

## CubeSat Design Specification check (1U)

| Rule | Limit | This design | Result |
| --- | --- | --- | --- |
| Outer width X | 100.0 +/- 0.1 mm | 100.00 mm | PASS |
| Outer depth Y | 100.0 +/- 0.1 mm | 100.00 mm | PASS |
| Outer height Z | 113.5 +/- 0.1 mm | 113.50 mm | PASS |
| Rail width | at least 8.5 mm | 8.5 mm | PASS |
| Total mass | at most 2.0 kg | 0.486 kg | PASS |
| Centre of mass X | within 20 mm of centre | -1.6 mm | PASS |
| Centre of mass Y | within 20 mm of centre | +4.6 mm | PASS |
| Centre of mass Z | within 20 mm of centre | -5.8 mm | PASS |
| Protrusion beyond outer surface | at most 6.5 mm | 0.0 mm (wheel is inside) | PASS |

The rails are printed plastic, while the specification requires hard anodised aluminium. That is accepted for a laboratory demonstrator.

## Adjustable decks

Both decks slide on the 4 corner rods. Printed spacer tubes hold them at the set heights and one nut on top of the partition clamps the stack. To move a deck, change SH_Z or P_Z and reprint the spacers, or set USE_SPACERS = False to lock each deck with nuts instead.
Heights are measured from the outside bottom of the frame to the underside of the deck.

| Deck | Set to | Can move between | Free travel |
| --- | --- | --- | --- |
| Shelf (SH_Z) | 36.0 mm | 33.0 and 43.0 mm | 10.0 mm |
| Partition (P_Z) | 70.0 mm | 63.0 and 73.5 mm | 10.5 mm |

Each range assumes the other deck stays where it is set and the parts listed in COMPONENTS. Removing or replacing parts on a deck widens or narrows the range: run the script again after any change.

## Fit check

No collisions between any component, the frame, the decks, the rods and nuts, the flywheel or the lid.

Components use about 243 cm3 of the 976 cm3 internal volume (25%).

Gap between the Pi USB-C side and the wall: 19 mm, so use a right-angle USB-C cable.
Clearance between the flywheel top and the underside of the lid: 5.5 mm.

## Mass, centre of mass and moment of inertia

| Item | Mass (g) |
| --- | --- |
| printed frame | 90 |
| printed shelf | 23 |
| printed partition | 21 |
| printed flywheel | 20 |
| printed lid | 29 |
| printed spacers | 5 |
| 8 x M3 balance bolts on flywheel | 10 |
| 4 M3 rods and 12 nuts | 18 |
| Raspberry Pi 4B + low heatsink | 51 |
| 9 V battery, upright | 45 |
| 5 V 3 A buck converter, upright | 5 |
| 2S 18650 holder with cells | 107 |
| BNO055 IMU | 3 |
| Mini breadboard 170 | 10 |
| TB6612FNG driver | 2 |
| BME280 sensor | 1 |
| 130 DC motor (on partition) | 18 |
| jumper wires | 15 |
| screws (4 x M2.5, 4 x M3) | 6 |
| LED, switch, regulator | 6 |
| **Total** | **486** |

Centre of mass: X 48.4, Y 54.6, Z 51.0 mm from the bottom corner (-1.6, +4.6, -5.8 mm from the geometric centre).

| Quantity | Value | Use |
| --- | --- | --- |
| Body inertia about the spin axis, Izz (everything except the wheel) | 7.056e-04 kg m2 | Plant inertia in the Simulink model |
| Flywheel inertia, Iw (wheel and bolts) | 2.574e-05 kg m2 | Reaction wheel inertia in the model |
| Flywheel mass | 30 g | |
| Inertia ratio Iw / Izz | 0.036 | Higher means more control authority |
| Body rate if the wheel goes from 0 to 5000 rpm (ideal) | 1094 deg/s | Upper limit with no friction; the real rate is lower |

Full inertia tensor of the whole CubeSat about its centre of mass (kg m2):

```
+9.114e-04  -8.960e-06  +1.198e-05
-8.960e-06  +8.762e-04  +6.714e-05
+1.198e-05  +6.714e-05  +7.198e-04
```

Hanging test: the centre of mass is -1.6 mm in X and +4.6 mm in Y from the middle of the lid, so loop the thread through the two centre holes and knot it above the lid.

## Print plan

PETG, 1.75 mm filament, 25 EUR/kg, bed 220 x 220 mm.

| Part | Mass (g) | Filament (m) | Cost (EUR) | Settings |
| --- | --- | --- | --- | --- |
| frame | 90 | 29.4 | 2.25 | 0.2 mm layers, 3 walls, 25% infill, upright, no supports |
| shelf | 23 | 7.5 | 0.57 | 0.2 mm layers, 3 walls, 25% infill, flat |
| partition | 21 | 6.9 | 0.53 | 0.2 mm layers, 3 walls, 30% infill, plate down, no supports |
| flywheel | 20 | 6.6 | 0.51 | 0.2 mm layers, 100% infill |
| lid | 29 | 9.5 | 0.72 | 0.2 mm layers, 3 walls, 25% infill, plate down, no supports |
| spacers | 5 | 1.8 | 0.13 | 0.2 mm layers, 100% infill, upright, with a brim |
| **Total** | **188** | **61.7** | **4.71** | |

Plate 1: frame, lid, shelf, partition
Plate 2: flywheel, spacers

## Hardware to buy

| Item | Qty | Use |
| --- | --- | --- |
| M3 threaded rod, cut to 81 mm | 4 | Corner rods that carry the decks |
| M3 nut | 12 | 1 in each base pocket, 1 on top of each boss, 1 on top of the partition |
| M3 x 8 screw | 4 | Lid to the rail tops |
| M2.5 x 6 screw | 4 | Raspberry Pi to its standoffs |
| M3 x 10 bolt and nut | 8 | Flywheel balance weights |

Spacer tubes: 4 x 25.6 mm (base to shelf) and 4 x 31.0 mm (shelf to partition).

## Design parameters

| Parameter | Value |
| --- | --- |
| W | 100.0 |
| H | 113.5 |
| WALL | 3.0 |
| RAIL | 8.5 |
| LIP_H | 4.0 |
| CLEAR | 0.3 |
| STANDOFF_H | 6.0 |
| BOSS_H | 5.0 |
| ROD_IN | 11.5 |
| ROD_LEN | 81.0 |
| DECK_T | 3.0 |
| USE_SPACERS | True |
| TERMINAL_HOLE_R | 9.0 |
| SHAFT_R | 0.95 |
| SH_Z | 36.0 |
| P_Z | 70.0 |
| MOTOR_D | 20.4 |
| MOTOR_FLAT | 15.6 |
| SLEEVE_H | 22.0 |
| FW_R | 35.0 |
| FW_RIM_IN | 29.0 |
| FW_RIM_H | 8.0 |
| FW_WEB_H | 2.5 |
| SHAFT_R | 0.95 |
| FW_BOLTS | 8 |
| WHEEL_MAX_RPM | 5000 |
| MATERIAL | PETG |
