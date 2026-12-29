# Second spoilboard (planned, December 2026)

A 3/4 in MDF board screwed and doweled on top of the old spoilboard, then planed flat. It lifts off for bowls
and other tall work. **Not fitted yet.** When it is, update `docs/machine-reference.md` (spoilboard height,
fence height, pin lengths, height map no longer needed for through-cuts) and `FENCE_H` in `tools/surface.py`.

## Size and place

- Board **1140 (X) x 1155 (Y) mm** (44 7/8 x 45 1/2 in), at machine **X0 to X-1140, Y-22.4 to Y-1177.4**.
- X: the shoe stand's right edge is at X-1150, so the board stops 10 mm short. The magazine, tool setter and
  shoe stand stay on the old board.
- Y: planing passes run 21 mm off both ends, and Y travel is 1200, so 1158 is the most that planes to the
  edges.
- The end stop (X-350 Y-8) stays in the old board, just behind the new one, with a post about 19 mm longer.

## Steps

1. **Job A** (`jobs/spoilboard/second_board_A.nc`), new board not on yet: two 10 mm dowel holes, 15 mm deep,
   in the old board at X-50 and X-1100, both at Y-615. T1 W04019. Z0 with the touch plate on the old board at
   X-50 Y-615.
2. **Lay the new board on:** a factory edge against the old fence (X0) and the back edge against an 8 mm spacer
   (a 5/16 in drill shank) held to the end stop post. That puts the back edge at Y-22.4. Clamp it at the edges,
   clamps lower than 10 mm.
3. **Job B** (`jobs/spoilboard/second_board_B.nc`): the dowel holes through, clearance holes for the insert R
   pin (12 mm) and the R2 dowel, the two **standard-sheet pin holes P1 (X-300 Y-287) and P2 (X-914 Y-287)**
   (10.30 programmed, 12 mm deep after planing, for a 10 mm pin), and 16 screw holes with 12 mm counterbores. T1. Z0 with the touch plate on the
   new board at X-25.8 Y-287, over insert R. The R hole stops 0.2 mm into the old board (brass 0.5 to 1 mm
   down); the others go 1.5 mm in.
4. Tap in the two **locating dowels** (10 mm x 25 mm: 15 mm in the old board, top about 5 mm below the planed
   surface). Drill pilots into the old board through the screw holes, by hand, and drive the screws. Stop if a
   pilot hits metal: an old screw.
5. **Take the fence off** and plane: `python tools/surface.py --length 1140 --width 1155 --thickness 19.05
   --depth 4 --along y --fence-off --corner front-right --at-x 0 --at-y -1177.4` (about 3.7 mm comes off; Z0 on
   the highest spot, near X-30 Y-575).
6. **New fence:** maple, 51 wide x 35 tall, on the old board just right of X0. Skim it with `fence_skim.nc`.

## The jobs

`tools/second_spoilboard.py --thickness <measured>` writes both files. Measure the MDF first; the files in
the repo are for 19.05 mm. The new board follows the old board's shape until it is planed, so each hole's
start and depth come from `data/spoilboard_heightmap.csv`, relative to the Z0 spot. The counterbores end
7.5 mm below the planed top: 3 mm for later re-planing plus a 4.5 mm head. Both files pass `check_gcode.py`.
Run times: job A about 1 min, job B about 8.5 min.

## Standard sheet pins (added 2026-12-29)

The cabinets repo's standard full-width sheet (4 base sides with their back edges on the factory edges, and
2 bottoms) fills the sheet, so hole H can't land in waste at X-25.8 or X-690. Instead hole H after tile 1 is
drilled at **X-300 Y-1100**, through one of the bottoms, and the sheet goes on pin **P1**; after tile 2 it is
drilled at **X-914 Y-1100**, through the other bottom, and the sheet goes on pin **P2**. The G-code says which
pin at the top of each tile 2 and tile 3 file. Ordinary jobs still use insert R (X-25.8).

**Full-width sheets (Dave, 2026-12-29):** the magazine, tool setter and shoe stand all come off for these jobs. A
full-width sheet is 1219 mm and this board stops at X-1140, so the last 79 mm needs a removable **filler strip**:
3/4 in MDF from the same sheet as the board, 79 (X) x 1155 (Y) mm, at X-1140 to X-1219. The sheet is cut right
through over it, so without the strip those cuts are unsupported.

- Fit the strip before planing, with the three fixtures off, and plane board and strip together so they are flush:
  the step 5 command with `--length 1219` and `--atc-off`.
- Screw it down with the heads at least 7.5 mm below the planed top, clear of the magazine, setter and stand
  mounting holes. Mark which end is the rear: it only sits flush in the spot where it was planed.
- After the fixtures go back on, check the magazine pocket, tool setter and shoe stand positions before the first
  `M6` or shoe macro.
