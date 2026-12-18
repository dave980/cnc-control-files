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
| SG-001 | Laminated birch board (Alexandria Moulding) | 19.05 (3/4") | 508 x 537 | 20 x 21.1 | in stock | Santa trays, Board 2 (Noah), Dec 2026 | Freed by the cross-cut at work Y -374. |
| SG-002 | Plywood | 12.7 (1/2") | 1150 x 1279 | 45.3 x 50.3 | planned | Under-CNC cabinets, sheet 12.7 mm no. 2 | The second 1/2" sheet holds only 2 drawer bottoms. |
| SG-003 | Plywood | 15.9 (5/8") | 1150 x 606 | 45.3 x 23.9 | planned | Under-CNC cabinets, sheet 15.9 mm no. 1 |  |
| SG-004 | Plywood | 19.0 (3/4") | 1150 x 360 | 45.3 x 14.2 | planned | Under-CNC cabinets, sheet 19.0 mm no. 1 |  |
| SG-005 | Plywood | 19.0 (3/4") | 1150 x 1170 | 45.3 x 46.1 | planned | Under-CNC cabinets, sheet 19.0 mm no. 2 |  |
| SG-006 | Plywood | 12.0 | 880 x 1620 | 34.6 x 63.8 | in stock | added 2026-12-17 | good 2 sides |
| SG-007 | Plywood | 19 | 1220 x 1280 | 48.0 x 50.4 | in stock | added 2026-12-17 | good one side |
| SG-008 | Plywood | 19 | 1130 x 1220 | 44.5 x 48.0 | in stock | added 2026-12-17 | Good 2 Sides |

## Used

| ID | Used for | Date |
|---|---|---|

## Using a piece on the machine

- A straight edge on the fence and the rear edge on the end stop. A piece no longer than about 1185 mm is
  a single job with no tiling; a longer one tiles like a full sheet.
- Measure the thickness before writing the job; offcuts drift from nominal.
- The cut edge has 2 screw holes (1/4" with a 10 mm counterbore) about 25 mm in from it: keep parts clear of
  them, or use them again to screw the piece down.
