# Sheet goods inventory

Sheets, boards and offcuts on hand for CNC jobs: full sheets bought ahead, and pieces left over from
earlier jobs, kept to use again. **Check this list before laying out any CNC job** (signs, trays,
cabinets, jigs) and put parts on a listed piece when they fit, offcuts first, before buying a new sheet.
When a job uses a piece, or makes a new offcut, update this list.

This file is the master list. The Cabinet Builder web app (Sheet goods tab) reads and edits it; keep the
table format as it is (one row per offcut, `|`-separated, the same columns) so the app can read it.

Every job ends with a straight offcut line (scribed 2 mm deep first, 4 screw holes, pause for the screws,
cut through last), so leftovers come off as clean rectangles. The cabinet export lists the offcuts each job
makes in `summary.txt` and `offcuts.csv`.

Sizes are width x length in mm (inches). Thickness is nominal unless it says measured.
Status: **in stock** = on the shelf; **planned** = the job that makes it is written but not yet
confirmed as cut; **used** = gone.

## On hand and planned

| ID | Material | Thickness | Size mm | Size in | Status | From | Notes |
|---|---|---|---|---|---|---|---|
| SG-006 | Plywood | 12.0 | 880 x 1620 | 34.6 x 63.8 | in stock | added 2026-12-17 | good 2 sides |
| SG-007 | Plywood | 19 | 1220 x 1280 | 48.0 x 50.4 | in stock | added 2026-12-17 | good one side |
| SG-008 | Plywood | 19 | 1130 x 1220 | 44.5 x 48.0 | in stock | added 2026-12-17 | Good 2 Sides |
| SG-009 | Plywood | 3.2 | 1150 x 1628 | 45.3 x 64.1 | planned | base 2026-12-28 2325, sheet_3.2mm_1 | offcut line at Y -809 on tile 1 |
| SG-010 | Plywood | 6.4 | 1150 x 1853 | 45.3 x 73.0 | planned | base 2026-12-28 2325, sheet_6.4mm_1 | offcut line at Y -584 on tile 1 |
| SG-011 | Plywood | 12.7 | 1150 x 1840 | 45.3 x 72.4 | planned | base 2026-12-28 2325, sheet_12.7mm_1 | offcut line at Y -597 on tile 1 |
| SG-012 | Plywood | 19.0 | 1150 x 1205 | 45.3 x 47.4 | planned | base 2026-12-28 2325, sheet_19.0mm_2 | offcut line at Y -1232 on tile 2 |

## Used

| ID | Used for | Date |
|---|---|---|
| SG-001 | noah christmas tray (Laminated birch board (Alexandria Moulding), 19.05 (3/4"), 508 x 537 mm) | 2026-12-23 |

## Using a piece on the machine

- A straight edge on the fence and the rear edge on the end stop. A piece no longer than about 1185 mm is
  a single job with no tiling; a longer one tiles like a full sheet.
- Measure the thickness before writing the job; offcuts drift from nominal.
- The cut edge has 2 screw holes (1/4" with a 10 mm counterbore) about 25 mm in from it: keep parts clear of
  them, or use them again to screw the piece down.
