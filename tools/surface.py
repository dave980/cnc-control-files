#!/usr/bin/env python3
"""Plane a board flat, anywhere on the table.

    python tools/surface.py                      asks for everything
    python tools/surface.py --length 400 --width 300 --depth 1.5 -o plane.nc
    python tools/surface.py --height-check --length 400 --width 300

Work coordinates, G54, metric. X0 Y0 is any corner of the board (--corner),
wherever the board sits. Z0 is the highest spot on its top face.

The cutter is loaded by hand and gets its own tool number (T10 for the SpeTool
W05004), so the Job Timer books the hours to it and not to an ATC bit.
See docs/surfacing.md.
"""

import argparse
import math
import os
import sys
import tempfile

from check_gcode import check       # the only copy of the G-code rules

# docs/machine-reference.md, sections 1 to 3
X_MIN, X_MAX = -1220.0, 0.0
Y_MIN, Y_MAX = -1200.0, 0.0
MAX_FEED = 3000.0
ACCEL = 150.0                       # X and Y, mm/s2
# Shoe stand's right edge measured at X-1150 (2026-12-21); the magazine sits
# further left. Keep the cutter's edge 5 mm clear of it.
ATC_X = -1145.0                     # keep the cutter's edge right of this
FENCE_H = 19.25                     # fence face is at X0
STOP_X, STOP_Y, STOP_R = -350.0, -8.0, 6.5

PROBE_TOOL = 99

# Where files go unless a full path is given
SAVE_DIR = os.path.join(os.path.expanduser("~"), "Documents")
CORNERS = ("front-left", "front-right", "back-left", "back-right")


# ---------------------------------------------------------------- geometry

def extents(a):
    """Board in work coordinates: x0, x1, y0, y1."""
    x = (0.0, a.length) if a.corner.endswith("left") else (-a.length, 0.0)
    y = (0.0, a.width) if a.corner.startswith("front") else (-a.width, 0.0)
    return x + y


def spaced(lo, hi, max_step):
    """Evenly spaced positions from lo to hi, no more than max_step apart."""
    n = max(1, math.ceil((hi - lo) / max_step - 1e-9))
    return [lo + (hi - lo) * i / n for i in range(n + 1)]


def levels(depth, doc):
    n = max(1, math.ceil(depth / doc - 1e-9))
    return [-depth * (i + 1) / n for i in range(n)]


def along_x(a):
    return a.along == "x" or (a.along == "auto" and a.length >= a.width)


def centre_span(a):
    """Where the cutter's centre goes, work coordinates: x0, x1, y0, y1.

    Passes run off both ends of the board far enough to clear it completely,
    so the plunge and the step-over happen in air. Across the passes the first
    and last lines sit just inside the board's edges, so the cutter's flat
    bottom still runs 1 mm past each edge: full coverage with the least
    overhang, which keeps a full-width board clear of the fence and the stand.
    """
    x0, x1, y0, y1 = extents(a)
    out = a.tool_dia / 2 + a.lead
    inset = edge_inset(a)
    if along_x(a):
        return x0 - out, x1 + out, y0 + inset, y1 - inset
    return x0 + inset, x1 - inset, y0 - out, y1 + out


def edge_inset(a):
    """How far the outside passes sit inside the board's edges."""
    return max(0.0, a.tool_dia / 2 - a.corner_radius - 1.0)


def zero_range(a):
    """Machine X and Y range in which the zero corner may sit."""
    x0, x1, y0, y1 = centre_span(a)
    r = a.tool_dia / 2
    fence = not a.fence_off and (a.thickness is None
                                 or a.thickness - a.depth < FENCE_H + 1)
    x_hi = X_MAX - x1 - (r if fence else 0)
    x_lo = X_MIN - x0
    if not a.atc_off:
        x_lo = max(x_lo, ATC_X - (x0 - r))
    return x_lo, x_hi, Y_MIN - y0, Y_MAX - y1


def scallop(a):
    """Ridge between passes, mm. None if material would be left uncut."""
    R = a.corner_radius
    d = a.tool_dia * a.stepover / 2 - (a.tool_dia / 2 - R)
    if d <= 0:
        return 0.0
    if d >= R:
        return None
    return R - math.sqrt(R * R - d * d)


def problem(a):
    """What is wrong with the settings, or None."""
    need = [("length", a.length), ("width", a.width)]
    if not a.height_check:
        need += [("depth", a.depth), ("cutter diameter", a.tool_dia),
                 ("depth per pass", a.doc), ("feed", a.feed),
                 ("plunge feed", a.plunge_feed), ("spindle speed", a.rpm)]
    for name, v in need:
        if v is None or not math.isfinite(v) or v <= 0:
            return f"{name} must be greater than zero"
    if a.height_check:
        if a.length <= 2 * a.inset or a.width <= 2 * a.inset:
            return "the board is too small for the probe inset"
        if a.length > X_MAX - X_MIN or a.width > Y_MAX - Y_MIN:
            return "the board is bigger than the table travel, 1220 x 1200"
        return None
    if not 0 < a.stepover <= 0.9:
        return "stepover must be above 0 and no more than 0.9"
    if a.corner_radius < 0 or 2 * a.corner_radius >= a.tool_dia:
        return "corner radius must be less than half the cutter diameter"
    if scallop(a) is None:
        return "that stepover would leave uncut strips with this corner radius"
    if a.feed > MAX_FEED:
        return f"feed is over the machine's {MAX_FEED:g} mm/min limit"
    if a.rpm > 24000:
        return "spindle speed is over 24000"
    if a.safe_z < 10:
        return "safe Z must be at least 10 mm"
    if a.lead < 1:
        return "lead must be at least 1 mm"
    if a.tool <= 6:
        return "tool number must be above 6: 1 to 6 are the ATC pockets"
    if a.thickness is not None and a.depth >= a.thickness:
        return "that removes the whole board"
    x_lo, x_hi, y_lo, y_hi = zero_range(a)
    if x_lo > x_hi or y_lo > y_hi:
        return ("the board and the cutter's run-off do not fit the table. Try "
                "the other pass direction, or take the ATC off for a wide board")
    if (a.at_x is None) != (a.at_y is None):
        return "give both machine X and Y for the corner, or neither"
    if a.at_x is not None:
        if not x_lo <= a.at_x <= x_hi:
            return (f"with that corner at machine X {a.at_x:g} the cutter would "
                    f"hit something or run out of travel. X must be between "
                    f"{x_lo:.1f} and {x_hi:.1f}")
        if not y_lo <= a.at_y <= y_hi:
            return (f"with that corner at machine Y {a.at_y:g} the cutter would "
                    f"run out of travel. Y must be between {y_lo:.1f} and {y_hi:.1f}")
    return None


def over_stop(a):
    """True if the end stop is, or could be, under the cutter."""
    x0, x1, y0, y1 = centre_span(a)
    r = a.tool_dia / 2 + STOP_R
    if a.at_x is None:
        return True
    return (a.at_x + x0 - r < STOP_X < a.at_x + x1 + r
            and a.at_y + y0 - r < STOP_Y < a.at_y + y1 + r)


# ------------------------------------------------------------ G-code output

def plane(a):
    cx0, cx1, cy0, cy1 = centre_span(a)
    ax = along_x(a)
    step = a.tool_dia * a.stepover
    rows = spaced(cy0, cy1, step) if ax else spaced(cx0, cx1, step)
    ends = (cx0, cx1) if ax else (cy0, cy1)
    zs = levels(a.depth, a.doc)
    P, R = ("X", "Y") if ax else ("Y", "X")

    g = [
        f"(Plane {a.length:g} x {a.width:g} mm, remove {a.depth:g} mm)",
        f"(T{a.tool} cutter {a.tool_dia:g} mm, loaded by hand, no M6)",
        f"({len(zs)} levels, {len(rows)} passes each along {P})",
        f"(X0 Y0 is the {a.corner} corner of the board)",
        "(Z0 is the highest spot on the board)",
        "",
        "G21 G90 G17 G94 G54",
        "M5",
        "(Tool number, so the hours go to this cutter)",
        f"M61 Q{a.tool}",
    ]
    if a.at_x is not None:
        g += ["(Corner position on the table, machine coordinates)",
              f"G10 L2 P1 X{a.at_x:.3f} Y{a.at_y:.3f}"]
    g += [
        "(Up first, then across, then down)",
        "G53 G0 Z0",
        f"G0 X{cx0:.3f} Y{cy0:.3f}",
        f"G0 Z{a.safe_z:.3f}",
        "",
        "(Outline with the spindle off: watch for clamps and fixtures)",
        f"G1 X{cx1:.3f} F{MAX_FEED:.0f}",
        f"G1 Y{cy1:.3f}",
        f"G1 X{cx0:.3f}",
        f"G1 Y{cy0:.3f}",
        "(Cycle start if the outline was clear)",
        "M0",
        "",
        f"M3 S{a.rpm:.0f}",
        "G4 P3",
    ]
    secs = 0.0
    for i, z in enumerate(zs, 1):
        g += ["", f"(Level {i} of {len(zs)}, Z{z:.3f})",
              f"G0 Z{a.safe_z:.3f}",
              f"G0 X{cx0:.3f} Y{cy0:.3f}",
              f"G1 Z{z:.3f} F{a.plunge_feed:.0f}",
              f"G1 {P}{ends[1]:.3f} F{a.feed:.0f}"]
        for k, row in enumerate(rows[1:], 1):
            g += [f"G1 {R}{row:.3f}", f"G1 {P}{ends[(k + 1) % 2]:.3f}"]
        v = a.feed / 60
        ramp = v / ACCEL            # time lost speeding up and slowing down
        for d, n in ((ends[1] - ends[0], len(rows)),
                     ((rows[-1] - rows[0]) / (len(rows) - 1), len(rows) - 1)):
            secs += n * (d / v + ramp if d > v * ramp else 2 * math.sqrt(d / ACCEL))
        secs += 5
    g += ["", "G53 G0 Z0", "M5", "M30"]
    return g, dict(rows=len(rows), levels=len(zs), minutes=secs / 60,
                   span=(cx0, cx1, cy0, cy1))


def height_check(a):
    """Probe a grid over the blank and finish above its highest spot."""
    x0, x1, y0, y1 = extents(a)
    xs = spaced(x0 + a.inset, x1 - a.inset, a.grid)
    ys = spaced(y0 + a.inset, y1 - a.inset, a.grid)
    pts = [(x, y) for j, y in enumerate(ys) for x in (xs if j % 2 == 0 else xs[::-1])]
    g = [
        f"(Height check, {a.length:g} x {a.width:g} mm, {len(pts)} points)",
        "(3D probe in the spindle, tip 5 to 10 mm above the high side)",
        f"(X0 Y0 is the {a.corner} corner of the board)",
        "(The spindle must stay off)",
        "G21 G90 G17 G94 G54",
        "M5",
        f"M61 Q{PROBE_TOOL}",
        "(Travel between points at the height the tip is at now)",
        "#<hc_top> = #<_abs_z>",
        "#<hc_hi> = -999",
        "#<hc_lo> = 999",
        f"#<hc_x> = {pts[0][0]:.3f}",
        f"#<hc_y> = {pts[0][1]:.3f}",
    ]
    for i, (x, y) in enumerate(pts, 1):
        o = 1000 + i * 10
        g += ["", f"(Point {i} of {len(pts)})",
              f"G0 X{x:.3f} Y{y:.3f}",
              "G91",
              f"G38.2 Z-{a.reach:.3f} F150",
              "G90",
              f"o{o} if [#5063 GT #<hc_hi>]",
              "    #<hc_hi> = #5063",
              f"    #<hc_x> = {x:.3f}",
              f"    #<hc_y> = {y:.3f}",
              f"o{o} endif",
              f"o{o + 1} if [#5063 LT #<hc_lo>]",
              "    #<hc_lo> = #5063",
              f"o{o + 1} endif",
              "G53 G0 Z[#<hc_top>]"]
    g += ["", "G53 G0 Z0",
          "(Park over the highest spot, ready for the cutter and touch plate)",
          "G0 X[#<hc_x>] Y[#<hc_y>]",
          "#<hc_range> = [#<hc_hi> - #<hc_lo>]",
          "(print, High to low %.2f#<hc_range> mm. Remove at least that much.)",
          "(print, Parked over the highest spot. Set Z0 here with the cutter.)",
          "M30"]
    return g, len(pts)


def write_plane(path, lines):
    """Write the file only if check_gcode.py passes it."""
    folder = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(suffix=".nc", dir=folder)
    try:
        with os.fdopen(fd, "w", encoding="ascii", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
        bad = check(tmp)
        if bad:
            sys.exit("not written, the G-code check failed:\n" +
                     "\n".join(f"  line {n}: {m}" for n, m in bad))
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


# ------------------------------------------------------------------ prompts

def mm(text):
    """A length in mm, or inches with a trailing in or double quote."""
    t = text.strip().lower()
    for unit in ("inches", "inch", "in", '"'):
        if t.endswith(unit):
            return float(t[:-len(unit)]) * 25.4
    return float(t[:-2] if t.endswith("mm") else t)


def ask(label, default=None, skip=False, convert=mm):
    shown = f" [{default:g}]" if isinstance(default, (int, float)) else \
            f" [{default}]" if default else " [skip]" if skip else ""
    while True:
        try:
            raw = input(f"  {label}{shown}: ").strip()
        except EOFError:
            sys.exit("\nno answer, nothing written")
        if not raw and (default is not None or skip):
            return default
        try:
            return convert(raw)
        except ValueError:
            print("      not understood, try again")


def pick(options):
    """Accept a number from 1, or the start of a name."""
    def convert(raw):
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return options[int(raw) - 1]
        hit = [o for o in options if raw and o.startswith(raw.lower())]
        if len(hit) == 1:
            return hit[0]
        raise ValueError(raw)
    return convert


def yes(raw):
    if raw.lower() in ("y", "yes", "n", "no"):
        return raw.lower().startswith("y")
    raise ValueError(raw)


def interactive(a):
    print("Plane a board. Enter accepts the value in brackets.")
    print('Sizes are mm, or add in for inches, e.g. 20in.\n')
    job = ask("1 plane, 2 height check with the 3D probe",
              "2" if a.height_check else "1", convert=pick(("1", "2")))
    a.height_check = job == "2"
    while True:
        print("\n Board:")
        a.length = ask("size along X, left to right", a.length)
        a.width = ask("size along Y, front to back", a.width)
        a.corner = ask("X0 Y0 corner: 1 front-left, 2 front-right, "
                       "3 back-left, 4 back-right", a.corner, convert=pick(CORNERS))
        if not a.height_check:
            a.thickness = ask("thickness", a.thickness)
            a.depth = ask("depth to remove", a.depth)
            print("\n Where that corner is on the table, machine X and Y.")
            print(" Skip this if you set X0 Y0 on the machine.")
            a.at_x = ask("machine X", a.at_x, skip=True)
            a.at_y = ask("machine Y", a.at_y, skip=True) if a.at_x is not None else None
            print("\n Cutting:")
            a.tool_dia = ask("cutter diameter", a.tool_dia)
            a.along = ask("passes along x, y or auto", a.along,
                          convert=pick(("x", "y", "auto")))
            a.doc = ask("deepest cut per level", a.doc)
            a.feed = ask("feed mm/min", a.feed)
            a.rpm = ask("spindle rpm", a.rpm, convert=float)
            a.atc_off = ask("is the ATC off the table, y or n",
                            "y" if a.atc_off else "n", convert=yes) in (True, "y")
            a.fence_off = ask("is the fence off the table, y or n",
                              "y" if a.fence_off else "n", convert=yes) in (True, "y")
        bad = problem(a)
        if not bad:
            return
        print(f"\n  Problem: {bad}.\n  Try again.")


def main():
    p = argparse.ArgumentParser(description="Plane a board flat, anywhere on the table")
    p.add_argument("--length", type=mm, help="board size along X")
    p.add_argument("--width", type=mm, help="board size along Y")
    p.add_argument("--thickness", type=mm, help="board thickness, for the fence check")
    p.add_argument("--depth", type=mm, help="total depth to remove")
    p.add_argument("--corner", choices=CORNERS, default="front-left",
                   help="board corner used as X0 Y0 (default front-left)")
    p.add_argument("--at-x", type=float, help="machine X of that corner")
    p.add_argument("--at-y", type=float, help="machine Y of that corner")
    p.add_argument("--along", choices=("x", "y", "auto"), default="auto",
                   help="pass direction (default: the longer side)")
    p.add_argument("--tool", type=int, default=10, help="tool number (default 10, W05004)")
    p.add_argument("--tool-dia", type=mm, default=31.75, help="cutter diameter (default 31.75)")
    p.add_argument("--corner-radius", type=mm, default=0.0, help="insert corner radius")
    p.add_argument("--stepover", type=float, default=0.4, help="fraction of diameter (default 0.4)")
    p.add_argument("--doc", type=mm, default=0.5, help="deepest cut per level (default 0.5)")
    p.add_argument("--feed", type=float, default=2000.0, help="mm/min (default 2000)")
    p.add_argument("--plunge-feed", type=float, default=300.0, help="mm/min (default 300)")
    p.add_argument("--rpm", type=float, default=15000, help="default 15000")
    p.add_argument("--safe-z", type=mm, default=10.0, help="clearance above Z0 (default 10)")
    p.add_argument("--lead", type=mm, default=5.0, help="extra run-off past each end (default 5)")
    p.add_argument("--atc-off", action="store_true", help="tool changer and shoe stand removed")
    p.add_argument("--fence-off", action="store_true", help="fence removed, so the cutter may pass X0")
    p.add_argument("--height-check", action="store_true", help="write a 3D probe grid instead")
    p.add_argument("--grid", type=mm, default=100.0, help="probe spacing (default 100)")
    p.add_argument("--inset", type=mm, default=10.0, help="probe distance in from the edges")
    p.add_argument("--reach", type=mm, default=20.0, help="furthest the probe goes down")
    p.add_argument("--ask", action="store_true", help="ask for the values")
    p.add_argument("-o", "--out", help="file to write")
    a = p.parse_args()

    asking = a.ask or (a.length is None and a.width is None and a.depth is None)
    if asking:
        interactive(a)
    bad = problem(a)
    if bad:
        sys.exit(bad)
    kind = "height_check" if a.height_check else "plane"
    if not a.out:
        a.out = f"{kind}_{a.length:.0f}x{a.width:.0f}.nc"
        if asking:
            print(f"\n Saves in {SAVE_DIR}")
            a.out = ask("file name", a.out, convert=str)
        # A bare name goes in SAVE_DIR; a full path is used as typed
        if os.path.isdir(SAVE_DIR):
            a.out = os.path.join(SAVE_DIR, a.out)

    if a.height_check:
        g, n = height_check(a)
        with open(a.out, "w", encoding="ascii", newline="\n") as f:
            f.write("\n".join(g) + "\n")
        print(f"\nWrote {a.out}: {n} points.\n"
              "Set X0 Y0 at the corner with the probe tip, then park the tip 5 to\n"
              "10 mm above the highest part of the board and run it. Clamps must be lower than the tip.")
        return

    g, s = plane(a)
    write_plane(a.out, g)
    x_lo, x_hi, y_lo, y_hi = zero_range(a)
    ridge = scallop(a)
    print(f"\nWrote {a.out}, G-code check OK")
    print(f"  {s['levels']} levels of {a.depth / s['levels']:.2f} mm, "
          f"{s['rows']} passes each, about {math.ceil(s['minutes'])} min")
    if ridge:
        print(f"  ridge between passes about {ridge:.3f} mm")
    if a.at_x is None:
        print(f"  The {a.corner} corner can sit anywhere from\n"
              f"    machine X {x_lo:.1f} to {x_hi:.1f}\n"
              f"    machine Y {y_lo:.1f} to {y_hi:.1f}")
    if a.fence_off:
        print("  Fence treated as removed: take it off before running this.")
    elif a.thickness is None:
        print("  No thickness given, so the fence is treated as in the way.")
    if over_stop(a):
        print("  Take the end stop out if the cutter passes near X-350 Y-8.")
    print("  Set Z0 with the touch plate on the highest spot, after fitting the cutter.")


if __name__ == "__main__":
    main()
