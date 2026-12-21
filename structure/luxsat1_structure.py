"""
LuxSat-1 structure generator and checker
=========================================
CubeSat Lab, University of Luxembourg

One run of this file produces everything for the printed structure:

  STL files (ready to slice, already in print orientation)
    frame.stl      1U body, 100 x 100 x 113.5 mm, corner rails, side windows,
                   Raspberry Pi 4B standoffs, holes for the lid screws and the 4 corner rods
    shelf.stl      electronics deck
    partition.stl  partition plate that closes off the wheel compartment and holds the motor
    flywheel.stl   70 mm reaction wheel with a heavy rim and 8 holes for M3 balance weights
    lid.stl        flat top plate with locating lip and two centre holes for the test thread
    spacers.stl    8 spacer tubes that set the deck heights on the rods (when USE_SPACERS = True)
    fit_test.stl   small test piece to print FIRST: checks the motor seat, nut pocket, rod hole,
                   shaft hole, Pi screw hole and lid screw hole on your printer (about 20 minutes)

  Adjustable decks
    The shelf and the partition slide on 4 vertical M3 threaded rods in the frame corners,
    the same way real CubeSats stack their circuit boards. Set the heights with SH_Z and P_Z.
    USE_SPACERS = True  : printed spacer tubes hold the decks at those heights and one nut on
                          top of the partition clamps the stack. Fast to assemble; to move a
                          deck, change the height and reprint the spacers (about 10 minutes).
    USE_SPACERS = False : each deck is locked with a nut below and above every corner, so it
                          can be moved by hand at any time (slower: each nut is spun down the rod).
    The report gives the range each deck can move without hitting anything.

  Images
    assembled.png  the finished CubeSat (lid shown see-through so the wheel is visible)
    exploded.png   all parts pulled apart in assembly order
    layout.png     every electronic component placed inside the frame

  Report (also printed on screen)
    report.md      CubeSat size and mass check, fit check, adjustable deck ranges, mass and
                   moment of inertia, centre of mass, print plan, hardware list, all parameters

Usage
    pip install trimesh manifold3d numpy matplotlib
    python luxsat1_structure.py                 # writes to ./luxsat1_output
    python luxsat1_structure.py my_folder       # writes to my_folder

All dimensions are in millimetres and grams. Change a parameter below, run again.
Component sizes and masses are typical values for common breakout boards:
measure the parts from your kit and update COMPONENTS if they differ.
"""
import os
import sys
import numpy as np
import trimesh
from manifold3d import Manifold, CrossSection

# =====================================================================
# 1. DESIGN PARAMETERS
# =====================================================================
SEG = 96                 # circle smoothness

# --- CubeSat body (CubeSat Design Specification, 1U) ---
W = 100.0                # outer width and depth
H = 113.5                # outer height
WALL = 3.0               # wall and base thickness
RAIL = 8.5               # corner rail width (spec minimum 8.5 mm)
LIP_H = 4.0              # depth of the lid locating lip
CLEAR = 0.3              # fit clearance per side

# --- Raspberry Pi 4B: 85 x 56 mm board, M2.5 holes on a 58 x 49 mm pattern ---
PI_L, PI_W = 85.0, 56.0
PI_HOLES = [(3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)]
PI_TOP = 32.0            # top of the Pi with a low heatsink, from the outside bottom
STANDOFF_H = 6.0
STANDOFF_R = 3.0
M25_PILOT_R = 1.05       # M2.5 screw cuts its own thread in the plastic
M3_PILOT_R = 1.25        # M3 screw cuts its own thread in the plastic
M3_CLEAR_R = 1.7         # M3 screw or rod passes freely

# --- Corner rods (M3 threaded rod) that carry the decks ---
ROD_IN = 11.5            # rod centre distance from the outside of each wall
ROD_R = 1.5              # M3
NUT_AF = 5.5             # M3 nut across flats
NUT_H = 2.4              # M3 nut height
NUT_R = NUT_AF / np.sqrt(3) + 0.25     # nut corner radius plus clearance (keep-out zone)
BOSS_R = 3.5             # boss round each rod on the base, so the rod is clamped on solid plastic
BOSS_H = 5.0
ROD_XY = [(ROD_IN, ROD_IN), (W - ROD_IN, ROD_IN), (ROD_IN, W - ROD_IN), (W - ROD_IN, W - ROD_IN)]
ROD_MASS_PER_MM = 0.044  # g/mm for M3 steel threaded rod
NUT_MASS = 0.35          # g

# --- Decks (shelf and partition share the same outline) ---
DECK_T = 3.0
DECK_NOTCH = RAIL + 0.5  # square notch around each corner rail
USE_SPACERS = True       # True: printed spacer tubes set the heights. False: nuts under and over each deck
SPACER_R_OUT = 3.0
SPACER_R_IN = 1.75

# --- Shelf (electronics deck): underside height, adjustable ---
SH_Z = 36.0
SH_TOP = SH_Z + DECK_T

# --- Partition (wheel compartment floor, carries the motor): underside height, adjustable ---
P_Z = 70.0
P_TOP = P_Z + DECK_T

# --- 130-size DC motor: 20 mm round body with flats 15 mm apart, 2 mm shaft ---
MOTOR_D = 20.4           # bore diameter incl. clearance
MOTOR_FLAT = 15.6        # flat-to-flat incl. clearance
MOTOR_LEN = 25.0         # body length (for layout and fit check)
SLEEVE_H = 22.0
SLEEVE_R = 12.6
TERMINAL_HOLE_R = 9.0    # opening under the motor for its terminals and wires; the motor rests on
                         # two 1.2 mm ledges on its round sides, so terminals inside an 18 mm circle clear

# --- Flywheel (reaction wheel rotor) ---
FW_R = 35.0
FW_RIM_IN = 29.0
FW_RIM_H = 8.0
FW_WEB_H = 2.5
FW_HUB_R = 5.0
FW_HUB_H = 5.0
SHAFT_R = 0.95           # press fit on a 2 mm shaft
FW_BOLTS = 8             # M3 x 10 bolt + nut in each rim hole (0 for none)
FW_BOLT_MASS = 1.25      # g per bolt + nut
FW_GAP = 2.0             # gap between motor top and flywheel (motor bushing)
WHEEL_MAX_RPM = 5000     # assumed top speed of the loaded wheel: measure it and update

# --- Lid ---
THREAD_HOLE_R = 1.2      # two small holes in the lid centre for the hanging thread
THREAD_HOLE_GAP = 8.0    # distance between them: the thread goes down one and up the other

# --- Margins used for the adjustable range ---
WIRE_GAP = 3.0           # minimum space left for wires above the tallest part on a deck
TOP_GAP = 2.0            # minimum space between the flywheel and the lid

# Rods only need to reach just above the highest partition position (the wheel stack sets that limit)
ROD_TOP = float(np.ceil(H - TOP_GAP - FW_RIM_H - FW_GAP - MOTOR_LEN + NUT_H + 2.0))
ROD_LEN = ROD_TOP        # cut length of each rod (it starts at the outside bottom)

# --- Printing ---
MATERIAL = "PETG"
DENSITY = {"PLA": 1.24, "PETG": 1.27}[MATERIAL]   # g/cm3
FILAMENT_D = 1.75                                 # mm
FILAMENT_COST = 25.0                              # EUR per kg
BED = (220.0, 220.0)                              # print bed X, Y in mm
# share of each part that ends up solid plastic (walls, top/bottom layers and infill)
SOLID_SHARE = {"frame": 0.70, "shelf": 0.75, "partition": 0.80, "flywheel": 1.00, "lid": 0.70,
               "spacers": 1.00}

# --- CubeSat Design Specification limits used in the check ---
CDS_TOL = 0.1            # mm on outer dimensions
CDS_MAX_MASS = 2000.0    # g for 1U
CDS_COM_LIMIT = 20.0     # mm from geometric centre, each axis
CDS_PROTRUSION = 6.5     # mm allowed beyond the outer surface

# =====================================================================
# 2. COMPONENTS INSIDE THE CUBESAT (position as installed)
#    envelope = (x0, x1, y0, y1, z0, z1) in frame coordinates, incl. headers and ports
#    deck = which level the part sits on ("base", "shelf" or "partition")
#    Parts are kept out of the rod and nut zones in the four corners.
# =====================================================================
COMPONENTS = [
    # name,                          envelope,                                           mass g, colour,  deck
    ("Raspberry Pi 4B + low heatsink", (5.0, 95.5, 22.0, 78.0, 9.0, PI_TOP),                  51, "#3a9d5d", "base"),
    ("9 V battery, upright",          (36.0, 84.0, 79.5, 96.5, WALL, WALL + 26.5),            45, "#b08b5a", "base"),
    ("5 V 3 A buck converter, upright", (15.0, 35.0, 82.0, 94.0, WALL, WALL + 20.0),           5, "#8a6fc9", "base"),
    ("2S 18650 holder with cells",    (15.0, 56.0, 15.0, 92.0, 0.0, 21.0),                   107, "#c94f4f", "shelf"),
    ("BNO055 IMU",                    (58.0, 85.0, 9.0, 29.0, 0.0, 8.0),                       3, "#2f7fc1", "shelf"),
    ("Mini breadboard 170",           (60.0, 95.0, 31.0, 78.0, 0.0, 8.5),                     10, "#e0c341", "shelf"),
    ("TB6612FNG driver",              (65.0, 85.0, 36.0, 56.0, 8.5, 20.0),                     2, "#555555", "shelf"),
    ("BME280 sensor",                 (67.0, 86.0, 58.0, 76.0, 8.5, 18.0),                     1, "#1aa3a3", "shelf"),
    ("130 DC motor (on partition)",   ("cyl", 50.0, 50.0, 10.0, 0.0, MOTOR_LEN),              18, "#d9822b", "partition"),
]
# small items with no fixed place: counted at the geometric centre for mass and inertia
LOOSE_MASS = {"jumper wires": 15, "screws (4 x M2.5, 4 x M3)": 6, "LED, switch, regulator": 6}


def deck_top(deck):
    return {"base": 0.0, "shelf": SH_TOP, "partition": P_TOP}[deck]


def placed(env, deck):
    """Envelope with shelf and partition parts lifted to the deck height."""
    dz = deck_top(deck)
    if env[0] == "cyl":
        _, cx, cy, r, z0, z1 = env
        return ("cyl", cx, cy, r, z0 + dz, z1 + dz)
    x0, x1, y0, y1, z0, z1 = env
    return (x0, x1, y0, y1, z0 + dz, z1 + dz)


# =====================================================================
# 3. GEOMETRY HELPERS
# =====================================================================
def box(x, y, z, at=(0, 0, 0)):
    return Manifold.cube([x, y, z]).translate(list(at))


def cyl(h, r, at=(0, 0, 0)):
    return Manifold.cylinder(h, r, r, SEG).translate(list(at))


def env_solid(env):
    if env[0] == "cyl":
        _, cx, cy, r, z0, z1 = env
        return cyl(z1 - z0, r, at=(cx, cy, z0))
    x0, x1, y0, y1, z0, z1 = env
    return box(x1 - x0, y1 - y0, z1 - z0, at=(x0, y0, z0))


def to_trimesh(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3],
                           np.asarray(mesh.tri_verts), process=True)


def hexagon(af, h, at):
    r = af / np.sqrt(3)
    pts = [(r * np.cos(a), r * np.sin(a)) for a in np.arange(6) * np.pi / 3]
    return CrossSection([pts]).extrude(h).translate(list(at))


# =====================================================================
# 4. PARTS (built in their installed position)
# =====================================================================
def frame():
    body = box(W, W, H) - box(W - 2 * WALL, W - 2 * WALL, H, at=(WALL, WALL, WALL))

    # solid corner rails
    for cx in (0, W - RAIL):
        for cy in (0, W - RAIL):
            body = body + box(RAIL, RAIL, H, at=(cx, cy, 0))

    # side windows with a chamfered top so the printer only bridges 30 mm
    pts = [(15, 10), (85, 10), (85, 80), (65, 100), (35, 100), (15, 80)]
    win = CrossSection([pts]).extrude(W + 2).rotate([90, 0, 0]).translate([0, W + 1, 0])
    win_x = win.translate([-W / 2, -W / 2, 0]).rotate([0, 0, 90]).translate([W / 2, W / 2, 0])
    body = body - win - win_x

    # notch in the bottom strip of the -X wall so the Pi microSD card can be pulled out
    body = body - box(WALL + 2, 24, 7, at=(-1, W / 2 - 12, WALL + 1))

    # Raspberry Pi standoffs, board centred, USB and Ethernet end facing the +X window
    bx, by = (W - PI_L) / 2, (W - PI_W) / 2
    for hx, hy in PI_HOLES:
        x, y = bx + hx, by + hy
        body = body + cyl(STANDOFF_H, STANDOFF_R, at=(x, y, WALL))
        body = body - cyl(STANDOFF_H + 2.0, M25_PILOT_R, at=(x, y, WALL - 1.0))  # blind hole

    # M3 pilot holes in the top of each rail for the lid screws
    for cx in (RAIL / 2, W - RAIL / 2):
        for cy in (RAIL / 2, W - RAIL / 2):
            body = body - cyl(13, M3_PILOT_R, at=(cx, cy, H - 12))

    # rod bosses: each rod goes through a boss, with a hex pocket underneath so a nut sits flush,
    # and a second nut is tightened on top of the boss (5.6 mm of plastic clamped between them)
    for x, y in ROD_XY:
        body = body + cyl(BOSS_H, BOSS_R, at=(x, y, WALL))
    for x, y in ROD_XY:
        body = body - cyl(WALL + BOSS_H + 2, M3_CLEAR_R, at=(x, y, -1))
        body = body - hexagon(NUT_AF + 0.3, NUT_H, at=(x, y, -0.01))

    # cable hole in the base
    body = body - cyl(WALL + 2, 5, at=(W / 2, 12, -1))
    return body


def deck_plate():
    """Common deck outline: fills the inside of the frame, notched round the rails,
    with a clearance hole for each corner rod. Built with its underside at z = 0."""
    lo = W - 2 * WALL - 2 * CLEAR
    plate = box(lo, lo, DECK_T, at=(WALL + CLEAR, WALL + CLEAR, 0))
    for cx in (0, W - DECK_NOTCH):
        for cy in (0, W - DECK_NOTCH):
            plate = plate - box(DECK_NOTCH, DECK_NOTCH, DECK_T + 2, at=(cx, cy, -1))
    for x, y in ROD_XY:
        plate = plate - cyl(DECK_T + 2, M3_CLEAR_R, at=(x, y, -1))
    return plate


def shelf_print():
    plate = deck_plate()
    # zip-tie slots on both long sides of the battery holder
    for x in (11.8, 56.6):
        for y in (35.0, 70.0):
            plate = plate - box(2.6, 6, DECK_T + 2, at=(x, y - 3, -1))
    # wire pass-through: Pi GPIO wires come up here, motor wires go down to the driver
    plate = plate - box(24, 12, DECK_T + 2, at=(60, 81, -1))
    plate = plate - box(30, 8, DECK_T + 2, at=(20, 4.5, -1))
    return plate


def shelf():
    return shelf_print().translate([0, 0, SH_Z])


def partition_print():
    """Partition in print orientation: plate on the bed, motor sleeve pointing up."""
    c = W / 2
    part = deck_plate()
    # X-shaped lightening and wire openings, like the course frame plates
    for k in range(4):
        tri = CrossSection([[(20, 12), (80, 12), (50, 36)]]).extrude(DECK_T + 2)
        tri = tri.translate([-c, -c, -1]).rotate([0, 0, 90 * k]).translate([c, c, 0])
        part = part - tri
    # motor sleeve with a D-shaped bore so the motor cannot turn in it
    part = part + cyl(SLEEVE_H, SLEEVE_R, at=(c, c, DECK_T))
    bore = cyl(SLEEVE_H + 1, MOTOR_D / 2, at=(c, c, DECK_T)) ^ \
        box(MOTOR_D + 2, MOTOR_FLAT, SLEEVE_H + 1, at=(c - MOTOR_D / 2 - 1, c - MOTOR_FLAT / 2, DECK_T))
    part = part - bore
    # hole under the motor for its terminals, and a slot in the sleeve for a zip tie
    part = part - cyl(DECK_T + 2, TERMINAL_HOLE_R, at=(c, c, -1))
    part = part - box(30, 4, 6, at=(c - 15, c - 2, DECK_T + SLEEVE_H - 8))
    return part


def partition():
    return partition_print().translate([0, 0, P_Z])


def flywheel_print():
    wheel = cyl(FW_WEB_H, FW_R)
    wheel = wheel + (cyl(FW_RIM_H, FW_R) - cyl(FW_RIM_H + 1, FW_RIM_IN, at=(0, 0, -0.5)))
    wheel = wheel + cyl(FW_HUB_H, FW_HUB_R)
    wheel = wheel - cyl(FW_HUB_H + 2, SHAFT_R, at=(0, 0, -1))
    rr = (FW_R + FW_RIM_IN) / 2
    for k in range(8):
        a = 2 * np.pi * k / 8
        wheel = wheel - cyl(FW_RIM_H + 2, 1.6, at=(rr * np.cos(a), rr * np.sin(a), -1))
    return wheel


def fw_z0():
    """Flywheel bottom as installed: it follows the partition."""
    return P_TOP + MOTOR_LEN + FW_GAP


def flywheel():
    return flywheel_print().translate([W / 2, W / 2, fw_z0()])


def lid_print():
    """Lid in print orientation: plate on the bed, lip pointing up."""
    part = box(W, W, WALL)
    lo = W - 2 * WALL - 2 * CLEAR
    lip = box(lo, lo, LIP_H, at=((W - lo) / 2, (W - lo) / 2, WALL))
    li = lo - 4
    lip = lip - box(li, li, LIP_H + 2, at=((W - li) / 2, (W - li) / 2, WALL - 1))
    for cx in (0, W - RAIL - 0.5):
        for cy in (0, W - RAIL - 0.5):
            lip = lip - box(RAIL + 0.5, RAIL + 0.5, LIP_H + 2, at=(cx, cy, WALL - 1))
    part = part + lip
    # two holes at the centre for the hanging thread: it loops down one and up the other and is
    # tied above the lid, so nothing hangs down towards the spinning motor shaft
    for dx in (-THREAD_HOLE_GAP / 2, THREAD_HOLE_GAP / 2):
        part = part - cyl(WALL + 2, THREAD_HOLE_R, at=(W / 2 + dx, W / 2, -1))
    # M3 clearance holes matching the rail pilot holes
    for cx in (RAIL / 2, W - RAIL / 2):
        for cy in (RAIL / 2, W - RAIL / 2):
            part = part - cyl(WALL + 2, M3_CLEAR_R, at=(cx, cy, -1))
    return part


def lid():
    return lid_print().mirror([0, 0, 1]).translate([0, 0, H + WALL])


def nut_heights():
    """Bottom of every nut on one rod: base pocket, top of boss, then the deck nuts."""
    z = [0.0, WALL + BOSS_H]
    z += [P_TOP] if USE_SPACERS else [SH_Z - NUT_H, SH_TOP, P_Z - NUT_H, P_TOP]
    return z


def rods():
    """Bought hardware, not printed: 4 rods with their nuts."""
    r = Manifold()
    for x, y in ROD_XY:
        r = r + cyl(ROD_TOP, ROD_R, at=(x, y, 0))
        for z in nut_heights():
            r = r + hexagon(NUT_AF, NUT_H, at=(x, y, z))
    return r


def spacer_lengths():
    return (SH_Z - (WALL + BOSS_H + NUT_H), P_Z - SH_TOP)


def spacers():
    """Spacer tubes as installed: lower ones from the boss nut to the shelf, upper ones between decks."""
    low, up = spacer_lengths()
    m = Manifold()
    for x, y in ROD_XY:
        for z0, h in ((WALL + BOSS_H + NUT_H, low), (SH_TOP, up)):
            m = m + (cyl(h, SPACER_R_OUT, at=(x, y, z0)) - cyl(h + 2, SPACER_R_IN, at=(x, y, z0 - 1)))
    return m


def spacers_print():
    low, up = spacer_lengths()
    m = Manifold()
    for i in range(4):
        for j, h in enumerate((low, up)):
            x, y = 6 + i * 10, 6 + j * 10
            m = m + (cyl(h, SPACER_R_OUT, at=(x, y, 0)) - cyl(h + 2, SPACER_R_IN, at=(x, y, -1)))
    return m


def fit_test_print():
    """Small test piece with the critical fits, to print before the big parts."""
    part = box(70, 30, DECK_T)
    sc = (17.0, 15.0)                                         # motor seat
    part = part + cyl(8, SLEEVE_R, at=(sc[0], sc[1], DECK_T))
    part = part + cyl(BOSS_H, BOSS_R, at=(38, 8, DECK_T))      # rod boss
    part = part + cyl(FW_HUB_H, FW_HUB_R, at=(38, 22, DECK_T))  # flywheel hub
    part = part + cyl(STANDOFF_H, STANDOFF_R, at=(52, 8, DECK_T))  # Pi standoff
    part = part + box(RAIL, RAIL, 12, at=(58, 3, DECK_T))       # rail top
    bore = cyl(9, MOTOR_D / 2, at=(sc[0], sc[1], DECK_T)) ^ \
        box(MOTOR_D + 2, MOTOR_FLAT, 9, at=(sc[0] - MOTOR_D / 2 - 1, sc[1] - MOTOR_FLAT / 2, DECK_T))
    part = part - bore - cyl(DECK_T + 2, TERMINAL_HOLE_R, at=(sc[0], sc[1], -1))
    part = part - cyl(DECK_T + BOSS_H + 2, M3_CLEAR_R, at=(38, 8, -1))
    part = part - hexagon(NUT_AF + 0.3, NUT_H, at=(38, 8, -0.01))
    part = part - cyl(DECK_T + FW_HUB_H + 2, SHAFT_R, at=(38, 22, -1))
    part = part - cyl(STANDOFF_H + 2, M25_PILOT_R, at=(52, 8, DECK_T - 1))
    part = part - cyl(DECK_T + 2, M3_CLEAR_R, at=(52, 22, -1))  # deck rod hole: rod must slide freely
    part = part - cyl(13, M3_PILOT_R, at=(58 + RAIL / 2, 3 + RAIL / 2, DECK_T + 1))
    return part


def rod_keepout():
    """Rod plus nut zone along the full height, kept free of components."""
    r = Manifold()
    for x, y in ROD_XY:
        r = r + cyl(ROD_TOP, NUT_R, at=(x, y, 0))
    return r


PARTS = {  # name: (installed, print orientation)
    "frame": (frame, frame),
    "shelf": (shelf, shelf_print),
    "partition": (partition, partition_print),
    "flywheel": (flywheel, flywheel_print),
    "lid": (lid, lid_print),
}
if USE_SPACERS:
    PARTS["spacers"] = (spacers, spacers_print)


# =====================================================================
# 5. CHECKS AND CALCULATIONS
# =====================================================================
def comp_solids():
    return [(c[0], env_solid(placed(c[1], c[4]))) for c in COMPONENTS]


def deck_height(deck):
    return max(placed(c[1], c[4])[-1] for c in COMPONENTS if c[4] == deck)


def adjustable_ranges():
    """Range of the underside height of each deck, the other deck staying where it is."""
    base_top = max(deck_height("base"), PI_TOP)
    shelf_parts = deck_height("shelf") - SH_TOP          # tallest part on the shelf
    wheel_stack = DECK_T + MOTOR_LEN + FW_GAP + FW_RIM_H  # partition underside to flywheel top
    nh = 0.0 if USE_SPACERS else NUT_H                  # nuts under the decks need room
    sh_min = max(base_top + 1.0 + nh, WALL + BOSS_H + NUT_H + 2.0)
    sh_max = P_Z - nh - WIRE_GAP - shelf_parts - DECK_T
    p_min = SH_TOP + shelf_parts + WIRE_GAP + nh
    p_max = H - TOP_GAP - wheel_stack
    return (sh_min, sh_max), (p_min, p_max)


def mass_properties(installed):
    """List of (name, mass g, centre of mass, inertia tensor g*mm^2 about own CoM, group)."""
    items = []
    for name, m in installed.items():
        tm = to_trimesh(m)
        mass = tm.volume / 1000 * DENSITY * SOLID_SHARE[name]
        tm.density = mass / tm.volume
        items.append((f"printed {name}", mass, tm.center_mass, tm.moment_inertia, name))
    if FW_BOLTS:
        rr = (FW_R + FW_RIM_IN) / 2
        for k in range(FW_BOLTS):
            a = 2 * np.pi * k / FW_BOLTS
            p = np.array([W / 2 + rr * np.cos(a), W / 2 + rr * np.sin(a), fw_z0() + FW_RIM_H / 2])
            items.append(("flywheel bolt", FW_BOLT_MASS, p, np.zeros((3, 3)), "flywheel"))
    for x, y in ROD_XY:  # rods and their 5 nuts each
        m_rod = ROD_LEN * ROD_MASS_PER_MM
        I = np.diag([m_rod * ROD_LEN ** 2 / 12] * 2 + [0.0])
        items.append(("corner rod", m_rod, np.array([x, y, ROD_LEN / 2]), I, "body"))
        zs = nut_heights()
        items.append(("corner nuts", len(zs) * NUT_MASS, np.array([x, y, np.mean(zs)]), np.zeros((3, 3)), "body"))
    for name, env, mass, _, deck in COMPONENTS:
        tm = to_trimesh(env_solid(placed(env, deck)))
        tm.density = mass / tm.volume
        items.append((name, mass, tm.center_mass, tm.moment_inertia, "body"))
    for name, mass in LOOSE_MASS.items():
        items.append((name, mass, np.array([W / 2, W / 2, H / 2]), np.zeros((3, 3)), "body"))
    return items


def combine(items):
    m = sum(i[1] for i in items)
    com = sum(i[1] * i[2] for i in items) / m
    I = np.zeros((3, 3))
    for _, mi, ci, Ii, _ in items:
        d = ci - com
        I += Ii + mi * (np.dot(d, d) * np.eye(3) - np.outer(d, d))
    return m, com, I


def izz_about_axis(items, axis_xy):
    total = 0.0
    for _, mi, ci, Ii, _ in items:
        r2 = (ci[0] - axis_xy[0]) ** 2 + (ci[1] - axis_xy[1]) ** 2
        total += Ii[2, 2] + mi * r2
    return total


def fit_check(installed):
    solids = comp_solids()
    structure = dict(installed)
    structure["corner rods and nuts"] = rod_keepout() + rods()
    hits = []
    for n, s in solids:
        for pn, p in structure.items():
            if n.startswith("130 DC motor") and pn == "partition":
                continue  # the motor sits inside the partition sleeve by design
            v = (s ^ p).volume()
            if v > 0.5:
                hits.append((n, pn, v))
    for i in range(len(solids)):
        for j in range(i + 1, len(solids)):
            v = (solids[i][1] ^ solids[j][1]).volume()
            if v > 0.5:
                hits.append((solids[i][0], solids[j][0], v))
    # printed parts against each other and against the rods
    names = list(structure)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            if "corner rods and nuts" in (a, b) and "frame" in (a, b):
                continue  # rods pass through the base holes by design
            other = b if a == "corner rods and nuts" else a
            if "corner rods and nuts" in (a, b) and other in ("shelf", "partition", "spacers"):
                v = (rods() ^ structure[other]).volume()  # these sit on the rods by design
            else:
                v = (structure[a] ^ structure[b]).volume()
            if v > 0.5:
                hits.append((a, b, v))
    used = sum(s.volume() for _, s in solids) / 1000
    inner = (W - 2 * WALL) ** 2 * (H - WALL) / 1000
    return hits, used, inner


def print_plan(meshes):
    fil_area = np.pi * (FILAMENT_D / 20) ** 2   # cm2
    rows, plates = [], [[]]
    order = sorted(meshes.items(), key=lambda kv: -np.prod((kv[1].bounds[1] - kv[1].bounds[0])[:2]))
    x = y = row_h = 0.0
    gap = 10.0
    for name, tm in order:
        sx, sy, _ = tm.bounds[1] - tm.bounds[0]
        if x + sx > BED[0]:
            x, y, row_h = 0.0, y + row_h + gap, 0.0
        if y + sy > BED[1]:
            plates.append([])
            x = y = row_h = 0.0
        plates[-1].append(name)
        x += sx + gap
        row_h = max(row_h, sy)
    for name, tm in meshes.items():
        mass = tm.volume / 1000 * DENSITY * SOLID_SHARE[name]
        length_m = mass / DENSITY / fil_area / 100
        rows.append((name, mass, length_m, mass / 1000 * FILAMENT_COST))
    return rows, plates


# =====================================================================
# 6. IMAGES
# =====================================================================
COLORS = {"frame": "#8f9aa6", "shelf": "#a9b4bf", "partition": "#6f8fa8", "flywheel": "#d9822b",
          "lid": "#4f7096", "rods": "#3d3d3d", "spacers": "#c9a227"}


def _shade(ax, tm, color, alpha=1.0):
    import matplotlib.colors as mc
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    L = np.array([0.35, -0.55, 0.75]); L /= np.linalg.norm(L)
    k = 0.45 + 0.55 * np.clip(tm.face_normals @ L, 0, 1)
    col = np.outer(k, mc.to_rgb(color))
    ax.add_collection3d(Poly3DCollection(tm.triangles, facecolors=np.c_[col, np.full(len(col), alpha)],
                                         edgecolor="none"))


def _axes(fig, pos, lim, view):
    ax = fig.add_subplot(*pos, projection="3d", computed_zorder=False)
    (x0, x1), (y0, y1), (z0, z1) = lim
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_zlim(z0, z1)
    ax.set_box_aspect((x1 - x0, y1 - y0, z1 - z0)); ax.view_init(*view); ax.set_axis_off()
    return ax


def make_images(installed, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    tm = {k: to_trimesh(v) for k, v in installed.items()}
    tm["rods"] = to_trimesh(rods())

    # assembled, lid see-through
    fig = plt.figure(figsize=(8, 7), dpi=150)
    ax = _axes(fig, (1, 1, 1), ((-5, 105), (-5, 105), (0, 120)), (24, -55))
    for k in ("rods", "spacers", "partition", "flywheel", "frame", "lid"):
        if k in tm:
            _shade(ax, tm[k], COLORS[k], 0.45 if k == "lid" else 1.0)
    fig.savefig(f"{out}/assembled.png", bbox_inches="tight", facecolor="white"); plt.close(fig)

    # exploded, in assembly order
    order = tuple(k for k in ("frame", "rods", "spacers", "shelf", "partition", "flywheel", "lid") if k in tm)
    lift = {"frame": 0, "rods": 0, "spacers": 0, "shelf": 25, "partition": 70, "flywheel": 115, "lid": 165}
    label = {"frame": "frame", "rods": "4 M3 rods with nuts", "spacers": "spacer tubes", "shelf": "shelf",
             "partition": "partition with motor sleeve", "flywheel": "flywheel", "lid": "lid"}
    fig = plt.figure(figsize=(7, 11), dpi=140)
    ax = _axes(fig, (1, 1, 1), ((-5, 105), (-5, 105), (0, 290)), (18, -55))
    for k in order:
        m = tm[k].copy(); m.apply_translation([0, 0, lift[k]])
        _shade(ax, m, COLORS[k], 0.3 if k == "frame" else 1.0)
    fig.legend([Patch(color=COLORS[k]) for k in order],
               [label[k] for k in order], loc="lower center", ncol=3)
    fig.savefig(f"{out}/exploded.png", bbox_inches="tight", facecolor="white"); plt.close(fig)

    # internal layout
    fig = plt.figure(figsize=(16, 8), dpi=110)
    for i, (view, title) in enumerate([((25, -55), "View from front"), ((25, 125), "View from back")]):
        ax = _axes(fig, (1, 2, i + 1), ((0, 100), (0, 100), (0, 115)), view)
        _shade(ax, tm["rods"], COLORS["rods"])
        if "spacers" in tm:
            _shade(ax, tm["spacers"], COLORS["spacers"])
        for k in ("shelf", "partition", "flywheel"):
            _shade(ax, tm[k], COLORS[k], 0.9)
        for name, env, _, c, deck in COMPONENTS:
            _shade(ax, to_trimesh(env_solid(placed(env, deck))), c)
        _shade(ax, tm["frame"], COLORS["frame"], 0.18)
        ax.set_title(title)
    keys = ("shelf", "partition", "flywheel", "rods")
    fig.legend([Patch(color=c[3]) for c in COMPONENTS] + [Patch(color=COLORS[k]) for k in keys],
               [c[0] for c in COMPONENTS] + ["shelf", "partition", "flywheel", "M3 rods and nuts"],
               loc="lower center", ncol=4, fontsize=9)
    fig.savefig(f"{out}/layout.png", bbox_inches="tight", facecolor="white"); plt.close(fig)


# =====================================================================
# 7. MAIN
# =====================================================================
def main(out):
    os.makedirs(out, exist_ok=True)
    installed = {k: v[0]() for k, v in PARTS.items()}
    lines = ["# LuxSat-1 structure report", "",
             f"Material {MATERIAL}, {DENSITY} g/cm3. Component sizes and masses are typical values: "
             "measure your kit and update COMPONENTS in the script if they differ.", ""]

    # STL files
    lines += ["## STL files", "", "| Part | Size X x Y x Z (mm) | Watertight |", "| --- | --- | --- |"]
    print_meshes = {}
    for name, (_, pfn) in PARTS.items():
        tm = to_trimesh(pfn())
        tm.export(f"{out}/{name}.stl")
        print_meshes[name] = tm
        s = tm.bounds[1] - tm.bounds[0]
        lines.append(f"| {name}.stl | {s[0]:.1f} x {s[1]:.1f} x {s[2]:.1f} | {'yes' if tm.is_watertight else 'NO'} |")
    ft = to_trimesh(fit_test_print())
    ft.export(f"{out}/fit_test.stl")
    s = ft.bounds[1] - ft.bounds[0]
    lines.append(f"| fit_test.stl (print first) | {s[0]:.1f} x {s[1]:.1f} x {s[2]:.1f} | "
                 f"{'yes' if ft.is_watertight else 'NO'} |")

    # mass properties
    items = mass_properties(installed)
    m_all, com, I_all = combine(items)
    body = [i for i in items if i[4] != "flywheel"]
    rotor = [i for i in items if i[4] == "flywheel"]
    axis = (W / 2, W / 2)
    I_body = izz_about_axis(body, axis) * 1e-9      # kg m^2
    I_wheel = izz_about_axis(rotor, axis) * 1e-9
    m_wheel = sum(i[1] for i in rotor)
    w_body = I_wheel * (WHEEL_MAX_RPM * 2 * np.pi / 60) / I_body
    off = com - np.array([W / 2, W / 2, H / 2])

    # CubeSat size and mass check
    fr = to_trimesh(installed["frame"]).bounds
    sx, sy, sz = fr[1] - fr[0]
    protrusion = max(0.0, fw_z0() + FW_RIM_H - H)
    def ok(c): return "PASS" if c else "WARN"
    lines += ["", "## CubeSat Design Specification check (1U)", "",
              "| Rule | Limit | This design | Result |", "| --- | --- | --- | --- |",
              f"| Outer width X | {W} +/- {CDS_TOL} mm | {sx:.2f} mm | {ok(abs(sx - W) <= CDS_TOL)} |",
              f"| Outer depth Y | {W} +/- {CDS_TOL} mm | {sy:.2f} mm | {ok(abs(sy - W) <= CDS_TOL)} |",
              f"| Outer height Z | {H} +/- {CDS_TOL} mm | {sz:.2f} mm | {ok(abs(sz - H) <= CDS_TOL)} |",
              f"| Rail width | at least 8.5 mm | {RAIL} mm | {ok(RAIL >= 8.5)} |",
              f"| Total mass | at most {CDS_MAX_MASS / 1000:.1f} kg | {m_all / 1000:.3f} kg | {ok(m_all <= CDS_MAX_MASS)} |",
              f"| Centre of mass X | within {CDS_COM_LIMIT:.0f} mm of centre | {off[0]:+.1f} mm | {ok(abs(off[0]) <= CDS_COM_LIMIT)} |",
              f"| Centre of mass Y | within {CDS_COM_LIMIT:.0f} mm of centre | {off[1]:+.1f} mm | {ok(abs(off[1]) <= CDS_COM_LIMIT)} |",
              f"| Centre of mass Z | within {CDS_COM_LIMIT:.0f} mm of centre | {off[2]:+.1f} mm | {ok(abs(off[2]) <= CDS_COM_LIMIT)} |",
              f"| Protrusion beyond outer surface | at most {CDS_PROTRUSION} mm | {protrusion:.1f} mm (wheel is inside) | "
              f"{ok(protrusion <= CDS_PROTRUSION)} |",
              "", "The rails are printed plastic, while the specification requires hard anodised aluminium. "
              "That is accepted for a laboratory demonstrator.", ""]

    # adjustable decks
    (s0, s1), (p0, p1) = adjustable_ranges()
    lines += ["## Adjustable decks", "",
              ("Both decks slide on the 4 corner rods. Printed spacer tubes hold them at the set heights and "
               "one nut on top of the partition clamps the stack. To move a deck, change SH_Z or P_Z and "
               "reprint the spacers, or set USE_SPACERS = False to lock each deck with nuts instead."
               if USE_SPACERS else
               "Both decks slide on the 4 corner rods and lock with a nut below and a nut above each corner."),
              "Heights are measured from the outside bottom of the frame to the underside of the deck.", "",
              "| Deck | Set to | Can move between | Free travel |", "| --- | --- | --- | --- |",
              f"| Shelf (SH_Z) | {SH_Z:.1f} mm | {s0:.1f} and {s1:.1f} mm | {max(0, s1 - s0):.1f} mm |",
              f"| Partition (P_Z) | {P_Z:.1f} mm | {p0:.1f} and {p1:.1f} mm | {max(0, p1 - p0):.1f} mm |",
              "", "Each range assumes the other deck stays where it is set and the parts listed in COMPONENTS. "
              "Removing or replacing parts on a deck widens or narrows the range: run the script again "
              "after any change.", ""]
    if not (s0 <= SH_Z <= s1 and p0 <= P_Z <= p1):
        lines += ["**WARNING: a deck is set outside its allowed range.**", ""]

    # fit check
    hits, used, inner = fit_check(installed)
    lines += ["## Fit check", ""]
    if hits:
        lines += ["| Part | Hits | Overlap (mm3) |", "| --- | --- | --- |"] + \
                 [f"| {a} | {b} | {v:.0f} |" for a, b, v in hits]
    else:
        lines.append("No collisions between any component, the frame, the decks, the rods and nuts, "
                     "the flywheel or the lid.")
    lines += ["", f"Components use about {used:.0f} cm3 of the {inner:.0f} cm3 internal volume "
              f"({used / inner * 100:.0f}%).", "",
              f"Gap between the Pi USB-C side and the wall: {(W - PI_W) / 2 - WALL:.0f} mm, "
              "so use a right-angle USB-C cable.",
              f"Clearance between the flywheel top and the underside of the lid: {H - fw_z0() - FW_RIM_H:.1f} mm.", ""]

    # mass and inertia
    lines += ["## Mass, centre of mass and moment of inertia", "", "| Item | Mass (g) |", "| --- | --- |"]
    for name in PARTS:
        lines.append(f"| printed {name} | {sum(i[1] for i in items if i[0] == f'printed {name}'):.0f} |")
    if FW_BOLTS:
        lines.append(f"| {FW_BOLTS} x M3 balance bolts on flywheel | {FW_BOLTS * FW_BOLT_MASS:.0f} |")
    lines.append(f"| 4 M3 rods and {4 * len(nut_heights())} nuts | "
                 f"{sum(i[1] for i in items if i[0].startswith('corner')):.0f} |")
    for name, _, mass, _, _ in COMPONENTS:
        lines.append(f"| {name} | {mass} |")
    for name, mass in LOOSE_MASS.items():
        lines.append(f"| {name} | {mass} |")
    lines += [f"| **Total** | **{m_all:.0f}** |", "",
              f"Centre of mass: X {com[0]:.1f}, Y {com[1]:.1f}, Z {com[2]:.1f} mm from the bottom corner "
              f"({off[0]:+.1f}, {off[1]:+.1f}, {off[2]:+.1f} mm from the geometric centre).", "",
              "| Quantity | Value | Use |", "| --- | --- | --- |",
              f"| Body inertia about the spin axis, Izz (everything except the wheel) | {I_body:.3e} kg m2 | "
              "Plant inertia in the Simulink model |",
              f"| Flywheel inertia, Iw (wheel and bolts) | {I_wheel:.3e} kg m2 | Reaction wheel inertia in the model |",
              f"| Flywheel mass | {m_wheel:.0f} g | |",
              f"| Inertia ratio Iw / Izz | {I_wheel / I_body:.3f} | Higher means more control authority |",
              f"| Body rate if the wheel goes from 0 to {WHEEL_MAX_RPM} rpm (ideal) | {np.degrees(w_body):.0f} deg/s | "
              "Upper limit with no friction; the real rate is lower |",
              "", "Full inertia tensor of the whole CubeSat about its centre of mass (kg m2):", "", "```"]
    lines += ["  ".join(f"{v:+.3e}" for v in row) for row in I_all * 1e-9]
    lines += ["```", "",
              f"Hanging test: the centre of mass is {off[0]:+.1f} mm in X and {off[1]:+.1f} mm in Y from the middle "
              "of the lid, so loop the thread through the two centre holes and knot it above the lid.", ""]

    # print plan and hardware
    rows, plates = print_plan(print_meshes)
    settings = {"frame": "0.2 mm layers, 3 walls, 25% infill, upright, no supports",
                "shelf": "0.2 mm layers, 3 walls, 25% infill, flat",
                "partition": "0.2 mm layers, 3 walls, 30% infill, plate down, no supports",
                "flywheel": "0.2 mm layers, 100% infill",
                "lid": "0.2 mm layers, 3 walls, 25% infill, plate down, no supports",
                "spacers": "0.2 mm layers, 100% infill, upright, with a brim"}
    lines += ["## Print plan", "", f"{MATERIAL}, {FILAMENT_D} mm filament, {FILAMENT_COST:.0f} EUR/kg, "
              f"bed {BED[0]:.0f} x {BED[1]:.0f} mm.", "",
              "| Part | Mass (g) | Filament (m) | Cost (EUR) | Settings |", "| --- | --- | --- | --- | --- |"]
    for name, mass, length, cost in rows:
        lines.append(f"| {name} | {mass:.0f} | {length:.1f} | {cost:.2f} | {settings[name]} |")
    lines.append(f"| **Total** | **{sum(r[1] for r in rows):.0f}** | **{sum(r[2] for r in rows):.1f}** | "
                 f"**{sum(r[3] for r in rows):.2f}** | |")
    lines += [""] + [f"Plate {i + 1}: {', '.join(p)}" for i, p in enumerate(plates)] + [""]
    lines += ["## Hardware to buy", "", "| Item | Qty | Use |", "| --- | --- | --- |",
              f"| M3 threaded rod, cut to {ROD_LEN:.0f} mm | 4 | Corner rods that carry the decks |",
              f"| M3 nut | {4 * len(nut_heights())} | 1 in each base pocket, 1 on top of each boss, " +
              ("1 on top of the partition |" if USE_SPACERS else "1 below and 1 above each deck |"),
              "| M3 x 8 screw | 4 | Lid to the rail tops |",
              "| M2.5 x 6 screw | 4 | Raspberry Pi to its standoffs |",
              f"| M3 x 10 bolt and nut | {FW_BOLTS} | Flywheel balance weights |", ""]

    # parameters
    lines += ["## Design parameters", "", "| Parameter | Value |", "| --- | --- |"]
    if USE_SPACERS:
        lo, up = spacer_lengths()
        lines.insert(lines.index("## Design parameters"),
                     f"Spacer tubes: 4 x {lo:.1f} mm (base to shelf) and 4 x {up:.1f} mm (shelf to partition).\n")
    for k in ["W", "H", "WALL", "RAIL", "LIP_H", "CLEAR", "STANDOFF_H", "BOSS_H", "ROD_IN", "ROD_LEN", "DECK_T",
              "USE_SPACERS", "TERMINAL_HOLE_R", "SHAFT_R",
              "SH_Z", "P_Z", "MOTOR_D", "MOTOR_FLAT", "SLEEVE_H", "FW_R", "FW_RIM_IN", "FW_RIM_H",
              "FW_WEB_H", "SHAFT_R", "FW_BOLTS", "WHEEL_MAX_RPM", "MATERIAL"]:
        v = globals()[k]
        lines.append(f"| {k} | {round(v, 2) if isinstance(v, float) else v} |")

    make_images(installed, out)
    report = "\n".join(lines) + "\n"
    with open(f"{out}/report.md", "w") as f:
        f.write(report)
    print(report)
    print(f"Files written to {os.path.abspath(out)}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "luxsat1_output")
