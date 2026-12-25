(boardthickness.nc - measure a board with the 3D touch probe, one press)
(Before: home, park the dust shoe, fit and plug in the probe.)
(Tip over the board, 10 mm in from its LEFT edge, 5 to 10 mm above it.)
(It touches the board, moves 40 mm LEFT, and touches the spoilboard.)
(Keep that strip clear of clamps. Boards up to 40 mm thick.)
(The spindle must stay off. It never sets Z0.)

(Settings, mm and mm/min)
#<bt_side> = -40.0
#<bt_reach> = 15.0
#<bt_thick> = 45.0
#<bt_clear> = 5.0
#<bt_travel_f> = 1000.0
#<bt_fast_f> = 400.0
#<bt_probe_f> = 150.0
#<bt_left> = -1128.0
#<bt_floor> = -114.0

M5
o100 if [#<_metric> EQ 0]
    #<bt_units> = 20
o100 else
    #<bt_units> = 21
o100 endif
G21 G90 G17 G94

#<bt_ok> = 1
#<bt_run> = 0
#<bt_top> = #<_abs_z>
#<bt_x> = #<_abs_x>
o110 if [#<bt_top> GT -12]
    (print, Board thickness: lower the tip to 5 to 10 mm above the board first.)
    #<bt_ok> = 0
o110 elseif [[#<bt_x> + #<bt_side>] LT #<bt_left>]
    (print, Board thickness: too close to the tool changer. Nothing moved.)
    #<bt_ok> = 0
o110 endif

(Prove the probe works before it goes down)
o200 if [#<bt_ok> EQ 1]
    (print, Board thickness: it will move 40 mm LEFT, off the board.)
    (print, TAP THE TIP now, within 15 seconds, then hands clear.)
    G91
    G38.3 Z10.000 F40
    G90
    o210 if [#5070 EQ 0]
        (print, No tap seen. Check the probe is plugged in. Stopped.)
        #<bt_ok> = 0
    o210 else
        (print, Probe is working. Hands clear.)
        M61 Q99
        G4 P3
        #<bt_run> = 1
        G53 G0 Z[#<bt_top>]
    o210 endif
o200 endif

(Touch 1, the board)
o300 if [#<bt_ok> EQ 1]
    #<bt_down> = [0 - #<bt_reach>]
    o310 if [[#<bt_top> + #<bt_down>] LT #<bt_floor>]
        #<bt_down> = [#<bt_floor> - #<bt_top>]
    o310 endif
    G91
    G38.3 Z[#<bt_down>] F[#<bt_probe_f>]
    G90
    o320 if [#5070 EQ 0]
        (print, No board found within 15 mm. Stopped.)
        #<bt_ok> = 0
    o320 else
        #<bt_z1> = #5063
        #<bt_tz> = [#<bt_z1> + #<bt_clear>]
        G53 G0 Z[#<bt_tz>]
    o320 endif
o300 endif

(Off the edge. A probe move, so a bump stops it.)
o400 if [#<bt_ok> EQ 1]
    G91
    G38.3 X[#<bt_side>] F[#<bt_travel_f>]
    G90
    o410 if [#5070 EQ 1]
        (print, The probe bumped something on the way off the board. Stopped.)
        G53 G0 X[#<bt_x>]
        #<bt_ok> = 0
    o410 endif
o400 endif

(Touch 2, the spoilboard: quick, then again slowly like touch 1)
o500 if [#<bt_ok> EQ 1]
    #<bt_zt> = [#<bt_z1> - #<bt_thick>]
    o510 if [#<bt_zt> LT #<bt_floor>]
        #<bt_zt> = #<bt_floor>
    o510 endif
    G91
    G38.3 Z[#<bt_zt> - #<bt_tz>] F[#<bt_fast_f>]
    o520 if [#5070 EQ 1]
        G0 Z2.000
        G38.3 Z-4.000 F[#<bt_probe_f>]
    o520 endif
    G90
    o530 if [#5070 EQ 0]
        (print, No spoilboard found beside the board. Stopped.)
        #<bt_ok> = 0
    o530 else
        #<bt_t> = [#<bt_z1> - #5063]
        #<bt_in> = [#<bt_t> / 25.4]
        o540 if [#<bt_t> LT 1]
            (print, It is still on the board. Start closer to the left edge.)
        o540 else
            (print, Board thickness: %.2f#<bt_t> mm, %.3f#<bt_in> in.)
        o540 endif
    o530 endif
o500 endif

(Lift clear and go back over the board)
o600 if [#<bt_run> EQ 1]
    G53 G0 Z0
    G53 G0 X[#<bt_x>]
o600 endif
G90
G[#<bt_units>]
