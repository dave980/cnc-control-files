#!/usr/bin/env python3
"""Split a full-sheet VCarve G-code file into tiles for the stop-and-pin setup.

The VCarve job must use the TOP-RIGHT datum: X0 at the fence edge, Y0 at the
sheet end that goes against the end stop, everything negative.
Tile k covers design Y from -pitch*k down to -pitch*(k+1). After sliding the
sheet k*pitch toward the rear, that strip sits at work Y 0 to -pitch, so tile k
is written with Y shifted by +pitch*k. Work offset G54: X0 = fence,
Y0 = sheet rear edge on tile 1.

Usage:
  python3 tools/tile_gcode.py IN.gcode OUTPREFIX --hx -690 [--pitch 813]

Lives in dave980/cnc-control-files, tools/, the only copy. From another
repo run it as python3 ../cnc-control-files/tools/tile_gcode.py ...
         [--tiles 3] [--sheet 15.9] [--clear 10]
Writes OUTPREFIX_tile1.nc ... and checks each file.
"""
import argparse, math, re, sys

WORD = re.compile(r"([A-Z])\s*([-+]?\d*\.?\d+)")

def parse(path):
    """Return list of moves: dict(kind, a, b, center, cw, f) in mm."""
    scale = 1.0
    mode = 0
    pos = [0.0, 0.0, 10.0]
    feed = None
    moves = []
    for raw in open(path):
        line = re.sub(r"\(.*?\)", "", raw).split(";")[0].strip().upper()
        if not line:
            continue
        words = WORD.findall(line)
        g = [float(v) for k, v in words if k == "G"]
        if 20 in g: scale = 25.4
        if 21 in g: scale = 1.0
        for c in (0, 1, 2, 3):
            if c in g: mode = c
        w = {k: float(v) for k, v in words if k in "XYZIJF"}
        if "F" in w: feed = w["F"] * scale
        if not any(k in w for k in "XYZ"):
            continue
        new = [w.get("X", pos[0] / scale) * scale if "X" in w else pos[0],
               w.get("Y", pos[1] / scale) * scale if "Y" in w else pos[1],
               w.get("Z", pos[2] / scale) * scale if "Z" in w else pos[2]]
        if mode in (2, 3):
            if abs(new[2] - pos[2]) > 1e-6:
                sys.exit("helical arc not supported")
            c = (pos[0] + w.get("I", 0) * scale, pos[1] + w.get("J", 0) * scale)
            moves.append(dict(kind="arc", a=tuple(pos), b=tuple(new), c=c,
                              cw=(mode == 2), f=feed))
        else:
            moves.append(dict(kind="rapid" if mode == 0 else "line",
                              a=tuple(pos), b=tuple(new), f=feed))
        pos = new
    return moves

def arc_points(m, tol=0.005):
    a, b, (cx, cy) = m["a"], m["b"], m["c"]
    r = math.hypot(a[0] - cx, a[1] - cy)
    t0 = math.atan2(a[1] - cy, a[0] - cx)
    t1 = math.atan2(b[1] - cy, b[0] - cx)
    if m["cw"]:
        sweep = t0 - t1
        if sweep <= 1e-9: sweep += 2 * math.pi
        sweep = -sweep
    else:
        sweep = t1 - t0
        if sweep <= 1e-9: sweep += 2 * math.pi
    step = 2 * math.acos(max(-1, 1 - tol / r)) if r > tol else math.pi / 4
    n = max(2, int(math.ceil(abs(sweep) / step)))
    pts = [(cx + r * math.cos(t0 + sweep * i / n),
            cy + r * math.sin(t0 + sweep * i / n), a[2]) for i in range(n + 1)]
    pts[-1] = b
    return pts, sweep, r

def arc_y_range(m):
    pts, _, _ = arc_points(m, tol=0.001)
    ys = [p[1] for p in pts]
    return min(ys), max(ys)

def tile_of(y, pitch, ntiles):
    k = int(math.floor(-y / pitch)) if y < 0 else 0
    return min(max(k, 0), ntiles - 1)

def split_line(a, b, pitch, ntiles):
    """Split segment a->b at tile boundaries; yield (k, p, q)."""
    ts = [0.0, 1.0]
    for k in range(1, ntiles):
        yb = -pitch * k
        if (a[1] - yb) * (b[1] - yb) < 0:
            ts.append((yb - a[1]) / (b[1] - a[1]))
    ts.sort()
    for t0, t1 in zip(ts, ts[1:]):
        if t1 - t0 < 1e-12: continue
        p = tuple(a[i] + (b[i] - a[i]) * t0 for i in range(3))
        q = tuple(a[i] + (b[i] - a[i]) * t1 for i in range(3))
        mid = (p[1] + q[1]) / 2
        yield tile_of(mid, pitch, ntiles), p, q

def build(moves, pitch, ntiles):
    """Return per tile a list of pieces: (kind, p, q, extra, feed)."""
    tiles = [[] for _ in range(ntiles)]
    for m in moves:
        if m["kind"] == "rapid":
            continue
        a, b = m["a"], m["b"]
        if a[2] > 0 and b[2] > 0:
            continue                      # feed move in the air
        if m["kind"] == "arc":
            lo, hi = arc_y_range(m)
            klo, khi = tile_of(lo + 1e-9, pitch, ntiles), tile_of(hi - 1e-9, pitch, ntiles)
            if klo == khi:
                tiles[klo].append(("arc", a, b, m, m["f"]))
                continue
            pts, _, _ = arc_points(m)
            for p0, p1 in zip(pts, pts[1:]):
                for k, p, q in split_line(p0, p1, pitch, ntiles):
                    tiles[k].append(("line", p, q, None, m["f"]))
            continue
        if abs(a[0] - b[0]) < 1e-9 and abs(a[1] - b[1]) < 1e-9:
            k = tile_of(a[1] if a[1] < 0 else -1e-9, pitch, ntiles)
            if b[2] < 0 or a[2] < 0:
                tiles[k].append(("plunge", a, b, None, m["f"]))
            continue
        for k, p, q in split_line(a, b, pitch, ntiles):
            tiles[k].append(("line", p, q, None, m["f"]))
    return tiles

def fmt(v):
    s = "%.3f" % v
    return "0.000" if s == "-0.000" else s

def emit(pieces, shift, clear, plunge_f):
    out = []
    cur = None                           # (x, y, z) or None when retracted
    def same(p, q, tol=1e-4):
        return q is not None and all(abs(p[i] - q[i]) < tol for i in range(3))
    for kind, p, q, m, f in pieces:
        p = (p[0], p[1] + shift, p[2]); q = (q[0], q[1] + shift, q[2])
        if kind == "plunge":
            if cur is None or abs(cur[0] - p[0]) > 1e-4 or abs(cur[1] - p[1]) > 1e-4:
                if cur is not None: out.append("G0 Z%s" % fmt(clear))
                out.append("G0 X%s Y%s" % (fmt(p[0]), fmt(p[1])))
                out.append("G0 Z1.000")
            out.append("G1 Z%s F%.0f" % (fmt(min(q[2], 0)), round(plunge_f, -1)))
            cur = (p[0], p[1], min(q[2], 0))
            continue
        if not same(p, cur):
            if cur is not None and abs(cur[0] - p[0]) < 1e-4 and abs(cur[1] - p[1]) < 1e-4 and cur[2] > p[2]:
                out.append("G1 Z%s F%.0f" % (fmt(p[2]), round(plunge_f, -1)))
            else:
                if cur is not None: out.append("G0 Z%s" % fmt(clear))
                out.append("G0 X%s Y%s" % (fmt(p[0]), fmt(p[1])))
                out.append("G0 Z1.000")
                out.append("G1 Z%s F%.0f" % (fmt(p[2]), round(plunge_f, -1)))
        if kind == "arc":
            cx, cy = m["c"][0], m["c"][1] + shift
            out.append("%s X%s Y%s I%s J%s F%.0f" % ("G2" if m["cw"] else "G3",
                       fmt(q[0]), fmt(q[1]), fmt(cx - p[0]), fmt(cy - p[1]), round(f, -1)))
        else:
            out.append("G1 X%s Y%s Z%s F%.0f" % (fmt(q[0]), fmt(q[1]), fmt(q[2]), round(f, -1)))
        cur = q
    if cur is not None: out.append("G0 Z%s" % fmt(clear))
    return out

def bore_h(hx, depth, prog_dia=10.45):
    r = round((prog_dia - 6.35) / 2, 3)
    o = ["(HOLE H AT MACHINE X%.1f Y-1100 FOR THE NEXT SLIDE)" % hx,
         "G53 G0 Z0", "G53 G0 X%.3f Y-1100.000" % hx, "G0 Z2.000",
         "G1 Z0.000 F300", "G91", "G1 X%.3f F300" % r]
    left = depth
    while left > 1e-6:
        s = min(1.0, left); left -= s
        o.append("G2 X0 Y0 I%.3f J0 Z%.3f F1000" % (-r, -s))
    o += ["G2 X0 Y0 I%.3f J0 F1000" % -r, "G1 X%.3f F1000" % -r, "G90",
          "G0 Z5.000", "G53 G0 Z0"]
    return o

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("infile"); ap.add_argument("outprefix")
    ap.add_argument("--hx", type=float, required=True)
    ap.add_argument("--pitch", type=float, default=813.0)
    ap.add_argument("--tiles", type=int, default=3)
    ap.add_argument("--sheet", type=float, default=15.9)
    ap.add_argument("--clear", type=float, default=10.0)
    ap.add_argument("--label", default="SHEET")
    a = ap.parse_args()
    moves = parse(a.infile)
    feeds = [m["f"] for m in moves if m["kind"] != "rapid" and m["a"][2] > m["b"][2]]
    plunge_f = min(feeds) if feeds else 600
    tiles = build(moves, a.pitch, a.tiles)
    names = []
    for k, pieces in enumerate(tiles):
        name = "%s_tile%d.nc" % (a.outprefix, k + 1)
        head = ["(%s TILE %d OF %d)" % (a.label, k + 1, a.tiles),
                "(SPLIT FROM VCARVE OUTPUT BY TOOLS/TILE_GCODE.PY)",
                "(BIT T1 1/4 IN END MILL - MM UNITS)",
                "(G54 X0 AT FENCE - Y0 SHEET REAR EDGE ON TILE 1)",
                "(Z0 TOP OF SHEET - CLEARANCE %.0f MM)" % a.clear]
        if k == 0:
            head.append("(TILE 1 - END STOP IN - SHEET ON STOP AND FENCE)")
        else:
            head += ["(END STOP OUT - SLIDE SHEET %.0f MM TO REAR)" % a.pitch,
                     "(TIGHT TO FENCE - CLAMP - PIN THROUGH H)"]
        body = ["G21 G90 G17 G94 G54", "M5", "G53 G0 Z0", "M3 S18000", "G4 P3",
                "G0 Z%s" % fmt(a.clear)]
        body += emit(pieces, a.pitch * k, a.clear, plunge_f)
        if k < a.tiles - 1:
            body += bore_h(a.hx, a.sheet + 1.5)
        body += ["G53 G0 Z0", "M5", "M30", ""]
        open(name, "w").write("\n".join(head + body))
        names.append(name)
    print("\n".join(names))

if __name__ == "__main__":
    main()
