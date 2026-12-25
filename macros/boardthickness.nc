(boardthickness.nc - measure a board with the 3D touch probe, by hand)
(Press 1: tip 5 to 10 mm above the board. Tap the tip when asked.)
(Press 2: jog off the edge, tip 5 to 10 mm above the bare spoilboard.)
(Touch the spoilboard close to the board, it is not flat all over.)
(The spindle must stay off. X and Y never move. It never sets Z0.)

(Settings, mm and mm/min)
#<bt_reach> = 15.0
#<bt_probe_f> = 150.0
#<bt_floor> = -114.0

M5
o100 if [#<_metric> EQ 0]
    #<bt_units> = 20
o100 else
    #<bt_units> = 21
o100 endif
G21 G90 G17 G94

o110 if [EXISTS[#<_bt_have>] EQ 0]
    #<_bt_have> = 0
    #<_bt_first> = 0
o110 endif
(Another tool has been in since touch 1: start again)
o115 if [#<_current_tool> NE 11]
    #<_bt_have> = 0
o115 endif

#<bt_ok> = 1
#<bt_top> = #<_abs_z>
o120 if [#<bt_top> GT -12]
    (print, Board thickness: lower the tip to 5 to 10 mm above the surface first.)
    #<bt_ok> = 0
o120 endif

(First press only: prove the probe works before it goes down)
o200 if [[#<bt_ok> EQ 1] AND [#<_bt_have> EQ 0]]
    (print, Board thickness, touch 1. TAP THE TIP now, within 15 seconds.)
    G91
    G38.3 Z10.000 F40
    G90
    o210 if [#5070 EQ 0]
        (print, No tap seen. Check the probe is plugged in. Stopped.)
        #<bt_ok> = 0
    o210 else
        (print, Probe is working. Hands clear.)
        M61 Q11
        G4 P3
        G53 G0 Z[#<bt_top>]
    o210 endif
o200 endif

o300 if [#<bt_ok> EQ 1]
    #<bt_down> = [0 - #<bt_reach>]
    o310 if [#<bt_top> + #<bt_down> LT #<bt_floor>]
        #<bt_down> = [#<bt_floor> - #<bt_top>]
    o310 endif
    G91
    G38.3 Z[#<bt_down>] F[#<bt_probe_f>]
    G90
    o320 if [#5070 EQ 0]
        (print, Nothing found within 15 mm. Start again with touch 1.)
        #<_bt_have> = 0
        G53 G0 Z[#<bt_top>]
    o320 else
        #<bt_z> = #5063
        #<bt_t> = ABS[#<bt_z> - #<_bt_first>]
        o330 if [#<_bt_have> EQ 0]
            #<_bt_first> = #<bt_z>
            #<_bt_have> = 1
            G53 G0 Z[#<bt_top>]
            (print, Touch 1 done. Jog off the board, down to 5 to 10 mm)
            (print, above the bare spoilboard, and press the button again.)
        o330 elseif [#<bt_t> LT 1]
            G53 G0 Z[#<bt_top>]
            (print, Same height as touch 1. Jog off the board and press again.)
        o330 else
            #<bt_in> = [#<bt_t> / 25.4]
            #<_bt_have> = 0
            G53 G0 Z0
            (print, Board thickness: %.2f#<bt_t> mm, %.3f#<bt_in> in.)
        o330 endif
    o320 endif
o300 endif
G90
G[#<bt_units>]
