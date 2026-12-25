(boardthickness_plate.nc - measure a board with the clip-on touch plate)
(Two presses, jogging in between. Clip on the bit or collet nut.)
(Press 1: bit 5 to 10 mm above the board. Follow the messages.)
(Press 2: bit 5 to 10 mm above the plate on the bare spoilboard.)
(Stay close to the board, the spoilboard is not flat all over.)
(The plate is under the bit both times, so its thickness cancels out.)
(Same bit for both. X and Y never move. It never sets Z0.)

(Settings, mm and mm/min)
#<bp_reach> = 15.0
#<bp_probe_f> = 150.0
#<bp_floor> = -114.0

M5
o100 if [#<_metric> EQ 0]
    #<bp_units> = 20
o100 else
    #<bp_units> = 21
o100 endif
G21 G90 G17 G94

o110 if [EXISTS[#<_bp_have>] EQ 0]
    #<_bp_have> = 0
    #<_bp_first> = 0
    #<_bp_tool> = -1
o110 endif
(The tool number has changed since touch 1: start again)
o115 if [#<_current_tool> NE #<_bp_tool>]
    #<_bp_have> = 0
o115 endif

#<bp_ok> = 1
#<bp_top> = #<_abs_z>
o120 if [#<bp_top> GT -12]
    (print, Board thickness: lower the bit to 5 to 10 mm above first.)
    #<bp_ok> = 0
o120 endif

(First press: prove the clip and plate work before the bit goes down)
o200 if [[#<bp_ok> EQ 1] AND [#<_bp_have> EQ 0]]
    (print, Board thickness, touch 1. Clip on the bit, then)
    (print, TOUCH THE PLATE TO THE BIT within 15 seconds.)
    G91
    G38.3 Z10.000 F40
    G90
    o210 if [#5070 EQ 0]
        (print, No contact seen. Check the clip and the plug. Stopped.)
        #<bp_ok> = 0
    o210 else
        (print, Plate is working. Lay it on the board under the bit,)
        (print, hands clear, then press Resume.)
        G4 P0.5
        M0
        G53 G0 Z[#<bp_top>]
    o210 endif
o200 endif

o300 if [#<bp_ok> EQ 1]
    #<bp_down> = [0 - #<bp_reach>]
    o310 if [[#<bp_top> + #<bp_down>] LT #<bp_floor>]
        #<bp_down> = [#<bp_floor> - #<bp_top>]
    o310 endif
    G91
    G38.3 Z[#<bp_down>] F[#<bp_probe_f>]
    G90
    o320 if [#5070 EQ 0]
        (print, Plate not found within 15 mm. Start again with touch 1.)
        #<_bp_have> = 0
        G53 G0 Z[#<bp_top>]
    o320 else
        #<bp_z> = #5063
        #<bp_t> = ABS[#<bp_z> - #<_bp_first>]
        o330 if [#<_bp_have> EQ 0]
            #<_bp_first> = #<bp_z>
            #<_bp_have> = 1
            #<_bp_tool> = #<_current_tool>
            G53 G0 Z[#<bp_top>]
            (print, Touch 1 done. Put the plate on the bare spoilboard beside)
            (print, the board, jog the bit 5 to 10 mm above it, press again.)
        o330 elseif [#<bp_t> LT 1]
            G53 G0 Z[#<bp_top>]
            (print, Same height as touch 1. Jog off the board and press again.)
        o330 else
            #<bp_in> = [#<bp_t> / 25.4]
            #<_bp_have> = 0
            G53 G0 Z0
            (print, Board thickness: %.2f#<bp_t> mm, %.3f#<bp_in> in.)
        o330 endif
    o320 endif
o300 endif
G90
G[#<bp_units>]
