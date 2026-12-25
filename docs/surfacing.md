# Planing a board

`tools/surface.py` writes a job that planes a board flat anywhere on the table, not only against the fence.
**Double-click `tools/surface.cmd`** and answer the questions; Enter accepts the value in brackets. Sizes are
mm, or inches with `in` after them (`20in`). Files save in your Documents folder unless you type a full path. Or
give the values directly:

```
python tools/surface.py --length 400 --width 300 --thickness 25 --depth 1.5 -o plane.nc
```

## Planing

1. Home (`$H`). Hold the board from the sides, with every clamp and screw below the finished height. Shim it so
   it doesn't rock.
2. Fit the W05004 by hand. Don't run Measure Tool with it: the middle of the cutter is open, so it can miss the
   setter button.
3. Set X0 Y0 at the corner you chose (any of the four). Within 4 mm is close enough. If you gave the program the
   corner's machine X and Y, it sets this itself.
4. Set Z0 with the touch plate on the **highest** spot of the board. Unplug the spindle or lock it out, then turn
   the cutter by hand until an insert, not the open middle, sits over the plate.
5. Run it. It lifts to the top, goes to the start corner, and traces the outline 10 mm above Z0 with the spindle
   off, then pauses. Watch for clamps and the dust shoe. Cycle start begins cutting. If the outline runs past the
   travel, ALARM:2 stops it there, before any cutting.

## What it checks

- X 0 to -1220 and Y 0 to -1200, including the cutter's run-off. Without a corner position it prints the machine
  range the corner can sit in.
- The fence at X0, unless the finished board is higher than the fence (19.25 mm). `--fence-off` lifts that, for when the fence is taken off.
- The magazine and shoe stand: the shoe stand's right edge is at X-1150 (measured 2026-12-21), so the cutter's edge stays right of X-1145. `--atc-off` lifts that.
- Coverage: passes run off both ends of the board, but across the passes the outside passes sit just inside the edges, with the cutter's flat bottom 1 mm past each edge. Give `--corner-radius` if the inserts have one.
- The end stop near X-350 Y-8: it warns you to take it out.
- Every file goes through `check_gcode.py` and isn't written if that fails.

It's for boards. Don't use it on the spoilboard: see the insert notes in `docs/bit-catalogue.md`.

## Settings

| Option | Default | Note |
|---|---|---|
| `--tool-dia` | 31.75 | W05004. Measure it: too big a number leaves uncut strips |
| `--tool` | 10 | Hand-loaded tool number, above 6 |
| `--doc` | 0.5 | Deepest cut per level |
| `--stepover` | 0.4 | Fraction of the diameter |
| `--feed` / `--rpm` | 2000 / 15000 | SpeTool gives no speed for this cutter, so these are estimates |
| `--along` | longer side | `x` or `y` to follow the grain |
| `--corner` | front-left | Also front-right, back-left, back-right |
| `--safe-z` | 10 | Clearance above Z0 |

## Cutter hours

The job sets `M61 Q10`, so the Job Timer books the spindle time to T10 and the Cabinet Builder app adds it to the
bit with T10 in the **Tool** column of the Storage table in `docs/bit-catalogue.md` (the W05004, wherever it is kept). At the next `M6`, `tc.nc` sees a number above 6 and stops for the cutter
to be taken out by hand, rather than pushing it into a pocket.

After turning or replacing the inserts, open the W05004's slot on the app's Bits tab and press Worn out, so its hours start again (it keeps T10).

## Height check macro (the easy way)

`macros/heightcheck.nc`, run from a WebUI button with the command `$LocalFS/Run=heightcheck.nc`. It works for any
board size. **Tested in a simulator only, not yet run on the machine (2026-12-24).**

1. Home, park the bottom dust shoe, fit and plug in the 3D probe. Clamps lower than the board top.
2. Tip over one corner of the board: set X0 Y0.
3. Jog to the opposite corner, tip 5 to 10 mm above the board, and run the macro.
4. It prints the board size it worked out and pauses. If that is right, press Resume and tap the tip by hand within
   15 seconds. No tap seen, it stops: that is the check for an unplugged or broken probe.
5. It probes a grid (points up to 100 mm apart, 10 mm in from the edges), prints the high-to-low difference and where
   the high and low spots are, and parks over the highest one.
6. Swap to the cutter and set Z0 with the touch plate right there. X0 Y0 carries over.

Moves between points stop if the tip bumps something. After the first point it only goes 5 mm below the lowest spot
found so far. It does not set Z0. The settings are at the top of the file.

## Board thickness macros

**Tested in a simulator only, not yet run on the machine (2026-12-24).** Neither sets Z0. The spoilboard varies by about
3.4 mm, so both measure right beside the board.

**3D probe, one press:** `$LocalFS/Run=boardthickness.nc`. Tip over the board, 10 mm in from its left edge and 5 to
10 mm above it. Tap the tip when asked. It touches the board, moves 40 mm left, touches the spoilboard, prints the
thickness and goes back over the board at the top of Z. Keep that strip clear of clamps. Boards up to 40 mm thick.

**Clip-on touch plate, two presses:** `$LocalFS/Run=boardthickness_plate.nc`. Clip on the bit, bit 5 to 10 mm above the
board. Press, touch the plate to the bit when asked, lay it on the board, press Resume. Then put the plate on the bare
spoilboard beside the board, jog the bit 5 to 10 mm above it and press again. The plate's thickness cancels out.

## Height check with the 3D probe, as a file

**Not yet run on the machine.** Test the probe's trigger by hand with a short G38.2 before the first run.

```
python tools/surface.py --height-check --length 400 --width 300
```

1. Fit the probe. Set X0 Y0 at the corner with it, park the tip 5 to 10 mm above its highest-looking part, and run it.
   Clamps must be lower than the tip.
2. It probes a grid (100 mm spacing), prints the high-to-low difference, and parks over the highest spot. Plane at
   least that much.
3. Swap to the cutter and set Z0 with the touch plate right there. The probe can't set Z0 for the cutter, because
   the two stick out by different amounts. X0 Y0 carries over.

The file uses FluidNC expressions, which `check_gcode.py` doesn't read. Don't commit it: the pre-commit hook would
refuse it.
