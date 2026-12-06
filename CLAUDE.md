# Working rules for this repo

**Before writing, changing or checking any G-code, macro or config, read `docs/machine-reference.md`.** It has the machine travel, bed fixtures, tiling setup, work offsets, feeds and the G-code rules for this FluidNC machine. Check every new file against it.

Key rules, in short:
- Comments use `( )` only, on their own line, under 72 characters, using only letters, digits, spaces and `. , : / + - _`. Anything else risks ALARM:17.
- Plain ASCII, metric (G21), feed set before the first G1, G53 only with G0/G1.
- Every move, including probe targets, must stay within X 0 to -1220, Y 0 to -1200, Z 0 to -115.
- `M6` runs the tool-change macro (`macros/tc.nc`). Don't add it to job files unless a tool change is intended.
- The same reference is kept in dave980/morbic12_build (`cnc/MACHINE_REFERENCE.md`) and the Wooden Boats project doc "Workshop/CNC machine reference". Keep all three the same.
- Tiled sheets: no puzzle (zigzag) joint or small detail across a tile joint (813 mm pitch).
- Leave 1/4 in (6.35 mm) of stock between neighbouring toolpaths.

## Working in VCarve on Dave's computer
- Before starting any VCarve work, tell Dave to close the Claude dialog box (it blocks the Toolpaths panel). At the very least, put a short note on screen and wait 5 seconds for him to close it before starting.
