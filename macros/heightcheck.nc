(heightcheck.nc - map how flat a board is with the 3D touch probe)
(Before: park the dust shoe, fit and plug in the probe, home.)
(1. Tip over the board corner nearest the front left, set X0 Y0.)
(2. Jog to the OPPOSITE corner, tip 5 to 10 mm above the board.)
(3. Run this. The board size is read from where the tip is now.)
(The spindle must stay off. It never sets Z0 and never cuts.)

(Settings, mm and mm/min)
#<hc_grid> = 100.0
#<hc_inset> = 10.0
#<hc_clear> = 5.0
#<hc_first> = 15.0
#<hc_under> = 5.0
#<hc_travel_f> = 1000.0
#<hc_probe_f> = 150.0
#<hc_left> = -1128.0
#<hc_floor> = -114.0

M5
o100 if [#<_metric> EQ 0]
    #<hc_units> = 20
o100 else
    #<hc_units> = 21
o100 endif
G21 G90 G17 G94

#<hc_ok> = 1
#<hc_run> = 0
#<hc_lx> = #<_x>
#<hc_ly> = #<_y>
#<hc_top> = #<_abs_z>
#<hc_mx> = #<_abs_x>
#<hc_m0> = [#<_abs_x> - #<_x>]

(Is this a sensible place to start from)
o110 if [[ABS[#<hc_lx>] LT 50] OR [ABS[#<hc_ly>] LT 50]]
    (print, Height check: jog to the corner opposite X0 Y0 first. Nothing moved.)
    #<hc_ok> = 0
o110 elseif [[#<hc_mx> LT #<hc_left>] OR [#<hc_m0> LT #<hc_left>]]
    (print, Height check: too close to the tool changer. Nothing moved.)
    #<hc_ok> = 0
o110 elseif [#<hc_top> GT -12]
    (print, Height check: lower the tip to 5 to 10 mm above the board first.)
    #<hc_ok> = 0
o110 endif

o200 if [#<hc_ok> EQ 1]
    #<hc_sx> = [#<hc_lx> / ABS[#<hc_lx>]]
    #<hc_sy> = [#<hc_ly> / ABS[#<hc_ly>]]
    #<hc_wx> = [ABS[#<hc_lx>] - 2 * #<hc_inset>]
    #<hc_wy> = [ABS[#<hc_ly>] - 2 * #<hc_inset>]
    #<hc_nx> = FUP[#<hc_wx> / #<hc_grid>]
    #<hc_ny> = FUP[#<hc_wy> / #<hc_grid>]
    #<hc_dx> = [#<hc_sx> * #<hc_wx> / #<hc_nx>]
    #<hc_dy> = [#<hc_sy> * #<hc_wy> / #<hc_ny>]
    #<hc_n> = [[#<hc_nx> + 1] * [#<hc_ny> + 1]]
    #<hc_ax> = ABS[#<hc_lx>]
    #<hc_ay> = ABS[#<hc_ly>]
    (print, Height check: board %.0f#<hc_ax> x %.0f#<hc_ay> mm, %.0f#<hc_n> points.)
    (print, If that is right press Resume, then TAP THE TIP within 15 seconds.)
    M0
    (Trigger test: creep UP while the tip is tapped by hand)
    G91
    G38.3 Z10.000 F40
    G90
    o210 if [#5070 EQ 0]
        (print, No tap seen. Check the probe is plugged in. Stopped.)
        #<hc_ok> = 0
    o210 else
        (print, Probe is working. Hands clear.)
        M61 Q11
        G4 P3
        G53 G0 Z[#<hc_top>]
        #<hc_run> = 1
    o210 endif
o200 endif

#<hc_hi> = -999
#<hc_lo> = 999
#<hc_hx> = 0
#<hc_hy> = 0
#<hc_kx> = 0
#<hc_ky> = 0
#<hc_tz> = #<hc_top>
#<hc_zt> = [#<hc_top> - #<hc_first>]
#<hc_px> = #<hc_lx>
#<hc_py> = #<hc_ly>
#<hc_i> = 0
#<hc_j> = 0
#<hc_dir> = 1
#<hc_done> = 0

(One pass of this loop is one point. Rows zigzag from this corner.)
(Moves between points are probe moves too, so a bump stops them.)
o300 while [[#<hc_ok> EQ 1] AND [#<hc_done> EQ 0]]
    #<hc_x> = [#<hc_lx> - #<hc_sx> * #<hc_inset> - #<hc_i> * #<hc_dx>]
    #<hc_y> = [#<hc_ly> - #<hc_sy> * #<hc_inset> - #<hc_j> * #<hc_dy>]
    G38.3 X[#<hc_x>] Y[#<hc_y>] F[#<hc_travel_f>]
    o310 if [#5070 EQ 1]
        (print, The probe bumped something on the way to X%.0f#<hc_x> Y%.0f#<hc_y>. Stopped.)
        (Back away along the clear path before lifting)
        G0 X[#<hc_px>] Y[#<hc_py>]
        #<hc_ok> = 0
    o310 else
        #<hc_px> = #<hc_x>
        #<hc_py> = #<hc_y>
        o320 if [#<hc_zt> LT #<hc_floor>]
            #<hc_zt> = #<hc_floor>
        o320 endif
        G91
        G38.3 Z[#<hc_zt> - #<hc_tz>] F[#<hc_probe_f>]
        G90
        o330 if [#5070 EQ 0]
            (print, No board found at X%.0f#<hc_x> Y%.0f#<hc_y>. Stopped.)
            #<hc_ok> = 0
        o330 else
            #<hc_z> = #5063
            o340 if [#<hc_z> GT #<hc_hi>]
                #<hc_hi> = #<hc_z>
                #<hc_hx> = #<hc_x>
                #<hc_hy> = #<hc_y>
            o340 endif
            o350 if [#<hc_z> LT #<hc_lo>]
                #<hc_lo> = #<hc_z>
                #<hc_kx> = #<hc_x>
                #<hc_ky> = #<hc_y>
            o350 endif
            (Next point: travel just above the highest, stop below the lowest)
            #<hc_tz> = [#<hc_hi> + #<hc_clear>]
            o360 if [#<hc_tz> GT #<hc_top>]
                #<hc_tz> = #<hc_top>
            o360 endif
            #<hc_zt> = [#<hc_lo> - #<hc_under>]
            G53 G0 Z[#<hc_tz>]
            #<hc_i> = [#<hc_i> + #<hc_dir>]
            o370 if [[#<hc_i> GT #<hc_nx>] OR [#<hc_i> LT 0]]
                #<hc_i> = [#<hc_i> - #<hc_dir>]
                #<hc_dir> = [0 - #<hc_dir>]
                #<hc_j> = [#<hc_j> + 1]
                o380 if [#<hc_j> GT #<hc_ny>]
                    #<hc_done> = 1
                o380 endif
            o370 endif
        o330 endif
    o310 endif
o300 endwhile

o400 if [#<hc_done> EQ 1]
    G53 G0 Z0
    G0 X[#<hc_hx>] Y[#<hc_hy>]
    #<hc_range> = [#<hc_hi> - #<hc_lo>]
    (print, High to low: %.2f#<hc_range> mm. Plane off at least that much.)
    (print, Highest at X%.0f#<hc_hx> Y%.0f#<hc_hy>, lowest at X%.0f#<hc_kx> Y%.0f#<hc_ky>.)
    (print, Parked over the highest spot. Swap to the cutter and set Z0 here.)
o400 elseif [#<hc_run> EQ 1]
    (Stopped part way: lift clear and stay there)
    G53 G0 Z0
o400 endif
G90
G[#<hc_units>]
