#!/usr/bin/env python3
"""Tile a VCarve full-sheet file with height-map depth compensation.

Same split as tile_gcode.py, then every cut point gets its Z remapped so
the final pass ends a set depth into the spoilboard at that spot.

Z0 is set by touching off on the sheet top at the reference point, machine
X -400 Y -575 (grid point 6) unless --ref X Y gives another spot, on tile 1,
and is kept for all tiles.
Local sheet top in work Z = surface(x,y) - surface(ref), from the probe map.
A VCarve depth z (0 to -final) becomes
    local_top + z * (sheet + into) / final
Within RZONE of insert R the final depth is held to RLIMIT into the board.

Usage:
  python3 tools/heightmap_tiles.py IN.gcode OUTPREFIX --hx -690 --sheet 16
         [--into 0.5] [--map PATH] [--label ...]

Lives in dave980/cnc-control-files, tools/, the only copy. The height map
is read from data/spoilboard_heightmap.csv in this repo unless --map is given.
Run it from the repo that holds the VCarve files, for example from
morbic12_build: python3 ../cnc-control-files/tools/heightmap_tiles.py ...
"""
import argparse, csv, math, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import tile_gcode as tg

YOFF = -14.48            # machine Y = work Y + YOFF
REF = (-400.0, -575.0)   # machine XY of the Z0 touch-off point
R_INSERT = (-25.25, -287.0)
RZONE, RLIMIT = 15.0, 0.3
STOP = (-350.0, -8.0, 6.48)
SEG = 10.0

def find_map():
    """Height map in this repo, data/spoilboard_heightmap.csv."""
    top = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(top, "data", "spoilboard_heightmap.csv")

class Surface:
    def __init__(self, path):
        pts = {}
        for r in csv.DictReader(open(path)):
            pts[(float(r["x"]), float(r["y"]))] = float(r["surface_z"])
        self.xs = sorted({k[0] for k in pts}, reverse=True)   # 0 side first
        self.ys = sorted({k[1] for k in pts}, reverse=True)
        self.p = pts
    def _bracket(self, v, axis):
        v = min(max(v, axis[-1]), axis[0])
        for i in range(len(axis) - 1):
            if axis[i] >= v >= axis[i + 1]:
                t = (axis[i] - v) / (axis[i] - axis[i + 1])
                return axis[i], axis[i + 1], t
        return axis[0], axis[1], 0.0
    def z(self, x, y):
        x0, x1, tx = self._bracket(x, self.xs)
        y0, y1, ty = self._bracket(y, self.ys)
        p = self.p
        a = p[(x0, y0)] * (1 - tx) + p[(x1, y0)] * tx
        b = p[(x0, y1)] * (1 - tx) + p[(x1, y1)] * tx
        return a * (1 - ty) + b * ty

def linearize(pieces):
    """Turn tile pieces into (p, q, feed, is_plunge) straight segments."""
    segs = []
    for kind, p, q, m, f in pieces:
        if kind == "arc":
            pts, _, _ = tg.arc_points(m, tol=0.005)
            for a, b in zip(pts, pts[1:]):
                segs.append((a, b, f, False))
        else:
            segs.append((p, q, f, kind == "plunge"))
    return segs

def joint_check(moves, pitch, ntiles, band=10.0, short=40.0):
    """Flag short cuts (puzzle teeth, corners, notches) on or within band of a joint.

    Long straight edges that simply run across a joint are fine; small
    features such as zigzag puzzle joints must lie wholly inside one tile.
    """
    out = []
    for k in range(1, ntiles):
        yb = -pitch * k
        hits = []
        for m in moves:
            if m["kind"] == "rapid" or m["b"][2] >= 0:
                continue
            a, b = m["a"], m["b"]
            if m["kind"] == "arc":
                pts, sw, r = tg.arc_points(m)
                length = abs(sw) * r
            else:
                pts = [a, b]
                length = math.hypot(b[0] - a[0], b[1] - a[1])
            ys = [p[1] for p in pts]
            if length < short and min(ys) - band <= yb <= max(ys) + band:
                hits.append((round(a[0]), round(a[1])))
        if hits:
            xs = sorted({h[0] for h in hits})
            out.append("  joint at design Y %.0f: %d short cuts, X %d to %d"
                       % (yb, len(hits), xs[0], xs[-1]))
    return out

def web_check(moves, tool=6.35, min_web=6.35):
    """Return pairs of parts whose final-pass cuts leave less than min_web
    of material between them (small parts break loose or get chewed)."""
    from shapely.geometry import LineString
    final = min(m["b"][2] for m in moves)
    chains, cur = [], []
    for m in moves:
        at_final = m["kind"] != "rapid" and abs(m["a"][2] - final) < 1e-6 and abs(m["b"][2] - final) < 1e-6
        if at_final:
            pts = tg.arc_points(m, tol=0.02)[0] if m["kind"] == "arc" else [m["a"], m["b"]]
            if not cur:
                cur = [p[:2] for p in pts]
            else:
                cur += [p[:2] for p in pts[1:]]
        elif cur:
            chains.append(cur); cur = []
    if cur:
        chains.append(cur)
    lines = [LineString(c) for c in chains if len(c) > 1]
    out = []
    for i in range(len(lines)):
        for j in range(i + 1, len(lines)):
            web = lines[i].distance(lines[j]) - tool
            if web < min_web - 0.05:
                b = lines[i].bounds
                out.append("  web %.1f mm between parts near X %.0f Y %.0f" % (web, b[0], b[1]))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("infile"); ap.add_argument("outprefix")
    ap.add_argument("--hx", type=float, required=True)
    ap.add_argument("--sheet", type=float, required=True)
    ap.add_argument("--into", type=float, default=0.5)
    ap.add_argument("--pitch", type=float, default=813.0)
    ap.add_argument("--tiles", type=int, default=3)
    ap.add_argument("--map", default=None,
                    help="height map CSV, default data/spoilboard_heightmap.csv here")
    ap.add_argument("--label", default="SHEET")
    ap.add_argument("--ref", type=float, nargs=2, default=list(REF),
                    metavar=("X", "Y"),
                    help="machine XY of the Z0 touch-off, default X-400 Y-575")
    ap.add_argument("--allow-joint", action="store_true",
                    help="tile even if small features sit on a tile joint")
    ap.add_argument("--allow-thin", action="store_true",
                    help="tile even if parts leave less than 6.35 mm between cuts")
    a = ap.parse_args()

    surf = Surface(a.map or find_map())
    ref = tuple(a.ref)
    sref = surf.z(*ref)
    moves = tg.parse(a.infile)
    final = -min(m["b"][2] for m in moves)
    feeds = [m["f"] for m in moves if m["kind"] != "rapid" and m["a"][2] > m["b"][2]]
    plunge_f = round(min(feeds), -1)
    scale = (a.sheet + a.into) / final
    bad = joint_check(moves, a.pitch, a.tiles)
    if bad and not a.allow_joint:
        sys.exit("Puzzle or detail cuts sit on a tile joint - move the parts:\n" + "\n".join(bad))
    thin = web_check(moves)
    if thin and not a.allow_thin:
        sys.exit("Parts too close: need 1/4 in (6.35 mm) of stock between cuts:\n" + "\n".join(thin))
    tiles = tg.build(moves, a.pitch, a.tiles)
    report = []

    for k, pieces in enumerate(tiles):
        shift = a.pitch * k
        def mz(x, y, z):
            mx, my = x, y + YOFF
            top = surf.z(mx, my) - sref
            zz = top + z * scale
            if math.hypot(mx - R_INSERT[0], my - R_INSERT[1]) < RZONE:
                zz = max(zz, top - a.sheet - RLIMIT)
            return zz, top
        tops = [surf.z(x, y) - sref for x in (0, -1220) for y in (0, -1200)]
        tops += [surf.z(x, y) - sref for x in surf.xs for y in surf.ys]
        clear = math.ceil(max(tops) + 10)
        out, cur = [], None
        lo_into, hi_into, stop_hit, r_hit, nmoves = 9, -9, 0, 0, 0
        for p, q, f, plunge in linearize(pieces):
            p = (p[0], p[1] + shift, p[2]); q = (q[0], q[1] + shift, q[2])
            if k == 0 and math.hypot(q[0] - STOP[0], q[1] + YOFF - STOP[1]) < STOP[2] + 3.175 + 1:
                stop_hit += 1
            if math.hypot(q[0] - R_INSERT[0], q[1] + YOFF - R_INSERT[1]) < RZONE:
                r_hit += 1
            if plunge:
                zq, top = mz(q[0], q[1], min(q[2], 0))
                if cur is None or math.hypot(cur[0] - q[0], cur[1] - q[1]) > 1e-4:
                    if cur is not None: out.append("G0 Z%s" % tg.fmt(clear))
                    out.append("G0 X%s Y%s" % (tg.fmt(q[0]), tg.fmt(q[1])))
                    out.append("G0 Z%s" % tg.fmt(top + 1))
                out.append("G1 Z%s F%.0f" % (tg.fmt(zq), plunge_f))
                cur = (q[0], q[1], q[2]); continue
            if cur is None or math.hypot(cur[0] - p[0], cur[1] - p[1]) > 1e-4 or abs(cur[2] - p[2]) > 1e-4:
                zp, top = mz(*p)
                if cur is not None and math.hypot(cur[0] - p[0], cur[1] - p[1]) < 1e-4 and cur[2] > p[2]:
                    out.append("G1 Z%s F%.0f" % (tg.fmt(zp), plunge_f))
                else:
                    if cur is not None: out.append("G0 Z%s" % tg.fmt(clear))
                    out.append("G0 X%s Y%s" % (tg.fmt(p[0]), tg.fmt(p[1])))
                    out.append("G0 Z%s" % tg.fmt(top + 1))
                    out.append("G1 Z%s F%.0f" % (tg.fmt(zp), plunge_f))
            L = math.hypot(q[0] - p[0], q[1] - p[1])
            step = SEG
            # finer steps where the line passes near insert R
            ax, ay = p[0], p[1] + YOFF; bx, by = q[0], q[1] + YOFF
            dx, dy = bx - ax, by - ay
            tt = 0.0 if L < 1e-9 else max(0.0, min(1.0, ((R_INSERT[0] - ax) * dx + (R_INSERT[1] - ay) * dy) / (L * L)))
            if math.hypot(ax + dx * tt - R_INSERT[0], ay + dy * tt - R_INSERT[1]) < RZONE + 10:
                step = 0.5
            n = max(1, int(math.ceil(L / step)))
            for i in range(1, n + 1):
                t = i / n
                x = p[0] + (q[0] - p[0]) * t; y = p[1] + (q[1] - p[1]) * t
                z = p[2] + (q[2] - p[2]) * t
                zz, top = mz(x, y, z)
                if abs(z + final) < 1e-6:
                    into = (top - a.sheet) - zz
                    lo_into, hi_into = min(lo_into, into), max(hi_into, into)
                out.append("G1 X%s Y%s Z%s F%.0f" % (tg.fmt(x), tg.fmt(y), tg.fmt(zz), round(f, -1)))
                nmoves += 1
            cur = q
        if cur is not None: out.append("G0 Z%s" % tg.fmt(clear))

        name = "%s_tile%d.nc" % (a.outprefix, k + 1)
        head = ["(%s TILE %d OF %d - HEIGHT MAP DEPTHS)" % (a.label, k + 1, a.tiles),
                "(MADE BY TOOLS/HEIGHTMAP_TILES.PY - BIT T1 1/4 IN - MM)",
                "(G54 X0 AT FENCE - Y0 SHEET REAR EDGE ON TILE 1)",
                "(Z0 SHEET TOP AT MACHINE X%s Y%s SET ON TILE 1)"
                % (tg.fmt(ref[0]).rstrip("0").rstrip("."), tg.fmt(ref[1]).rstrip("0").rstrip(".")),
                "(SHEET %.2f MM - CUTS %.1f MM INTO SPOILBOARD)" % (a.sheet, a.into),
                "(CLEARANCE Z%d)" % clear]
        if k == 0:
            head.append("(TILE 1 - END STOP IN - SHEET ON STOP AND FENCE)")
        else:
            head += ["(END STOP OUT - SLIDE SHEET %.0f MM TO REAR)" % a.pitch,
                     "(TIGHT TO FENCE - CLAMP - PIN THROUGH H)"]
        body = ["G21 G90 G17 G94 G54", "M5", "G53 G0 Z0", "M3 S18000", "G4 P3",
                "G0 Z%d" % clear]
        body += out
        if k < a.tiles - 1:
            hy = -1100.0
            top = surf.z(a.hx, hy) - sref
            h = tg.bore_h(a.hx, a.sheet + 1.5)
            h = [("G0 Z%s" % tg.fmt(top + 2)) if l == "G0 Z2.000" else
                 ("G1 Z%s F300" % tg.fmt(top)) if l == "G1 Z0.000 F300" else l for l in h]
            body += h
        body += ["G53 G0 Z0", "M5", "M30", ""]
        open(name, "w").write("\n".join(head + body))
        report.append("%s: %d cut moves, final depth into board %.3f to %.3f, "
                      "clear Z%d, near end stop %d, near insert R %d"
                      % (name, nmoves, lo_into, hi_into, clear, stop_hit, r_hit))
    print("ref surface %.3f, scale %.4f, final VCarve depth %.2f" % (sref, scale, final))
    print("\n".join(report))

if __name__ == "__main__":
    main()
