# Working rules for this repo

## Must-read files
This list is the single place that says what to read. Chat and project instructions point here, so add or remove a file here and nowhere else.
- `docs/machine-reference.md`
- `docs/bit-catalogue.md`
- `docs/bit-specs.csv`
- `docs/sheet-goods-inventory.md`

**Before writing, changing or checking any G-code, macro, config or VCarve setup, read `docs/machine-reference.md`, `docs/bit-catalogue.md` and `docs/bit-specs.csv`.** The machine reference has the machine travel, bed fixtures, tiling setup, work offsets, feeds and the G-code rules for this FluidNC machine. The bit catalogue lists every bit Dave owns, which ATC pocket each one goes in, and the tool numbers. The bit specs file has each bit model's sizes, lengths and max RPM. Check every new file against all three.

**Before laying out any CNC job, read `docs/sheet-goods-inventory.md`** (sheets, boards and offcuts on hand) and use a listed piece when the parts fit, offcuts first, before a new sheet or board. Update the list in the same piece of work when a job uses a piece or makes a new offcut (planned when the job is written, in stock once Dave confirms it is cut). The Cabinet Builder web app on the Unraid server edits the same file.

`docs/hardware-inventory.md` holds the full sheets and hardware on hand, their prices, the scrap allowance and the stock log. The Cabinet Builder web app prices every cabinet from it and takes a job's parts off it when Dave marks the export as built. Edit it only in its table format.

Key rules, in short:
- Run `tools/check_gcode.py` (in this repo, the only copy) on every job `.nc` file before handing it over. It must print OK.
- Comments use `( )` only, on their own line, under 72 characters, using only letters, digits, spaces and `. , : / + - _`. Anything else risks ALARM:17.
- Plain ASCII, metric (G21), feed set before the first G1, G53 only with G0/G1.
- Every move, including probe targets, must stay within X 0 to -1220, Y 0 to -1200, Z 0 to -115.
- `M6` runs the tool-change macro (`macros/tc.nc`). Don't add it to job files unless a tool change is intended.
- `docs/bit-catalogue.md` is the master list of bits and ATC pockets. Use its tool numbers, and don't pick a bit that isn't in it without saying so.
- `docs/machine-reference.md` is the only master copy. Other repos and Claude projects point to it, and none keeps its own copy. Make all changes here.
- Tiled sheets: no puzzle (zigzag) joint or small detail across a tile joint (813 mm pitch).
- Leave 1/4 in (6.35 mm) of stock between neighbouring toolpaths.

## Working in VCarve on Dave's computer
- VCarve Pro has its own MCP connection (Lua scripting, screenshots). Use it directly; there is no dialog box to close first.
