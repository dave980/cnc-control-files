# Bit catalogue and ATC loadouts

Read this with `docs/machine-reference.md` before writing, changing or checking any G-code, macro or VCarve setup. It is the master list of the bits Dave owns and which ATC pocket (tool number) each goes in.

**This file is the one place to update** where each bit is (ATC, racks and the bit tray), its hours, retired
bits and the T4 to T6 loadouts. Each bit model's specs (sizes, flutes, cut and overall lengths, angle,
coating, max RPM, uses and product link) are in `docs/bit-specs.csv`, one row per model, keyed by the same
bit name used here. "RPM estimated" = yes means the maker publishes no speed. **Life (h)** is the spindle-on hours a bit is
expected to last; the app colours each bit by its Hours against it (green under 75 %, yellow 75 to 100 %,
red past it). The starting values are rough estimates for hardwood and sheet goods: 1/4" spirals 20 h,
1/8" 10 h, 1/16" 4 h, V-bits 10 to 15 h, carbide-tipped 25 h. Change a bit's value as you learn it; MDF and
melamine wear bits faster. The Cabinet Builder app's
**Add a new bit** form adds a model to both files. (The old CNC bit catalogue spreadsheet is retired.)

Last updated 2026-12-23.

## Fixed ATC tools (all 1/4" shank)

| Tool | Bit | Size |
|---|---|---|
| T1 | SpeTool W04019 | 1/4" (6.35 mm) 2-flute downcut, 1" cut, 2-1/2" long |
| T2 | SpeTool W04018 | 1/8" (3.175 mm) 2-flute downcut, 1" cut, 3" long |
| T3 | Sharpro SPWS2LXD14116122 | 1/16" (1.58 mm) 2-flute downcut, 1/2" cut, 2" long |

Note: section 6 of the machine reference still names T1 as a SpeTool W04004. The W04019 is the same size (1/4" downcut, 1" cut, 2-1/2" long).

## Hand-loaded tools (numbers above 6)

Never in the magazine. The job sets the number with `M61`, and `tc.nc` asks for it to be unloaded by hand at
the next `M6`. These are the usual numbers; the one that counts for hours is in the **Tool** column of the
bit's row in the Storage table below, so its hours go to that bit wherever it is kept.

| Tool | Bit | Size |
|---|---|---|
| T10 | SpeTool W05004 | 1-1/4" (31.75 mm) surfacing cutter, 2 flutes + 2 scorers, 1/4" shank, 50 mm long. 15000 rpm (estimate) |
| T99 | 3D touch probe | Number kept for the probe alone, never use it for a bit (Dave, 2026-12-24). Arrived 2026-12-23, in Rack 1-6 in a 6 mm collet. DIYO TP05C, 5-24 V, 3-wire NPN-NO. 6 mm shank 20 mm long, body 33 mm across and 21 mm high, tip 26 mm below the body (67 mm overall), 2 mm ball. Load by hand with `M61 Q99`, never `M6`. Spindle off, always. Wired and working 2026-12-24, see docs/wiring.md |

## T4 to T6 by job

| Job | T4 | T5 | T6 |
|---|---|---|---|
| Signs (default load) | W06006 60 deg V | Jiiolioa V21201 20 deg V | W01014 tapered ball R1/16" |
| Cabinets | W02003 1/4" compression | Freud 20-104 90 deg V, 1/2" (arriving 2026-12-16) | Workkyma 90 deg V, 1/4" (chamfers) |
| 3D carving | Sharpro 1/4" ball nose (rough) | W01014 (finish) | W01005 tapered ball R0.25 mm (detail) |
| Bowls and trays | Sicwood 3/4" bowl | Sicwood 1/2" bowl | Whiteside 1404 round nose |
| Plastics and acrylic | W03001 1/4" O-flute | blue-cap 1/8" O-flute (1/4" shank) | W06006 |
| Aluminum | A02001 1/4" 2-flute | A02005 1/4" 3-flute (long) | W03001 |

Each bit sits in the ATC with its own collet and nut, so a 1/8"-shank bit can go in any pocket in a 1/8" ER20 collet. Re-measure the tool with the setter after any swap.

## Storage

Where each bit is. A bit kept in a collet and nut sits in one of the 4 racks; Rack 1 is the top rack and
Rack 4 the bottom, 6 collet holders each, numbered 1 to 6 from the left (Rack 2-4 = second rack down, fourth
from the left). ATC 1 to 6 are the tool changer pockets (tool numbers T1 to T6). Bits loose in the bit tray
are listed as Tray T<column> R<row> (T1 to T25 left to right in blocks of 5, R1 back to R5 front); only tray
places that hold a bit are listed. The Bits tab of the
Cabinet Builder web app edits this table; keep its format (one `|` row per place, same columns).
Empty Bit = nothing there.

**How bits move:** a bit in use sits in the tool changer (ATC); when it is not needed it goes back in its
collet and nut to a rack slot. **Hours** is the bit's spindle-on time, kept with the bit (it moves with it)
until the bit is discarded. Hours are tracked by bit, never by tool number: a tool number is only a label for
whatever bit is loaded. The Job Timer panel on the WebUI sends each job's spindle time per tool number to the
app, which adds it to the bit that had that number: the bit in that ATC pocket for T1 to T6, or for a
hand-loaded number (T7 and up) the bit whose **Tool** column holds it, wherever it is kept. Set or change a
hand-load number on the bit's row (Bits tab of the app); it moves with the bit, and one number belongs to one
bit at a time. A bit put in an ATC pocket drops its hand-load number. **Since** is the date the bit went into service. When a
bit is worn out or broken it goes to the Retired bits table below with its hours and the reason; if no spare of it is left, a
backup goes on the To order list.

| Place | Bit | Collet | Hours | Since | Notes | Tool |
|---|---|---|---|---|---|---|
| ATC 1 | SpeTool W04019 | 6 mm | 1.65 |  | Fixed T1. 1.0 h estimated from the Santa tray Board 1 G-code. Moved to a 6 mm collet 2026-12-22 - the 1/4 in collets were too loose |  |
| ATC 2 | SpeTool W04018 | 6 mm | 0.71 | 2026-12-22 | Fixed T2. Spare from Tray T7 R2; replaced the broken one (see Retired bits). Stick-out about 30 mm from the nut face and never lower than T1, or the tip hits the dust shoe stand at the Z -87.5 pickup |  |
| ATC 3 | Sharpro SPWS2LXD14116122 | 1/4" | 2.91 |  | Fixed T3. 2.5 h estimated from the Santa tray Board 1 G-code |  |
| ATC 4 | SpeTool W06006 | 6 mm | 1.49 | 2026-12-22 | T4: depends on the job loadout above. From Tray T13 R5; fell out of its 1/4 in collet, now in a 6 mm collet |  |
| ATC 5 | Freud 20-104 | 1/4" | 0.23 | 2026-12-16 | T5: depends on the job loadout above. 0.2 h estimated from the Santa tray Board 1 G-code |  |
| ATC 6 |  |  |  |  | T6: depends on the job loadout above |  |
| Rack 1-1 | SpeTool W05004 |  | 2.54 |  | Loaded by hand for planing, see docs/surfacing.md | T10 |
| Rack 1-2 | Whiteside 1404 | 1/4" | 0 | 2026-12-21 |  |  |
| Rack 1-3 | SpeTool W04024 | 1/4" | 0 | 2026-12-21 |  |  |
| Rack 1-4 | SpeTool W02003 | 6 mm | 0 | 2026-12-24 |  |  |
| Rack 1-5 |  |  |  |  |  |  |
| Rack 1-6 | 3D touch probe | 6 mm |  | 2026-12-23 | Spindle off, always. Not a cutter, so no hours | T99 |
| Rack 2-1 | Spetool W06017 | 1/4" | 0 | 2026-12-21 |  |  |
| Rack 2-2 |  |  |  |  |  |  |
| Rack 2-3 |  |  |  |  |  |  |
| Rack 2-4 |  |  |  |  |  |  |
| Rack 2-5 |  |  |  |  |  |  |
| Rack 2-6 |  |  |  |  |  |  |
| Rack 3-1 |  |  |  |  |  |  |
| Rack 3-2 |  |  |  |  |  |  |
| Rack 3-3 |  |  |  |  |  |  |
| Rack 3-4 |  |  |  |  |  |  |
| Rack 3-5 |  |  |  |  |  |  |
| Rack 3-6 |  |  |  |  |  |  |
| Rack 4-1 |  |  |  |  |  |  |
| Rack 4-2 |  |  |  |  |  |  |
| Rack 4-3 |  |  |  |  |  |  |
| Rack 4-4 |  |  |  |  |  |  |
| Rack 4-5 |  |  |  |  |  |  |
| Rack 4-6 |  |  |  |  |  |  |
| Tray T1 R1 | SpeTool A02005 |  |  |  |  |  |
| Tray T1 R2 | SpeTool A02005 |  |  |  |  |  |
| Tray T1 R3 | SpeTool A02005 |  |  |  |  |  |
| Tray T1 R4 | SpeTool A02005 |  |  |  |  |  |
| Tray T1 R5 | SpeTool A02005 |  |  |  |  |  |
| Tray T2 R1 | SpeTool W02007 |  |  |  |  |  |
| Tray T2 R2 | SpeTool W02007 |  |  |  |  |  |
| Tray T2 R3 | SpeTool W02007 |  |  |  |  |  |
| Tray T2 R4 | SpeTool W02007 |  |  |  |  |  |
| Tray T2 R5 | SpeTool W02007 |  |  |  |  |  |
| Tray T3 R1 | SpeTool A02001 |  |  |  |  |  |
| Tray T3 R2 | SpeTool A02001 |  |  |  |  |  |
| Tray T3 R3 | SpeTool A02001 |  |  |  |  |  |
| Tray T4 R1 | SpeTool W03001 |  |  |  |  |  |
| Tray T4 R2 | SpeTool W03001 |  |  |  |  |  |
| Tray T4 R3 | SpeTool W03001 |  |  |  |  |  |
| Tray T4 R4 | SpeTool W03001 |  |  |  |  |  |
| Tray T5 R1 | SpeTool W04019 |  |  |  |  |  |
| Tray T5 R2 | SpeTool W04019 |  |  |  |  |  |
| Tray T5 R3 | SpeTool W04019 |  |  |  |  |  |
| Tray T7 R1 | SpeTool W04018 |  |  |  |  |  |
| Tray T8 R1 | SpeTool W01001 |  |  |  |  |  |
| Tray T8 R2 | SpeTool W01001 |  |  |  |  |  |
| Tray T8 R3 | SpeTool W01001 |  |  |  |  |  |
| Tray T8 R4 | SpeTool W01001 |  |  |  |  |  |
| Tray T8 R5 | SpeTool W01001 |  |  |  |  |  |
| Tray T9 R1 | SpeTool W01002 |  |  |  |  |  |
| Tray T9 R2 | SpeTool W01002 |  |  |  |  |  |
| Tray T9 R3 | SpeTool W01002 |  |  |  |  |  |
| Tray T9 R4 | SpeTool W01002 |  |  |  |  |  |
| Tray T9 R5 | SpeTool W01002 |  |  |  |  |  |
| Tray T10 R1 | SpeTool W01003 |  |  |  |  |  |
| Tray T10 R2 | SpeTool W01003 |  |  |  |  |  |
| Tray T10 R3 | SpeTool W01003 |  |  |  |  |  |
| Tray T10 R4 | SpeTool W01003 |  |  |  |  |  |
| Tray T11 R1 | SpeTool W01004 |  |  |  |  |  |
| Tray T11 R2 | SpeTool W01004 |  |  |  |  |  |
| Tray T11 R3 | SpeTool W01004 |  |  |  |  |  |
| Tray T11 R4 | SpeTool W01004 |  |  |  |  |  |
| Tray T11 R5 | SpeTool W01004 |  |  |  |  |  |
| Tray T12 R1 | Sharpro SPWS2QX14141214C |  |  |  |  |  |
| Tray T12 R5 | SpeTool W01005 |  |  |  |  |  |
| Tray T13 R1 | Sharpro SPWS2LXD14116122 |  |  |  |  |  |
| Tray T13 R2 | Sharpro SPWS2LXD14116122 |  |  |  |  |  |
| Tray T14 R1 | SpeTool W03010 |  |  |  |  |  |
| Tray T14 R2 | SpeTool W03010 |  |  |  |  |  |
| Tray T14 R3 | SpeTool W03010 |  |  |  |  |  |
| Tray T15 R1 | SpeTool M03008 |  |  |  |  |  |
| Tray T15 R2 | SpeTool M03008 |  |  |  |  |  |
| Tray T15 R3 | SpeTool M03008 |  |  |  |  |  |
| Tray T15 R4 | SpeTool M03008 |  |  |  |  |  |
| Tray T16 R1 | Spetool W04006 | 6 mm | 0 | 2026-12-23 |  |  |
| Tray T16 R2 | Spetool W04006 | 6 mm | 0 | 2026-12-23 |  |  |
| Tray T16 R3 | Spetool W04006 | 6 mm | 0 | 2026-12-23 |  |  |
| Tray T16 R4 | Spetool W04006 | 6 mm | 0 | 2026-12-23 |  |  |
| Tray T16 R5 | Spetool W04006 | 6 mm | 0 | 2026-12-23 |  |  |

## Retired bits

| Bit | Hours | In service | Retired | Reason | Notes |
|---|---|---|---|---|---|
| SpeTool W04018 | 0.01 |  | 2026-12-20 | Broken | Was fixed T2 in ATC 2 |
| SpeTool W04018 | 0.07 | 2026-12-20 | 2026-12-22 | Broken | Was fixed T2 in ATC 2. Tip hit the dust shoe stand during the shoe pickup after a tool change - the bit dropped in a loose 1/4" collet on the way down |

## Speeds

18000 rpm for most bits (the speed the machine normally runs). Exceptions: W05004 at 15000 (estimate); A02001, A02005 and M03008 at 12000; Sicwood 3/4" bowl bit 16000; Sicwood 1-1/8" bowl bit 14000.

## Other bits owned

- 1/8" shank (need a 1/8" ER20 collet): SpeTool W03010 1/8" O-flute, M03008 1/8" metal end mill, W01001 to W01004 tapered ball noses (R0.25 to R1.0 mm), Hozly 1/16" upcut, HQ Master 1/8" flat 2-flute.
- 1/4" shank spares: blue-cap 1/4" ball nose, blue-cap 1/4" 2-flute end mill (direction not yet checked), blue-cap 30 deg V, ZQ132 tapered ball nose (1/32" tip diameter, 6.2 deg).
- SpeTool W02003 1/4" 2-flute compression spiral, 1" cut, 2-1/2" long, 1/4" shank (place not recorded yet). Up-cut section about 5 mm from the tip (measured by Dave 2026-12-21): make the first pass at least 6 mm deep.
- SpeTool W04024 1/16" 2-flute downcut spiral, 1/2" cut, 2" long, 1/4" shank: same size as the Sharpro T3, so a spare for it (Rack 1-3).
- SpeTool W02007 1/4" 2-flute compression spiral, 1/4" shank (in the bit tray, Tray T2).
- Sicwood bowl and tray bits 5/8" and 1-1/8".
- SpeTool W05004 1-1/4" spoilboard surfacing bit (1/4" shank, carbide inserts) with spare inserts.
- Freud 20-104 90 deg V-grooving bit, 1/2" (12.7 mm) diameter, 1/4" shank (arriving 2026-12-16). Takes the place of the SpeTool W06002 on the to-order list: a straight 5 mm plunge cuts the 10 mm confirmat countersink.
- Workkyma 90 deg V-groove / chamfer bit, 2-pack: 1/4" (6.35 mm) diameter, 2 flutes, 1/4" shank, 43 mm long, non-stick coating (arrived 2026-12-14). Good for chamfers and small V grooves. Its cone is only 6.35 mm across, so a plunge can't make the 10 mm confirmat countersink; it would need a profile on a 4 mm circle at 3 mm deep. Use the Freud for countersinks.

## To order

- (W06002 90 deg V no longer needed: the Freud 20-104 is the same size.)
- **Arrived 2026-12-23:** SpeTool W04006, 5 pack - 1/8" downcut, 1/4" shank, 1/2" cut, 2" long, in Tray T16 R1 to R5. Keep using the W04018 in ATC 2 until it breaks or wears out, then the W04006 takes over as fixed T2: short enough that its tip stays above T1 at the dust shoe pickup.
- **On order 2026-12-23:** spare stylus tips for the 3D touch probe (T99, TP05C) - M2.5 x 0.45 thread 4.5 mm long, 22 mm long, 2 mm ball. 1 due 2026-12-29, 10 more in January 2027. Record where they are kept when they arrive.

## Still to check

- Tip widths of the 20 deg and 30 deg V-bits; whether the ZQ132's 6.2 deg is per side; cut length of the blue-cap O-flute.
- Before surfacing the spoilboard: about 3.4 mm would come off the high end. Brass insert R is only 0.5 to 1 mm below the surface, the tiling pins and end stop are referenced to the current surface, and the ATC holder's 4 M5 inserts are in the spoilboard. See also `docs/surfacing.md`.
