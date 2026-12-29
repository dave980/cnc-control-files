#!/usr/bin/env python3
"""Drilling jobs for the second spoilboard: 3/4 MDF, 1140 x 1155 mm.

The new board sits on the old spoilboard at machine X0 to X-1140 and
Y-22.4 to Y-1177.4: against the old fence at X0, and against an 8 mm
spacer (a 5/16 in drill shank) held to the end stop post at Y-14.48.

Job A, old board, before the new board goes on:
    two 10 mm locating dowel holes, 15 mm deep.
Job B, new board, laid in place and clamped at its edges:
    the two dowel holes through, clearance holes for the insert R pin and
    the R2 dowel, the two standard-sheet pin holes (P1 X-300, P2 X-914, both
    Y-287), and the counterbored screw holes.

All positions are machine X and Y (G53 style, through G54 with X0 Y0 at
machine 0 0). Z0 is set with the touch plate at one spot per job; the
other holes get their depth from the old board's height map, because the
new board follows the old board's shape until it is planed.

Usage:
  python3 tools/second_spoilboard.py --thickness 19.05
     (measure the MDF; writes jobs/spoilboard/second_board_A.nc and _B.nc)
"""
import argparse, csv, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from check_gcode import check

TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP = os.path.join(TOP, "data", "spoilboard_heightmap.csv")

BOARD = (0.0, -1140.0, -22.4, -1177.4)      # x right, x left, y back, y front
TOOL = 6.35                                  # T1 SpeTool W04019
RPM, F_HELIX, F_PLUNGE, F_RAPIDISH = 18000, 1000, 600, 3000
PITCH = 1.0                                  # mm per helix turn
SAFE = 10.0                                  # above Z0

R_PIN = (-25.8, -287.0)                      # insert R, pin centre
R2 = (-690.0, -287.0)
# Standard-sheet pins (cabinets repo, standard full-width sheet): hole H after tile 1 is drilled at
# X-300 Y-1100 and goes on P1; after tile 2 at X-914 Y-1100 and goes on P2. Plain blind holes in the
# new board for a 10 mm pin, PIN_DEPTH below the planed top.
P1, P2 = (-300.0, -287.0), (-914.0, -287.0)
PIN_DEPTH = 12.0
DOWELS = [(-50.0, -615.0), (-1100.0, -615.0)]
SCREW_X = [-50.0, -400.0, -750.0, -1100.0]
SCREW_Y = [-60.0, -430.0, -800.0, -1140.0]
AVOID = [(R_PIN, 30), (R2, 25), ((-25.8, -1100.0), 25), ((-690.0, -1100.0), 25),
         ((-350.0, -8.0), 25), (P1, 30), (P2, 30), ((P1[0], -1100.0), 25), ((P2[0], -1100.0), 25)] + \
    [(d, 40) for d in DOWELS]

# Programmed sizes. Holes cut about 0.22 mm under size in MDF.
D_DOWEL = 10.30        # cuts about 10.08, snug on a 10 mm dowel
D_R2 = 10.45           # cuts about 10.23, clearance for the R2 dowel
D_RPIN = 12.0          # clearance for the M10 pin
D_CBORE = 12.0         # screw head counterbore
D_SCREW = 8.0          # clearance for a no. 8 screw, room for chips


class Surface:
    """Old board top from the height map, bilinear."""
    def __init__(self, path):
        p = {}
        for r in csv.DictReader(open(path)):
            p[(float(r["x"]), float(r["y"]))] = float(r["surface_z"])
        self.xs = sorted({k[0] for k in p}, reverse=True)
        self.ys = sorted({k[1] for k in p}, reverse=True)
        self.p = p

    @staticmethod
    def _br(v, ax):
        v = min(max(v, ax[-1]), ax[0])
        for i in range(len(ax) - 1):
            if ax[i] >= v >= ax[i + 1]:
                return i, (ax[i] - v) / (ax[i] - ax[i + 1])
        return len(ax) - 2, 1.0

    def z(self, x, y):
        i, tx = self._br(x, self.xs)
        j, ty = self._br(y, self.ys)
        q = lambda a, b: self.p[(self.xs[a], self.ys[b])]
        top = q(i, j) * (1 - tx) + q(i + 1, j) * tx
        bot = q(i, j + 1) * (1 - tx) + q(i + 1, j + 1) * tx
        return top * (1 - ty) + bot * ty


def helix(x, y, dia, z_start, z_end, out):
    """Bore a round hole with the tool, 1 mm per turn, then a flat turn."""
    r = (dia - TOOL) / 2
    out.append(f"G0 X{x:.3f} Y{y:.3f}")
    out.append(f"G0 Z{z_start + 1:.3f}")
    if r < 0.05:
        out.append(f"G1 Z{z_end:.3f} F{F_PLUNGE}")
        return
    out.append(f"G1 X{x + r:.3f} Z{z_start:.3f} F{F_HELIX}")
    z = z_start
    while z > z_end + 1e-6:
        z = max(z - PITCH, z_end)
        out.append(f"G2 X{x + r:.3f} Y{y:.3f} I{-r:.3f} J0 Z{z:.3f}")
    out.append(f"G2 X{x + r:.3f} Y{y:.3f} I{-r:.3f} J0")
    out.append(f"G1 X{x:.3f} Y{y:.3f}")


def header(title, lines):
    g = [f"({t})" for t in [title] + lines]
    g += ["G21 G90 G17 G94 G54", "M5",
          "(Work offset at machine 0 0, so X and Y below are machine X and Y)",
          "G10 L2 P1 X0 Y0", "G53 G0 Z0",
          f"M3 S{RPM}", "G4 P3"]
    return g


def order(holes):
    """(kind, (x, y)) items, serpentine by Y rows to keep travel short."""
    rows = {}
    for h in holes:
        rows.setdefault(round(h[1][1]), []).append(h)
    out = []
    for k, y in enumerate(sorted(rows, reverse=True)):
        out += sorted(rows[y], key=lambda h: h[1][0], reverse=(k % 2 == 0))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--thickness", type=float, required=True,
                    help="measured MDF thickness, mm")
    ap.add_argument("--plane-margin", type=float, default=0.5,
                    help="planed below the lowest spot by this much")
    ap.add_argument("--head", type=float, default=4.5,
                    help="screw head height, mm")
    ap.add_argument("--replane", type=float, default=3.0,
                    help="room left for later re-planing, mm")
    a = ap.parse_args()
    T = a.thickness
    s = Surface(MAP)
    x0, x1, y0, y1 = BOARD

    # Height of the new board's top at a point, relative to the spot where
    # Z0 is set. Job B sets Z0 on the new board right over insert R.
    ref_b = s.z(*R_PIN)
    off = lambda x, y, ref: s.z(x, y) - ref
    grid = [(x0 + (x1 - x0) * i / 40, y0 + (y1 - y0) * j / 40)
            for i in range(41) for j in range(41)]
    lo = min(off(x, y, ref_b) for x, y in grid)
    hi = max(off(x, y, ref_b) for x, y in grid)
    plane_z = lo - a.plane_margin             # finished top, job B work Z
    cbore_z = plane_z - a.replane - a.head    # counterbore floor
    remove = hi - plane_z

    screws = [(x, y) for x in SCREW_X for y in SCREW_Y
              if all(math.dist((x, y), c) >= d for c, d in AVOID)]
    for x, y in screws + DOWELS + [R_PIN, R2, P1, P2]:
        if not (x1 + 20 <= x <= x0 - 20 and y1 + 20 <= y <= y0 - 20):
            sys.exit(f"hole at X{x} Y{y} is too close to the board edge")

    # ---------------- Job A: dowel holes in the old board
    ref_a = s.z(*DOWELS[0])
    A = header("Second spoilboard job A - dowel holes in the OLD board", [
        "Bit T1 W04019 1/4 in downcut, measured",
        "New board NOT on yet. Bed clear, fence and end stop can stay",
        f"Z0 with the touch plate on the old board at X{DOWELS[0][0]:g} "
        f"Y{DOWELS[0][1]:g}",
        "Two 10 mm holes 15 mm deep for the locating dowels"])
    for x, y in DOWELS:
        top = off(x, y, ref_a)
        A.append(f"(Dowel hole X{x:g} Y{y:g})")
        A.append(f"G0 Z{SAFE:.3f}")
        helix(x, y, D_DOWEL, top, top - 15.0, A)
        A.append(f"G0 Z{SAFE:.3f}")
    A += ["G53 G0 Z0", "M5", "M30"]

    # ---------------- Job B: holes through the new board
    B = header("Second spoilboard job B - holes in the NEW board", [
        "Bit T1 W04019 1/4 in downcut, measured",
        f"New board {T:g} mm, against the old fence and the 8 mm spacer",
        "Clamp it at the edges only, clamps lower than 10 mm",
        f"Z0 with the touch plate on the new board at X{R_PIN[0]:g} "
        f"Y{R_PIN[1]:g}",
        f"Screw heads end {a.replane:g} mm below the planed top",
        "Then fit the dowels, drive the screws, take the fence off, plane"])

    def through(x, y):
        return off(x, y, ref_b) - T - 1.5     # 1.5 mm into the old board

    # Insert R first: Z0 was set right here, so the depth is exact.
    # Brass is 0.5 to 1 mm below the old top: go only 0.2 past the board.
    B.append("(Insert R pin clearance - stops 0.2 mm into the old board)")
    B.append(f"G0 Z{SAFE:.3f}")
    helix(*R_PIN, D_RPIN, 0.0, -(T + 0.2), B)
    B.append(f"G0 Z{SAFE:.3f}")

    holes = order([("dowel", p) for p in DOWELS] + [("r2", R2)] + [("pin", P1), ("pin", P2)] +
                  [("screw", p) for p in screws])
    for kind, (x, y) in holes:
        top = off(x, y, ref_b)
        if kind == "screw":
            B.append(f"(Screw X{x:g} Y{y:g})")
            helix(x, y, D_CBORE, top, cbore_z, B)
            helix(x, y, D_SCREW, cbore_z, through(x, y), B)
        elif kind == "pin":
            B.append(f"(Standard sheet pin X{x:g} Y{y:g} - {PIN_DEPTH:g} mm deep after planing)")
            helix(x, y, D_DOWEL, top, plane_z - PIN_DEPTH, B)
        elif kind == "dowel":
            B.append(f"(Dowel X{x:g} Y{y:g} - through, old hole below)")
            helix(x, y, D_DOWEL, top, through(x, y), B)
        else:
            B.append(f"(R2 dowel clearance X{x:g} Y{y:g})")
            helix(x, y, D_R2, top, through(x, y), B)
        B.append(f"G0 Z{SAFE:.3f}")
    B += ["G53 G0 Z0", "M5", "M30"]

    outdir = os.path.join(TOP, "jobs", "spoilboard")
    files = {"second_board_A.nc": A, "second_board_B.nc": B}
    for name, g in files.items():
        path = os.path.join(outdir, name)
        with open(path, "w", encoding="ascii", newline="\n") as f:
            f.write("\n".join(g) + "\n")
        bad = check(path)
        if bad:
            os.remove(path)
            sys.exit(f"{name} failed the G-code check: {bad[:3]}")
        zs = [float(w[1:]) for l in g if not l.startswith("(")
              for w in l.split() if w.startswith("Z")]
        xs = [float(w[1:]) for l in g if not l.startswith("(")
              for w in l.split() if w.startswith("X") and "G10" not in l]
        ys = [float(w[1:]) for l in g if not l.startswith("(")
              for w in l.split() if w.startswith("Y") and "G10" not in l]
        print(f"{name}: X {min(xs):.1f} to {max(xs):.1f}, "
              f"Y {min(ys):.1f} to {max(ys):.1f}, Z {min(zs):.2f} to {max(zs):.2f}")
    print(f"screws: {len(screws)}, new board top varies {hi - lo:.2f} mm")
    print(f"planing: Z0 on the highest spot, remove {remove:.2f} mm "
          f"(about {math.ceil(remove * 2) / 2:.1f})")
    print(f"counterbore floor {plane_z - cbore_z:.1f} mm below the planed top; "
          f"MDF under the heads at least {T + cbore_z - hi:.1f} mm")


if __name__ == "__main__":
    main()
