# CNC machine reference: limits, setup and G-code rules

> **DO NOT RUN - Z HEIGHTS NOT RESET (hold set by Dave, 2026-12-28)**
>
> The Z endstop was knocked off and refitted at a different height, so machine Z0 has moved. Every machine Z height in this repo is out by an unknown amount: `tc.nc`, the dust shoe macros, the probing macros and the 115 mm Z travel limit.
>
> **Run no CNC jobs, tool changes or dust shoe macros** until the heights have been re-measured, updated and tested. Anyone, or any Claude chat, asked to run or hand over a job must say this first. Remove this notice only once that is done.

This covers Dave's home-built CNC router, run by FluidNC with toolpaths from VCarve Pro 13.004 (V13.0). **Check everything here before writing, editing or handing over any G-code.**

Last updated 2026-12-22. Items marked *(pending)* still need confirming. **This file is the only master copy.** Other repos and Claude projects point here instead of keeping their own copy. dave980/morbic12_build has only a pointer at `cnc/MACHINE_REFERENCE.md`. Make all changes here.

**Read `docs/bit-catalogue.md` with this file.** It lists every bit, its size and speed, and which ATC pocket (tool number) it goes in for each kind of job.

---

## 1. Machine envelope

| Item | Value | Notes |
|---|---|---|
| Controller | FluidNC on a Doberman board (ESP32-S3) | Closed-loop CL57T drivers, auto-squaring Y (Y1/Y2), YL620-A VFD, RapidChange 6-pocket ATC (`M6` runs `tc.nc`). Build details are in the repo dave980/cnc-control-files. |
| Machine zero | **Rear-right corner**, Z at the top | Set by homing (`$H`). After homing, MPos reads about X −0.04, Y −0.37 (pull-off). |
| X travel | **0 to −1220 mm** | X runs negative to the left. |
| Y travel | **0 to −1200 mm** | Y runs negative toward the front. Not 1220. |
| Z travel | **0 to −115 mm** (top = Z 0) | From config.yaml. A probe aimed at Z −125 tripped the soft limit; −98 is fine. **The Z soft limit does not protect the spoilboard:** with a tool fitted, the tip reaches the board well before −115. |
| Max rates | X and Y 3000 mm/min, Z 2500 mm/min | Acceleration: X and Y 150, Z 100 mm/s². |
| Soft limits | **On** | FluidNC checks the **end point of every move before it starts**, probe moves (G38.2) included. A move past the travel gives ALARM:2 without moving. |
| Sheet direction | **Y only** | The front and back are open, so long sheets slide through in Y and hang off both ends. X has no room. |

## 2. Fixtures on the bed (machine coordinates)

| Fixture | Position | Size / notes |
|---|---|---|
| **Fence** (straight edge) | Face at **X0**, along Y | Wood, 19.25 mm high. Cut parallel to Y by `fence_skim.nc`, which cuts Y −1 to Y −1198. Sheets sit on the X-negative side of it. The old aluminium fence was 1.2 mm out over its length, which caused tiling steps. |
| **End stop** | Insert at **X −350, Y −8** | Post 12.96 mm diameter, so the **sheet's rear edge sits at Y −14.48**. Use it for tile 1 only, and **remove it before sliding the sheet**. |
| **Insert R** (threaded) | Planned at X −25, Y −287. **Hole H for this pin is drilled at X −25.8** (changed 2026-12-07 from X −25.5, which was used for all the MDF sheets). | M14 to M10 brass insert, 12.25 mm bore, 18 mm deep, set 0.5 to 1 mm below the spoilboard surface. Pin 10.05 mm, threaded, can be tightened. **Metal: never cut more than 0.3 mm into the spoilboard over or near it.** Sheet 1 tile 2 passes about 8.5 mm from its centre, held to 0.3 mm. |
| **Hole R2** (dowel) | **X −690, Y −287** | Plain bored hole: programmed 10.30, cuts about 10.08, 15 mm deep, takes a 10 mm dowel. File `spoilboard_hole_R2.nc`. Whether it has been cut yet *(pending)*. |
| **Pins P1 and P2** (second spoilboard, planned) | **X −300 and X −914, Y −287** | Blind 10 mm pin holes in the second spoilboard, drilled by job B. Used only by the cabinets **standard full-width sheet**: hole H after tile 1 at X −300 (through a cabinet bottom) goes on P1, hole H after tile 2 at X −914 goes on P2. See `docs/second-spoilboard.md`. |
| **Spoilboard** | Surface at about machine Z −96.4 to −99.8 with the current bit | **Not flat: about 3.4 mm variation**, lowest toward X −1200. Flattening isn't practical. Through-cuts use a height map instead. See section 5. |

Spoilboard height map, 2026-12-05: 4 × 3 grid at X −30 / −400 / −800 / −1200 and Y 0 / −575 / −1150, probed with the 0.5 mm plate. Stored in this repo at `data/spoilboard_heightmap.csv` (raw PRB and surface = PRB − 0.5), the only copy. The readings depend on the bit's stick-out, so use **differences** between points, not the raw numbers, once the bit has been changed. To read probe results, pause **after** each G38.2 (`jobs/spoilboard/probe_spoilboard_redo.nc`; the full grid is `probe_spoilboard_grid.nc` in the same folder); the WebUI terminal scrolls them away within seconds.

## 3. Tiling (sheets longer than the bed)

- **Pitch: 813 mm, overlap 0.** Three tiles cover 2439 mm.
- **Tile 1:** end stop in, sheet tight against the stop and the fence.
- **Hole H:** at the end of tiles 1 and 2, drill hole H through the sheet at **(pin X, Y −1100)**. That's **X −25.8** for insert R (X −25.5 before 2026-12-07), or X −690 for hole R2. H is programmed at **10.45 mm**, which cuts about **10.23 mm**, at depth **sheet + 1.5 mm**.
- **Tiles 2 and 3:** end stop out. Slide the sheet **813 mm toward the rear (+Y)**, push it tight to the fence **along its full length**, clamp the rear then the front, and put the pin through H into R or R2.
- **Order matters:** VCarve's own tiling needs a bottom-left origin, which doesn't match this setup. **Use `tools/tile_gcode.py`** (in this repo) to split a full-sheet VCarve file, made with a top-right datum, into tiles.
- **No puzzle (zigzag) joint across a tile joint.** Every puzzle joint, and any other small detail, must sit wholly inside one tile, at least 10 mm clear of sheet Y −813 and −1626. **Exception (2026-12-29): a drilled hole or countersink** is cut whole, in one tile, so it only has to stay 1.5 mm off the seam (the cabinet G-code generator assigns each hole to the tile it sits in). Move parts in VCarve if needed. `tools/heightmap_tiles.py` checks this and stops (override with `--allow-joint` only for plain corners that are known to be fine, as on the mould sheets).
- **Leave 1/4 in (6.35 mm) of stock between toolpaths.** With the 6.35 mm bit cutting outside the line, parts need at least **19.1 mm** between them, or small parts break loose and get thrown or chewed. `tools/heightmap_tiles.py` checks this too (`--allow-thin` to override).
- Watch for: the board pulled off the fence at the rear (steps that grow at each seam), and a mismatch between H and the pin (steps that stay the same size).

## 4. Work offsets and Z

- `G10 L2 P1 X0`: work X0 = fence.
- `G10 L2 P1 Y-14.48`: work Y0 = the sheet's rear edge on tile 1.
- **Z0 = top of the material**, set once on tile 1 and not reset between tiles. Height-map files: touch off on the sheet top at machine X −400, Y −575. See section 5.
- **Use the same G54 for every tile.** The pin positions the sheet, and the work offset stays the same.
- VCarve job: **XY datum top-right** (set for **each sheet**, because VCarve stores it per sheet), Z zero at the material surface.

## 5. Through-cutting on the uneven spoilboard

- A fixed depth won't cut through over the low areas, because the bed varies by about 3.4 mm.
- **Chosen fix:** `tools/heightmap_tiles.py` splits a VCarve file into tiles like `tile_gcode.py` and remaps every Z from the height map (bilinear, 10 mm steps). The final pass ends **0.5 mm into the spoilboard** everywhere; the passes are scaled between the local sheet top and that depth.
- **Z0 for these files:** touch off on the **sheet top at machine X −400, Y −575** (grid point 6) on tile 1, and keep it for all tiles. With the bit used for the map, work Z0 then sits at about machine Z −81.6 for 16 mm MDF.
- **Never cut more than about 0.3 mm into the spoilboard within about 15 mm of insert R** (brass).
- **Touch-off drift = loose bit.** The down-cut bit pulls itself out of a loose collet, so each touch-off reads higher (on 2026-12-06: −81.50, −81.26, −80.72). Check the collet is tight and mark the shank at the nut. If the bit has moved, touch off on the sheet and do not apply a map-based Z correction. Re-probe a spoilboard point (for example X −400, Y −1150, bare during tile 3) to re-anchor the map. The script holds that automatically, with 0.5 mm steps near R.
- Files: `cnc/moulds-heightmap/` (16 mm MDF).

## 6. Tools, feeds and materials

The full list of bits and the ATC pocket for each is in `docs/bit-catalogue.md`.

| Item | Value |
|---|---|
| Bit T1 | SpeTool W04004, 1/4" (6.35 mm) 2-flute **down-cut**, 1" cut length. Maximum practical depth is about 24 mm. |
| Spindle | 18000 rpm, started with `M3 S18000` then `G4 P3`. |
| MDF profiling | Feed **2500** mm/min, plunge **600** mm/min, about 2.7 to 3 mm per pass. |
| 3D touch probe (T99) | DIYO TP05C, 6 mm shank, 67 mm overall, tip 47 mm below the nut with the body against it, body 33 mm across, 2 mm ball (allow its 1 mm radius when finding edges). Hand-loaded with `M61 Q99`, never `M6`. **Never start the spindle with it fitted.** `tc.nc`, the dust shoe macros and `measuretool.nc` raise an alarm and refuse to move while T99 is loaded; an `M3` is not blocked. Uses gpio.48, plugged in instead of the touch plate. Wired and working 2026-12-24; push the tip by hand and check `Pn:P` before every use. See `docs/wiring.md`. |
| Bores and holes | 1 mm per helix turn at F1000. **Holes cut about 0.22 mm under the programmed size in MDF.** Program a 10.30 mm hole for 10.08 actual, or 10.45 for 10.23. |
| Rapids and clearance | **Z10** over the sheet. Any pin or dowel top must sit **below 10 mm** above the sheet. |
| Mould MDF | Nominal 15.9 mm; the current mould sheets measure **16.0 mm**. **Measure each sheet.** |
| Test board | 623 × 2465 × 16.25 mm. |

## 7. FluidNC messages seen

| Message | Meaning | What to do |
|---|---|---|
| **ALARM:17** | G-code error while running a job. FluidNC reads ahead, so it can stop before anything moves. | Find the bad line. It has always been a comment problem so far. `$X`, fix it, re-run. |
| **ALARM:2** | Soft limit: a move, or a probe target, is past the travel. | Check X, Y and Z against section 1. |
| **error:40 + "Check startup pins"**, `Pn:E` in status | E-stop input active. | Release the e-stop, Ctrl-X, `$H`. |
| `$C` | Check mode: runs the file without moving. | Use it to dry-run a new file. |

## 8. G-code rules (all files)

1. **Comments:** `( )` only, **on their own line**, **under 72 characters**, using **only letters, digits, spaces and `. , : / + - _`**. No brackets, `;`, `=`, apostrophes or other symbols inside a comment, and no comments at the end of G-code lines. *(Nested brackets, a `;` and a 135-character line have all caused ALARM:17.)*
2. **Plain ASCII.** No fancy minus signs or multiplication signs.
3. **Metric (G21).** The VCarve post must be the **mm** version. An inch post was used once by mistake. The post in use is **Grbl ATC (mm) (*.gcode)**, the default in VCarve Pro 13.004 (checked 2026-12-10). Don't pick **Grbl ATC (inch)**, which sits right next to it in the list.
   VCarve output includes `T1` and `M6 T1`. On this machine `M6` runs the ATC macro. Two modes (decided 2026-12-13):
   - **ATC on the bed (default):** jobs that use more than one bit keep `M6 Tn` at each tool change, with tool numbers from `docs/bit-catalogue.md`. The magazine sits at about X -1211, so the stock must stay clear of it: full 1219 mm sheets don't fit, and cabinet sheets are ripped narrower first (about 1150 mm, pending a measurement of the magazine's inner edge). After `M6`, the first move must be XY, not Z (see `docs/tool-changer.md`).
   - **ATC removed (full-width sheets):** no `M6`. One file per bit, each assuming the right bit is already in the spindle, with Z set by the touch plate. Generated tile files for this mode leave `T` and `M6` out, as before.
4. **Set a feed (F) before** the first G1, G2 or G3.
5. **G53** only on lines with G0 or G1. Fixture and spoilboard work uses G53 X/Y, so it doesn't depend on G54.
6. **Check every move against the travel**, including probe targets and helix bores: X 0 to −1220, Y 0 to −1200, Z 0 to −115.
7. **Run `tools/check_gcode.py` from this repo** (dave980/cnc-control-files, the only copy) on every job `.nc` file: `python3 <path to cnc-control-files>/tools/check_gcode.py file.nc`. It must print **OK** before the file is handed over. The pre-commit hooks in this repo and in morbic12_build run it on every staged `.nc` file once `git config core.hooksPath .githooks` has been run in that repo. The macros in `macros/` use FluidNC expressions the checker doesn't read, so they're checked by hand against rules 1 to 6.
8. **Verify split or generated files** against the source: total cut length, coverage, bounds, and no rapids below clearance.
9. **Never cut more than 0.3 mm into the spoilboard within 15 mm of insert R.** Keep rapids clear of pins and dowels.
10. **Always do a second pass over the G-code to cut run time where possible** (Dave, 2026-12-22), once it is correct and before it is handed over. Look for:
    - air cutting, repeated passes and slow G1 moves through clear air that could be rapids
    - Z lifts higher than the clearance needs, and long trips between cuts that a better cutting order would shorten
    - extra tool changes: group the work by bit where the cutting order allows
    - feeds, plunges and depths per pass below what section 6 and the bit allow, and dwells longer than needed

    Never trade safety or cut quality for time: keep the clearances, travel limits, feed limits and hold-down order in this file. Rerun the checks in rules 6 to 8 after any change, and tell Dave what was changed and roughly how much time it saves.

## 9. Mould sheets (Morbic 12)

- Both panels go **the right-hand end, as drawn in the DXF, against the stop, and the bottom edge against the fence**, cut as drawn with no mirroring.
- **Panel 1** (VCarve Sheet 1) uses **hole R2** (X −690). **Panel 2** (Sheet 2) uses **insert R** (X −25.5).
- **Both mould sheets are done.** Sheet 1 was cut with the fixed-depth files, sheet 2 with the height-map files.
- Tile files: `cnc/moulds-heightmap/` (height-map depths, 16 mm MDF; use these for sheet 2). The older fixed-depth files are in `cnc/moulds/`. Hole H is built into tiles 1 and 2.
- **Frame sheets** (VCarve job `Morbic12 frame MDF.crv`, 16 mm MDF): sheets 1 and 2 are the building-frame girders (Vivier's 2.44 m version), sheet 3 the extra hull supports, shifted 60 mm off the fence so hole H clears the parts. All three use **insert R** (X −25.5). On sheet 2 the two girder sides are moved 45 mm toward the front so their puzzle joints clear the Y −1626 tile joint, and the 8 plates are spread to 19.5 mm apart. On sheet 3 the hull supports are nudged apart (3 to 9 mm) to leave 1/4 in between toolpaths. Tile files in `cnc/frame-heightmap/`. **All three frame sheets are done (2026-12-06), cut through cleanly.**

## 10. Working in VCarve on Dave's computer

- VCarve Pro 13.004 has its own MCP connection (Lua scripting, screenshots, simulation). Use it directly; the old step of asking Dave to close the Claude dialog box first is no longer needed (2026-12-14).
