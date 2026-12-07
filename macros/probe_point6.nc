(probe_point6.nc - go to spoilboard grid point 6 for a probe test)
(Machine X-400 Y-575, bit tip about 28 mm above the spoilboard)
(Spoilboard here is about machine Z-97.6, mapped 2026-12-05)
(Rapid to Z-60, then feed the last 9.6 mm at F600)
(Clear this spot of sheets, or note the sheet adds 16 mm)
(Then put the plate under the bit and run the Z probe)
G21 G90 G94
M5
G53 G0 Z0
G53 G0 X-400.000 Y-575.000
G53 G0 Z-60.000
G53 G1 Z-69.600 F600
M2
