# Hardware and sheet stock

What is on the shelf for building cabinets, and what it cost. The Cabinet Builder web app (Inventory tab)
reads and edits this file. It uses it to price every cabinet it builds, and to check an export against the
stock and take the parts off when the job is built. Keep the tables in this format (`|`-separated, the
same columns) so the app can read them.

- **On hand** counts single items (screws, pairs of slides, sheets), not packs.
- **Pack** and **Pack price** are what you buy: price in CAD before tax for one pack. The app works out
  the cost of one item from them.
- **Reorder at**: the app lists an item to buy when on hand drops to this number (0 = never).
- **Costing** settings: shop supplies, labour, machine time and electricity, used for every cabinet's cost.
  Glue and other small supplies are not listed: the shop supplies percentage covers them.
- Offcuts and part sheets are in `docs/sheet-goods-inventory.md`, not here. This file has full sheets only.

## Costing

| Setting | Value | Notes |
|---|---|---|
| Scrap allowance | 10 % | Added to the sheet area each cabinet uses, for kerfs, edge margins and the scrap that is not kept. Each export shows its real scrap, so set this from those. |
| HST | 0 % | Ontario |
| Shop supplies | 3 % | Of the materials: glue, sandpaper, finish and other small supplies that are not priced one by one |
| Labour rate | 20 $/h | Full rate for assembly and for work at the machine (loading sheets, tool changes) |
| Labour while the machine cuts | 25 % | Of the labour rate, for the time the machine runs on its own |
| Machine power | 2.5 kW | Spindle, steppers and dust collection while cutting |
| Electricity | 0.15 $/kWh | Ontario, all in |
| Machine wear | 1 $/h | Bits, spoilboard and upkeep, per hour of cutting |
| Machine time factor | 1 | Times the G-code estimate; set it from the Job Timer real times |
| Job setup | 10 min | A job (each export, or each cabinet when priced on its own): home, check the bits in the tool changer, load the files, dry run |
| Sheet handling | 5 min | A sheet: load, square, zero, height map, unload (half for a flipped part) |
| Tool change | 1.5 min | Dust shoe off and on |
| Pause | 3 min | Offcut screws |
| Assembly per cabinet | 1 h | Carcass, back and getting it ready to install |
| Assembly per drawer | 0.25 h | Box, slides, front and pull |
| Assembly per door | 0.17 h | Hinges, plates, hanging and adjusting |
| Assembly per front | 0.25 h | Doors and drawer fronts made on their own |
| Edge hole by hand | 0.25 min | Each edge pilot drilled at assembly |

## Full sheets

| Material | Thickness | Size | On hand | Reorder at | Price | Supplier | Updated | Notes |
|---|---|---|---|---|---|---|---|---|
| Plywood | 3/4 | 4 x 8 | 0 | 0 | 74.98 | Home Depot Collingwood | 2026-12-28 | HDG sanded birch, SKU 1001860350, aisle 16 bay 016; 10% off 24 or more |
| Plywood | 5/8 | 4 x 8 | 0 | 0 | 78.00 |  |  | birch, estimate |
| Plywood | 1/2 | 4 x 8 | 0 | 0 | 52.98 | Home Depot Collingwood | 2026-12-28 | Metrie sanded birch, SKU 1001822308; 10% off 36 or more |
| Plywood | 1/4 | 4 x 8 | 0 | 0 | 36.98 | Home Depot Collingwood | 2026-12-28 | Metrie sanded birch, SKU 1001970036 (drawer bottoms) |
| Hardboard | 1/8 | 4 x 8 | 0 | 0 | 15.98 | Home Depot Collingwood | 2026-12-28 | Fibrex 3 mm standard hardboard 4 x 8, SKU 1000117636 (backs) |
| Melamine | 3/4 | 4 x 8 | 0 | 0 | 68.99 | RONA / Kent | 2026-12-14 | white, Kent 2026-12-14 |
| Melamine | 5/8 | 4 x 8 | 0 | 0 | 60.00 |  |  | estimate |
| MDF | 3/4 | 4 x 8 | 0 | 0 | 48.98 | BMR | 2026-12-14 | BMR 2026-12-14 |
| MDF | 5/8 | 4 x 8 | 0 | 0 | 45.00 | RONA / Kent |  | estimate (RONA 4x4 is $32.79) |

## Hardware

| Key | Item | On hand | Unit | Reorder at | Pack | Pack price | Supplier | Updated | Notes |
|---|---|---|---|---|---|---|---|---|---|
| confirmat | Confirmat screw, 7 x 50 mm, countersunk, hex socket (uxcell) | 0 | screws | 0 | 100 | 38.69 | Amazon.ca | 2026-12-28 | uxcell 7x50mm, pack of 100 ($0.39 each) |
| confirmat_small | Confirmat screw, 5 x 40 mm, countersunk, hex socket (uxcell), for 1/2" drawer boxes | 0 | screws | 0 | 100 | 22.09 | Amazon.ca | 2026-12-28 | uxcell 5x40mm, pack of 100 |
| slide_screw_euro | Euro screws (system screws), 6.3 x 13 mm, for 5 mm holes | 0 | screws | 0 | 100 | 10.00 | Lee Valley, Richelieu |  | estimate |
| slide_screw_box | #8 x 1/2" pan-head wood screws, drawer slides to the drawer boxes | 0 | screws | 0 | 100 | 8.00 | any hardware store |  | estimate |
| top_screw | #8 wood screw (length per list) | 0 | screws | 0 | 100 | 9.00 | any hardware store |  | estimate |
| wall_screw | Cabinet screw, #10 x 3" (washer head) | 0 | screws | 0 | 50 | 25.00 | Home Depot Canada, RONA |  | estimate |
| slide_pair | FCOUMY drawer slides, side mount, 3-fold ball bearing, full extension, soft close, 20", 100 lb (pair) | 6 | pairs | 0 | 6 | 69.99 | Amazon.ca | 2026-12-14 | Not restocked: use these up, VEVOR is the stocked slide (2027-01-01) |
| slide_pair_vevor | VEVOR drawer slides, side mount, full extension, 20", 100 lb (pair), 4605S2.500 | 10 | pairs | 0 | 10 | 88.90 | Amazon.ca | 2027-01-01 | 10 pairs, $8.89 a pair; bought 2026-12-14 |
| slide_pair_heavy | Heavy-duty drawer slides, side mount, full extension, 200 lb, 20" (pair) | 0 | pairs | 0 | 1 | 52.60 | Lee Valley, cabinetparts.com | 2026-12-14 | Lee Valley 2026-12-14, 20" pair ($44.65 each for 5 or more) |
| hinge_generic | Chibery frameless soft-close hinge, 110 deg, full overlay, clip-on plate and screws included | 50 | hinges | 0 | 50 | 90.93 | Amazon.ca | 2026-12-28 | 50-pack, $1.82 each (the 20-pack is $52.99) |
| shelf_pin | Shelf support pin, 5 mm, steel | 0 | pins | 0 | 50 | 7.20 | Lee Valley | 2026-12-14 | Lee Valley 2026-12-14 |
| pull | Pull, 5" T-bar, 3" (76 mm) centres, matte black | 0 | pulls | 0 | 30 | 26.99 | Amazon.ca | 2026-12-14 | Amazon.ca 2026-12-14, on sale (list $38.99) |
| leg | Adjustable cabinet leg, plastic, 95-137 mm (3.74" to 5.37"), with toe-kick clip | 0 | legs | 0 | 12 | 23.99 | Amazon.ca | 2026-12-14 | Amazon.ca 2026-12-14, 12 pack ($2.00 a leg) |
| edge_band | Iron-on melamine edge banding, white, 13/16" x 50 ft roll | 0 | ft | 0 | 50 | 14.39 | Kent, RONA, Home Hardware (250 ft rolls too) | 2026-12-14 | 2026-12-14, 50 ft roll |
| lazy_susan | Full-round lazy susan, 2 shelves, adjustable pole | 0 | each | 0 | 1 | 200.00 | Lee Valley, Richelieu, Home Depot, Amazon |  | estimate, Rev-A-Shelf full-round 2-shelf sets vary a lot by size |

## Movements

Every change the app makes to an on-hand count: received, built (taken off for a job) or counted.

| Date | Job | Item | Change | Notes |
|---|---|---|---|---|
| 2027-01-01 |  | Chibery frameless soft-close hinge, 110 deg, full overlay, clip-on plate and screws included | +50 | received |
| 2027-01-01 |  | Drawer slides, side mount, 3-fold ball bearing, full extension, soft close, 20", 100 lb (pair) | +6 | received |
| 2027-01-01 |  | VEVOR drawer slides, side mount, full extension, 20", 100 lb (pair), 4605S2.500 | +10 | counted: 10 |
