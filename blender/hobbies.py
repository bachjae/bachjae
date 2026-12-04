import sys, math, random
sys.path.insert(0, '/mnt/project-files/portfolio/blender')
from lib import *
import bpy, bmesh
from mathutils import Vector, Quaternion
from bust import curve_obj, sub, rrect

def apply_mod(o):
    bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)

def rb(size, loc, m, p, lv=2, rot=(0,0,0), cuts=1):
    o = cube(size, loc, rot=rot, m=m, p=p)
    if cuts:
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True); bm.to_mesh(o.data); bm.free()
    sub(o, lv); return o

def tb(size, loc, m, p, fy=1, fz=1, dz=0, rot=(0,0,0), lv=2, cuts=2, by=1, bz=1):
    o = cube(size, loc, rot=rot, m=m, p=p)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    hx = size[0]/2
    for v in bm.verts:
        t = (v.co.x + hx)/(2*hx)
        ky = by + (fy - by)*t; kz = bz + (fz - bz)*t
        v.co.y *= ky; v.co.z = v.co.z*kz + dz*t
    bm.to_mesh(o.data); bm.free(); sub(o, lv); return o

def wheel(p, loc, R, w, TIRE, RIM, ACC):
    loc = Vector(loc); X = (math.pi/2, 0, 0)
    torus(R - w*.5, w*.5, loc, rot=X, m=TIRE, p=p, maj=64, mn=20)
    cyl(R - w*.95, w*.45, loc, rot=X, m=RIM, p=p, n=48)
    cyl(R*.18, w*.7, loc, rot=X, m=ACC, p=p, n=32)
    for k in range(5):
        a = k*2*math.pi/5 + .3
        d = Vector((math.cos(a), 0, math.sin(a)))
        c = cube((.05, w*.3, (R - w)*.82), loc + d*(R - w)*.5, m=ACC, p=p); point_to(c, d)
    cyl(R*.5, .02, loc + Vector((0, -w*.42, 0)), rot=X, m=mat('metal_disc', '#b8bcc4', .3, .9), p=p, n=48)

def profile_solid(prof, width_fn, m, p, lv=2, name='prof'):
    bm = bmesh.new()
    n = len(prof); L = []; R = []
    for x, z in prof:
        w = width_fn(x, z)
        L.append(bm.verts.new((x, -w, z))); R.append(bm.verts.new((x, w, z)))
    bm.faces.new(L[::-1]); bm.faces.new(R)
    for i in range(n):
        j = (i+1) % n
        bm.faces.new((L[i], L[j], R[j], R[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    # a mid loop keeps the sides flat-ish under subsurf
    md = o.modifiers.new('bev', 'BEVEL'); md.width = .06; md.segments = 2
    sub(o, lv); finish(o, m, p); return o

def seg(a, b, r, m, p, n=20, r2=None):
    a = Vector(a); b = Vector(b); d = b - a
    o = cyl(r, d.length, (a + b)/2, m=m, p=p, n=n, r2=r2); point_to(o, d); return o

def bar(a, b, w, h, m, p, lv=2):
    a = Vector(a); b = Vector(b); d = b - a
    o = rb((w, h, d.length), (a + b)/2, m, p, lv=lv); point_to(o, d); return o

def arc_band(c, R, r, a0, a1, widen, m, p):
    o = torus(R, r, c, rot=(math.pi/2, 0, 0), m=m, p=p, maj=72, mn=16)
    bm = bmesh.new(); bm.from_mesh(o.data)
    dead = [v for v in bm.verts if not (a0 <= math.degrees(math.atan2(v.co.y, v.co.x)) % 360 <= a1)]
    bmesh.ops.delete(bm, geom=dead, context='VERTS'); bm.to_mesh(o.data); bm.free()
    o.scale = (1, 1, widen); return o

def disc(c, R, m, p):
    o = cyl(R, .018, c, rot=(math.pi/2, 0, 0), m=m, p=p, n=40)
    for k in range(6):
        a = k*math.pi/3
        cyl(.03, .03, (c[0] + math.cos(a)*R*.72, c[1], c[2] + math.sin(a)*R*.72), rot=(math.pi/2, 0, 0), m=mat('dark_frame', '#2b2e35'), p=p, n=12)
    return o


def profile_solid2(prof, width_fn, m, p, lv=2, name='prof', ins=(.05, .05, .05), depth=.0):
    bm = bmesh.new(); L = []; R = []
    for x, z in prof:
        w = width_fn(x, z)
        L.append(bm.verts.new((x, -w, z))); R.append(bm.verts.new((x, w, z)))
    fl = bm.faces.new(L[::-1]); fr = bm.faces.new(R)
    n = len(prof)
    for i in range(n):
        j = (i+1) % n; bm.faces.new((L[i], L[j], R[j], R[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f0 in (fl, fr):
        f = f0
        for t in ins:
            r = bmesh.ops.inset_region(bm, faces=[f], thickness=t, depth=depth)
        bmesh.ops.poke(bm, faces=[f])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    md = o.modifiers.new('bev', 'BEVEL'); md.width = .05; md.segments = 2; md.limit_method = 'ANGLE'
    sub(o, lv); finish(o, m, p); return o

X = (math.pi/2, 0, 0)

def sport_wheel(p, c, R, tw, th, TIRE, RIM, HUB):
    c = Vector(c)
    o = torus(R - th/2, th/2, c, rot=X, m=TIRE, p=p, maj=72, mn=20); o.scale = (1, 1, tw/th)
    o = torus(R - th - .012, .02, c, rot=X, m=RIM, p=p, maj=64, mn=10); o.scale = (1, 1, tw*.42/.02)
    cyl(.075, tw*.85, c, rot=X, m=HUB, p=p, n=24)
    for k in range(5):
        a = k*2*math.pi/5 + .25
        for da in (-.11, .11):
            d0 = Vector((math.cos(a), 0, math.sin(a))); d1 = Vector((math.cos(a + da), 0, math.sin(a + da)))
            bar(c + d0*.07, c + d1*(R - th - .02), .03, .036, RIM, p, lv=1)

def motorcycle():
    p = empty('riding')
    BL = mat('accent_yamaha_blue', '#1d4fd8', .28)
    BLD = mat('accent_yamaha_blue_deep', '#16307a', .35)
    WH = mat('light_fairing', '#f3f4f6', .35)
    BK = mat('dark_tire', '#141518', .75)
    GR = mat('dark_frame', '#2b2e35', .45)
    MT = mat('metal_chrome', '#c9ccd2', .18, 1)
    GD = mat('metal_gold', '#c9a24a', .3, 1)
    GLS = mat('dark_screen', '#1c2633', .05)
    SCR = mat('dark_windscreen', '#33465e', .15)
    LT = mat('light_lamp', '#fffbe8', .2, emit=3)
    RD = mat('accent_tail', '#ff3b30', .3, emit=2)
    DSC = mat('metal_disc', '#b9bec7', .4, .5)
    AMB = mat('accent_amber', '#ff9f0a', .3, emit=1.5)
    F = Vector((1.22, 0, .56)); B = Vector((-1.2, 0, .57))
    sport_wheel(p, F, .56, .2, .15, BK, BL, MT)
    sport_wheel(p, B, .57, .27, .17, BK, BL, MT)
    for s in (-1, 1):
        torus(.225, .045, F + Vector((0, s*.115, 0)), rot=X, scale=(1, 1, .2), m=DSC, p=p, maj=56, mn=8)
        rb((.12, .05, .2), F + Vector((-.2, s*.135, .12)), GR, p, lv=1, rot=(0, -.6, 0))   # calipers
    torus(.155, .035, B + Vector((0, -.15, 0)), rot=X, scale=(1, 1, .25), m=DSC, p=p, maj=48, mn=8)
    rb((.1, .04, .14), B + Vector((-.12, -.17, -.12)), GR, p, lv=1, rot=(0, .8, 0))
    cyl(.15, .012, B + Vector((0, .15, 0)), rot=X, m=GR, p=p, n=32)                          # sprocket
    # USD fork
    H = Vector((.86, 0, 1.4))
    for s in (-1, 1):
        o = Vector((0, s*.15, 0)); a = F + o; b = H + o; m_ = a + (b - a)*.5
        seg(a, m_, .042, GD, p); seg(m_, b + (b - a)*.1, .058, GR, p)
    seg(F + Vector((0, -.17, 0)), F + Vector((0, .17, 0)), .03, MT, p)
    fe = arc_band(F, .6, .035, 35, 125, 2.4, BL, p)
    # frame, pivot, swingarm, shock
    P = Vector((-.08, 0, .78))
    for s in (-1, 1):
        seg(H + Vector((-.04, s*.1, -.04)), P + Vector((.02, s*.17, .18)), .045, GR, p)
        seg(H + Vector((-.06, s*.1, -.16)), P + Vector((.08, s*.17, -.02)), .04, GR, p)
        seg(P + Vector((.02, s*.17, .18)), Vector((-.98, s*.1, 1.38)), .03, GR, p)        # subframe
        bar(P + Vector((0, s*.17, 0)), B + Vector((0, s*.17, 0)), .07, .13, MT if s < 0 else GR, p)
        cyl(.03, .1, (-.3, s*.3, .8), rot=X, m=MT, p=p, n=12)
        bar((-.12, s*.2, .86), (-.42, s*.27, .8), .03, .05, MT, p, lv=1)
    seg(Vector((-.34, 0, .78)), Vector((-.2, 0, 1.25)), .05, GR, p)
    # engine block, head, sump
    rb((.62, .36, .42), (.24, 0, .7), GR, p, lv=2)
    rb((.34, .38, .32), (.52, 0, 1.02), GR, p, lv=2, rot=(0, -.35, 0))
    for k in range(4): rb((.04, .4, .26), (.42 + k*.07, 0, 1.0 + k*.03), GR, p, lv=1, rot=(0, -.35, 0))
    rb((.36, .3, .12), (.18, 0, .46), MT, p, lv=2)
    cyl(.12, .04, (.1, -.2, .66), rot=X, m=MT, p=p, n=24)                                    # clutch cover
    # exhaust
    curve_obj('hdr', [(.66, -.08, .9), (.74, -.12, .6), (.6, -.16, .38), (.2, -.2, .34), (-.08, -.24, .4)], [1]*5, .032, MT, p)
    seg(Vector((-.08, -.25, .4)), Vector((-.52, -.27, .6)), .095, GR, p, n=28)
    seg(Vector((-.52, -.27, .6)), Vector((-.58, -.28, .63)), .07, MT, p, n=24)
    # fairing: upper nose, side panels, belly pan
    nose = [(1.64, 1.25), (1.5, 1.14), (1.2, 1.09), (.94, .99), (.76, .76), (.62, .7), (.48, .9), (.44, 1.2),
            (.58, 1.36), (.78, 1.46), (1.06, 1.48), (1.36, 1.4), (1.56, 1.32)]
    profile_solid2(nose, lambda x, z: max(.09, .27 - .18*max(0, x - .9)/.74), BL, p, lv=1, name='nose', ins=(.04, .04))
    side = [(.96, .98), (.7, .64), (.56, .4), (.08, .38), (.0, .52), (.24, .62), (.5, .72), (.7, .86)]
    for s in (-1, 1):
        profile_solid2(side, lambda x, z: .03, BL, p, lv=1, name='side', ins=(.02,)).location.y = s*.29
        tb((.6, .02, .06), (.5, s*.315, .56), WH, p, fz=.5, dz=.2, lv=1, cuts=1)
        tb((.42, .02, .035), (.34, s*.315, .46), BLD, p, fz=.6, dz=.1, lv=1, cuts=1)
    # face: twin lamps, intake, screen, mirrors
    for s in (-1, 1):
        sphere(.09, (1.58, s*.085, 1.23), scale=(.55, .75, .3), m=GLS, p=p)
        rb((.03, .14, .02), (1.62, s*.085, 1.26), LT, p, lv=1, rot=(0, .6, s*.25))
        seg((1.0, s*.28, 1.42), (1.03, s*.38, 1.5), .012, GR, p)
        sphere(.04, (1.04, s*.4, 1.52), scale=(1.4, .6, .75), m=GR, p=p)
    sphere(.07, (1.6, 0, 1.17), scale=(.5, .9, .4), m=GR, p=p)
    scr = tb((.44, .34, .035), (.98, 0, 1.62), SCR, p, by=.6, rot=(0, .55, 0), lv=2, cuts=2)
    # tank, bars
    tank = [(.8, 1.4), (.66, 1.62), (.36, 1.7), (.06, 1.58), (-.02, 1.38), (.3, 1.3), (.6, 1.3)]
    profile_solid2(tank, lambda x, z: .22 + .08*min(1, max(0, (x + .02)/.5)), BL, p, name='tank')
    for s in (-1, 1):
        tb((.34, .02, .16), (.24, s*.29, 1.44), GR, p, fz=.7, lv=1, cuts=1)
        seg((.8, s*.1, 1.58), (.74, s*.33, 1.55), .02, MT, p)
        seg((.74, s*.27, 1.55), (.72, s*.4, 1.54), .032, BK, p)
    # seats, tail, lights
    rb((.56, .38, .09), (-.28, 0, 1.47), BK, p, lv=2, rot=(0, .1, 0))
    tail = [(.02, 1.42), (-.5, 1.5), (-.9, 1.6), (-1.22, 1.7), (-1.2, 1.6), (-.9, 1.46), (-.5, 1.3), (-.02, 1.26)]
    profile_solid2(tail, lambda x, z: max(.07, .27 - .2*max(0, -x)/1.2), BL, p, name='tail')
    for s in (-1, 1):
        profile_solid2([(-.1, 1.3), (-.6, 1.36), (-.6, 1.16), (-.1, 1.0)], lambda x, z: .02, GR, p, lv=1, name='cover', ins=(.02,)).location.y = s*.2
    rb((.3, .2, .05), (-.76, 0, 1.6), BK, p, lv=2, rot=(0, .3, 0))
    sphere(.04, (-1.22, 0, 1.65), scale=(.5, 2, .55), m=RD, p=p)
    bar((-.98, 0, 1.48), (-1.24, 0, 1.24), .03, .14, GR, p)
    rb((.02, .2, .13), (-1.26, 0, 1.2), WH, p, lv=1, rot=(0, -.2, 0))
    for s in (-1, 1):
        seg((-1.12, s*.05, 1.4), (-1.16, s*.14, 1.4), .01, GR, p)
        sphere(.024, (-1.18, s*.15, 1.4), scale=(1.5, .8, .8), m=AMB, p=p)
    # rear hugger + chain guard
    arc_band(B, .63, .03, 60, 150, 2.0, GR, p)
    bar(P + Vector((-.1, .25, .08)), B + Vector((.3, .25, .18)), .02, .08, GR, p, lv=1)
    return p


def fix_wheels(p):
    # wheels were made around the X axis; turn each wheel part 90deg about Z around its own hub
    for o in list(p.children):
        if o.name.startswith(('Torus', 'Cylinder', 'Cube')) and abs(abs(o.location.x) - 1.15) < .05 and o.location.z < 1.15 and o.location.z > -0.1:
            hub = Vector((1.15 if o.location.x > 0 else -1.15, 0, .55))
            off = o.location - hub
            q = Quaternion((0, 0, 1), math.pi/2)
            o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q @ o.rotation_euler.to_quaternion() if o.rotation_mode != 'QUATERNION' else q @ o.rotation_quaternion
            o.location = hub + q @ off

def drone():
    p = empty('drones')
    BD = mat('light_drone', '#d9dce1', .35)
    DK = mat('dark_drone', '#26292f', .45)
    PR = mat('dark_prop', '#3a3e46', .4)
    LN = mat('dark_lens', '#0d1117', .05)
    AC = mat('accent_led', '#3ddc84', .3, emit=3)
    rb((.7, .45, .22), (0, 0, .5), BD, p, lv=3)
    rb((.5, .36, .1), (0, 0, .64), DK, p, lv=2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            d = Vector((sx*.62, sy*.62, 0))
            a = cyl(.04, .72, Vector((sx*.3, sy*.3, .52)), m=BD, p=p, n=16); point_to(a, d)
            m_ = Vector((sx*.62, sy*.62, .56))
            cyl(.09, .14, m_, m=DK, p=p, n=24)
            cyl(.03, .05, m_ + Vector((0, 0, .1)), m=BD, p=p)
            for k in range(2):
                ang = k*math.pi + (sx*sy)*.4
                bl = rb((.5, .07, .012), m_ + Vector((math.cos(ang)*.24, math.sin(ang)*.24, .13)), PR, p, lv=1, rot=(sx*.08, 0, ang))
            cyl(.025, .2, m_ + Vector((0, 0, -.12)), m=DK, p=p)
    # gimbal camera
    g = sphere(.1, (.32, 0, .36), m=DK, p=p)
    rb((.14, .16, .12), (.4, 0, .3), DK, p, lv=2)
    cyl(.045, .04, (.48, 0, .3), rot=(0, math.pi/2, 0), m=LN, p=p)
    sphere(.025, (-.35, 0, .55), m=AC, p=p)
    return p

def prism(pts2, t, y, m, p, name='br'):
    bm = bmesh.new(); A = [bm.verts.new((x, y - t/2, z)) for x, z in pts2]; B = [bm.verts.new((x, y + t/2, z)) for x, z in pts2]
    bm.faces.new(A[::-1]); bm.faces.new(B)
    n = len(pts2)
    for i in range(n):
        j = (i+1) % n; bm.faces.new((A[i], A[j], B[j], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); finish(o, m, p, smooth=False); return o

def guzheng():
    p = empty('guzheng')
    TOP = mat('wood_paulownia', '#c48a55', .5)
    WD2 = mat('wood_dark', '#4b2616', .45)
    ST = mat('metal_string', '#e2cd92', .25, .9)
    BR = mat('light_bridge', '#f4efe6', .35)
    RD = mat('accent_red', '#b3262d', .4)
    GD = mat('metal_gold', '#c9a24a', .3, 1)
    L = 2.4; base = .56
    def ztop(x): t = x/(L/2); return base + .2 + .05*(1 - t*t) + .03*t
    def hw(x): t = (x/(L/2) + 1)/2; return .22 + .05*t
    # dark sound box (walls)
    for part, (z0, z1, m_, grow) in {'walls': (0, -.13, WD2, 0), 'board': (.035, -.005, TOP, .012)}.items():
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); o = bpy.context.object
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=10, use_grid_fill=True)
        for v in bm.verts:
            x = v.co.x*L; s = v.co.y*2; up = v.co.z > 0
            w = hw(x) + grow
            arch = .04*(1 - s*s) if up and part == 'board' else 0
            v.co.x = x; v.co.y = s*w
            v.co.z = ztop(x) + (z0 + arch if up else z1)
        bm.to_mesh(o.data); bm.free()
        md = o.modifiers.new('bev', 'BEVEL'); md.width = .015; md.segments = 2; md.limit_method = 'ANGLE'
        sub(o, 1); finish(o, m_, p)
    # gold inlay band on the long sides near the head
    for s in (-1, 1):
        rb((.9, .01, .035), (.6, s*(hw(.6) + .004), ztop(.6) - .07), GD, p, lv=1)
    # head: raised tuning cover with red lacquer panel, and the head bridge
    xh = L/2 - .18
    rb((.36, 2*hw(xh) + .02, .09), (xh + .02, 0, ztop(xh) + .06), WD2, p, lv=2)
    rb((.28, 2*hw(xh) - .08, .02), (xh + .02, 0, ztop(xh) + .11), RD, p, lv=1)
    for k in range(3): sphere(.025, (xh - .06 + k*.08, 0, ztop(xh) + .125), scale=(1, 1, .4), m=GD, p=p)
    rb((.04, 2*hw(xh - .22) - .04, .08), (xh - .22, 0, ztop(xh - .22) + .06), WD2, p, lv=1)
    xt = -L/2 + .2
    rb((.04, 2*hw(xt) - .04, .08), (xt, 0, ztop(xt) + .06), WD2, p, lv=1)
    rb((.16, 2*hw(-L/2) + .02, .07), (-L/2 + .06, 0, ztop(-L/2) + .02), WD2, p, lv=2)
    # 21 strings and the diagonal line of bridges
    n = 21; x0, x1 = xt, xh - .22
    for i in range(n):
        t = i/(n - 1); y = (-.19 + .38*t)
        zs = lambda x: ztop(x) + .1
        a = Vector((x0, y, zs(x0))); b = Vector((x1, y, zs(x1)))
        seg(a, b, .0055, ST, p, n=6)
        bx = .55 - 1.05*t + .25*t*t
        zb = zs(bx)
        prism([(bx - .04, ztop(bx) + .01), (bx + .04, ztop(bx) + .01), (bx + .005, zb), (bx - .005, zb)], .016, y, BR, p)
    # red tassel at the tail
    sphere(.035, (-L/2 + .02, -hw(-L/2) - .03, ztop(-L/2) - .02), m=GD, p=p)
    for k in range(7):
        a = -.25 + k*.08
        seg((-L/2 + .02, -hw(-L/2) - .03, ztop(-L/2) - .05), (-L/2 + .02 + math.sin(a)*.04, -hw(-L/2) - .03 + math.cos(a)*.03, ztop(-L/2) - .32), .007, RD, p, n=6)
    # two X stands
    for xs in (-L/2 + .38, L/2 - .42):
        z = ztop(xs) - .14
        for s in (-1, 1):
            bar((xs, s*.24, 0), (xs, -s*.16, z), .05, .05, WD2, p, lv=1)
        bar((xs, -.2, .1), (xs, .2, .1), .035, .035, WD2, p, lv=1)
    return p

def lion():
    p = empty('lion_dance')
    RD = mat('accent_lion_red', '#d62828', .45)
    GD = mat('accent_gold', '#f2b632', .25, .7)
    WH = mat('light_fur', '#fbfbf7', .9)
    BK = mat('dark_lion', '#151515', .4)
    GN = mat('accent_green', '#2fa65a', .45)
    MR = mat('metal_mirror', '#e6edf5', .05, 1)
    head = sphere(.85, (0, 0, 1.0), scale=(1, .92, .9), m=RD, p=p, seg=64, ring=32)
    # forehead band + horn + mirror
    torus(.62, .06, (0, -.18, 1.32), rot=(1.25, 0, 0), m=GD, p=p)
    horn = cone(.12, .45, (0, -.2, 1.85), rot=(-.3, 0, 0), m=GN, p=p, n=24, smooth=True)
    cyl(.16, .03, (0, -.8, 1.25), rot=(math.pi/2 - .25, 0, 0), m=MR, p=p, n=40)
    torus(.16, .025, (0, -.8, 1.25), rot=(math.pi/2 - .25, 0, 0), m=GD, p=p)
    for s in (-1, 1):
        eb = sphere(.24, (s*.36, -.62, 1.08), scale=(1, .7, 1), m=mat('light_eye', '#ffffff', .2), p=p)
        sphere(.13, (s*.36, -.78, 1.06), scale=(1, .5, 1), m=BK, p=p)
        sphere(.04, (s*.32, -.86, 1.12), m=mat('light_glint', '#ffffff', .1, emit=4), p=p)
        lid = sphere(.26, (s*.36, -.6, 1.12), scale=(1, .7, .6), m=GD, p=p)
        # ears
        e = sphere(.2, (s*.78, -.1, 1.45), scale=(.5, .9, 1.1), m=RD, p=p)
        # cheek pompoms
        for k in range(6):
            sphere(.09, (s*(.55 + .05*k), -.55 + .06*k, .7 + .04*k), m=WH, p=p, seg=16, ring=10)
    # brows of white fur
    rnd = random.Random(3)
    for i in range(26):
        x = -.62 + i*.05
        sphere(.08 + rnd.uniform(0, .03), (x, -.68 + abs(x)*.25, 1.38 + rnd.uniform(-.02, .03) - abs(x)*.1), m=WH, p=p, seg=16, ring=10)
    # muzzle + mouth
    sphere(.3, (0, -.82, .78), scale=(1.4, .7, .6), m=RD, p=p)
    sphere(.12, (0, -1.02, .86), scale=(1.3, .8, .8), m=BK, p=p)
    jaw = sphere(.55, (0, -.42, .42), scale=(1.1, 1, .45), m=RD, p=p)
    sphere(.4, (0, -.55, .55), scale=(1.1, .8, .28), m=BK, p=p)
    for s in (-1, 1):
        for k in range(3):
            cone(.05, .12, (s*(.12 + .12*k), -.88 + .1*k, .62), rot=(math.pi, 0, 0), m=WH, p=p, n=8, smooth=True)
    # beard
    for i in range(14):
        x = -.45 + i*.07
        sphere(.07, (x, -.75 + abs(x)*.4, .3 + rnd.uniform(-.03, .03)), m=WH, p=p, seg=16, ring=10)
    # back fur mane
    for i in range(40):
        a = rnd.uniform(0, 2*math.pi); z = rnd.uniform(.4, 1.6)
        r = .85*math.sqrt(max(0, 1 - ((z - 1)/.9)**2)) + .05
        if math.sin(a) < -.3: continue
        sphere(.1, (math.cos(a)*r, math.sin(a)*r*.92 + .1, z), m=WH if i % 3 else GD, p=p, seg=16, ring=10)
    return p

def tennis():
    p = empty('tennis')
    FR = mat('dark_frame', '#1f2a44', .35)
    ST = mat('light_strings', '#f2f2ee', .5)
    GR = mat('light_grip', '#f7f7f5', .8)
    BL = mat('accent_ball', '#d7f046', .9)
    SM = mat('light_seam', '#ffffff', .8)
    c = Vector((0, 0, 1.25))
    t = torus(.4, .035, c, rot=(math.pi/2, 0, 0), m=FR, p=p, maj=64, mn=12); t.scale = (.78, 1, 1.0)
    for i in range(-6, 7):
        x = i*.05
        h = 1.0*math.sqrt(max(0, 1 - (x/(.78*.4))**2))*.4
        if h > 0: cyl(.004, 2*h, c + Vector((x, 0, 0)), m=ST, p=p, n=6)
    for i in range(-8, 9):
        z = i*.045
        w = .78*.4*math.sqrt(max(0, 1 - (z/.4)**2))
        if w > 0: cyl(.004, 2*w, c + Vector((0, 0, z)), rot=(0, math.pi/2, 0), m=ST, p=p, n=6)
    for s in (-1, 1):
        a = cyl(.03, .42, c + Vector((s*.1, 0, -.55)), m=FR, p=p, n=16); point_to(a, Vector((s*.22, 0, 1)))
    cyl(.035, .25, c + Vector((0, 0, -.82)), m=FR, p=p, n=16)
    cyl(.052, .55, c + Vector((0, 0, -1.15)), m=GR, p=p, n=8)
    cyl(.058, .05, c + Vector((0, 0, -1.43)), m=FR, p=p, n=8)
    b = sphere(.17, (.45, -.25, .35), m=BL, p=p, seg=48, ring=24)
    pts = []
    for k in range(41):
        u = 2*math.pi*k/40
        x = math.cos(u) + .5*math.cos(3*u)*.0
        d = Vector((math.cos(u)*.8, math.sin(u)*.8, .45*math.sin(2*u)))  # tennis seam approx
        pts.append(tuple(Vector((.45, -.25, .35)) + d.normalized()*.172))
    curve_obj('seam', pts, [1]*len(pts), .008, SM, p, closed=True, poly=True)
    return p

def dumbbell():
    p = empty('lifting')
    HX = mat('dark_rubber', '#1b1c1f', .6)
    CH = mat('metal_chrome', '#c9ccd2', .2, 1)
    for s in (-1, 1):
        h = cyl(.32, .32, (s*.55, 0, .32), rot=(0, math.pi/2, 0), m=HX, p=p, n=6, smooth=False)
        bev = h.modifiers.new('b', 'BEVEL'); bev.width = .03; bev.segments = 3
        cyl(.12, .04, (s*.36, 0, .32), rot=(0, math.pi/2, 0), m=CH, p=p, n=32)
        cyl(.14, .02, (s*.72, 0, .32), rot=(0, math.pi/2, 0), m=CH, p=p, n=32)
    cyl(.06, .7, (0, 0, .32), rot=(0, math.pi/2, 0), m=CH, p=p, n=32)
    for k in range(9):
        torus(.062, .006, (-.2 + k*.05, 0, .32), rot=(0, math.pi/2, 0), m=CH, p=p, maj=24, mn=4)
    return p

def camera():
    p = empty('film')
    BD = mat('dark_body', '#202227', .45)
    BD2 = mat('dark_body2', '#33363d', .5)
    LN = mat('dark_glass', '#0a0d12', .02)
    RG = mat('metal_ring', '#8b9099', .3, .9)
    RC = mat('accent_rec', '#ff2d2d', .3, emit=3)
    SC = mat('accent_screen', '#3b82f6', .2, emit=1.2)
    rb((.7, .5, .55), (0, 0, .55), BD, p, lv=2)
    rb((.36, .5, .14), (-.05, 0, .92), BD2, p, lv=1)   # top plate
    cyl(.035, .5, (-.05, 0, 1.06), rot=(math.pi/2, 0, 0), m=BD2, p=p)  # handle
    for x in (-.22, .12): cyl(.03, .1, (x, 0, 1.0), m=BD2, p=p)
    # lens
    for k, (r, l) in enumerate(((.2, .12), (.18, .2), (.19, .08), (.17, .18))):
        x = .35 + sum(v[1] for v in ((.2, .12), (.18, .2), (.19, .08), (.17, .18))[:k]) + l/2
        cyl(r, l, (x, 0, .55), rot=(0, math.pi/2, 0), m=RG if k % 2 else BD, p=p, n=40)
    cyl(.15, .02, (.94, 0, .55), rot=(0, math.pi/2, 0), m=LN, p=p, n=40)
    # matte box
    mb = rb((.12, .62, .5), (1.02, 0, .55), BD2, p, lv=1)
    # monitor on arm
    cyl(.02, .3, (-.2, .3, 1.0), rot=(0, 0, 0), m=BD2, p=p)
    rb((.04, .34, .24), (-.25, .42, 1.2), BD, p, lv=1)
    rb((.005, .3, .2), (-.278, .42, 1.2), SC, p, lv=0, cuts=0)
    sphere(.025, (.1, -.26, .75), m=RC, p=p)
    # tripod head
    cyl(.12, .1, (0, 0, .23), m=BD2, p=p)
    for k in range(3):
        a = k*2*math.pi/3
        l = cyl(.025, .3, (math.cos(a)*.08, math.sin(a)*.08, .06), m=BD2, p=p); point_to(l, Vector((math.cos(a), math.sin(a), -1.6)))
    return p

def plane():
    p = empty('travel')
    WH = mat('light_plane', '#f4f5f7', .35)
    BL = mat('accent_plane', '#ff6b2c', .4)
    WN = mat('dark_window', '#1c2533', .1)
    f = sphere(.32, (0, 0, .8), scale=(3.1, 1, 1), m=WH, p=p, seg=48, ring=24)
    for v in f.data.vertices:
        if v.co.x < 0: v.co.z += .35*((-v.co.x/.32)**2)/9.6*3  # tail tilts up
    sphere(.2, (.85, 0, .8), scale=(.9, 1.2, .9), m=WN, p=p).scale = (.5, 1.15, .7)
    for s in (-1, 1):
        w = rb((.5, 1.0, .06), (.05, s*.62, .7), WH, p, lv=2, rot=(0, 0, s*-.25))
        rb((.22, .45, .04), (-.85, s*.25, 1.05), WH, p, lv=2, rot=(0, 0, s*-.3))
        eng = cyl(.1, .28, (.18, s*.55, .58), rot=(0, math.pi/2, 0), m=BL, p=p, n=24)
        for k in range(6): sphere(.04, (.55 - k*.18, s*.3, .88), scale=(.8, .3, 1), m=WN, p=p)
    rb((.35, .05, .4), (-.85, 0, 1.25), BL, p, lv=2, rot=(0, -.35, 0))
    rb((1.6, .04, .05), (0, -.322, .75), BL, p, lv=1, cuts=0)
    rb((1.6, .04, .05), (0, .322, .75), BL, p, lv=1, cuts=0)
    return p

def brain():
    p = empty('neuroscience')
    PK = mat('skin_brain', '#ec9fae', .5, sss=.3)
    PK2 = mat('skin_brain2', '#c9707f', .6)
    rnd = random.Random(7)
    parts = []
    for s in (-1, 1):
        C = Vector((s*.27, 0, .95)); Rr = Vector((.3, .62, .46))
        sphere(1, C, scale=tuple(Rr), m=PK, p=p, seg=64, ring=40)
        def surf(th, ph, lift=1.012):
            n = Vector((math.sin(th)*math.cos(ph), math.sin(th)*math.sin(ph), math.cos(th)))
            return C + Vector((n.x*Rr.x*s, n.y*Rr.y, n.z*Rr.z))*lift
        # wavy, roughly parallel gyri lines, broken into segments
        for bi, th0 in enumerate([.36, .58, .8, 1.02, 1.24, 1.46, 1.68, 1.9, 2.12]):
            f1 = rnd.uniform(4.5, 6.5); f2 = rnd.uniform(9, 13); q1 = rnd.uniform(0, 6.3); q2 = rnd.uniform(0, 6.3)
            cuts = sorted(rnd.uniform(-1.0, 1.0) for _ in range(2))
            spans = [(-1.4, cuts[0] - .07), (cuts[0] + .07, cuts[1] - .07), (cuts[1] + .07, 1.4)]
            for a0, a1 in spans:
                if a1 - a0 < .2: continue
                n = max(5, int((a1 - a0)*16)); pts = []
                for i in range(n + 1):
                    ph = a0 + (a1 - a0)*i/n
                    th = th0 + .05*math.sin(f1*ph + q1) + .025*math.sin(f2*ph + q2)
                    pts.append(tuple(surf(th, ph)))
                parts.append(curve_obj('gy', pts, [1]*len(pts), .015, PK2, p, res=4))
    for s in (-1, 1):
        T = Vector((s*.29, -.2, .64)); TR = Vector((.2, .38, .2))
        sphere(1, T, scale=tuple(TR), m=PK, p=p, seg=40, ring=24)
        for zz in (-.25, .25):
            pts = []
            for i in range(13):
                ph = -1.2 + 2.4*i/12; th = math.pi/2 + zz + .08*math.sin(6*ph + s)
                n = Vector((math.sin(th)*math.cos(ph), math.sin(th)*math.sin(ph), math.cos(th)))
                pts.append(tuple(T + Vector((n.x*TR.x*s, n.y*TR.y, n.z*TR.z))*1.015))
            curve_obj('tg', pts, [1]*13, .013, PK2, p, res=4)
    # longitudinal fissure: the hemispheres just touch; cerebellum with folia, stem
    cb = Vector((0, .5, .58))
    sphere(1, cb, scale=(.4, .24, .2), m=PK, p=p, seg=48, ring=24)
    for k in range(5):
        z = -.13 + k*.065; r = math.sqrt(max(.0, 1 - (z/.2)**2))
        o = torus(.4*r + .004, .012, cb + Vector((0, 0, z)), m=PK2, p=p, maj=48, mn=6); o.scale = (1, .6, 1)
    cyl(.09, .42, (0, .32, .38), rot=(-.45, 0, 0), m=PK, p=p, n=24)
    return p

CAMDIR = {'riding': (.25, -1.0, .3), 'neuroscience': (1.0, -.55, .35), 'guzheng': (.3, -1.0, .6)}
BUILD = [motorcycle, drone, guzheng, lion, tennis, dumbbell, camera, plane, brain]

if __name__ == '__main__':
    reset()
    roots = []
    for i, f in enumerate(BUILD):
        r = f()
        roots.append(r)
    if '--render' in sys.argv:
        only = sys.argv[sys.argv.index('--only')+1].split(',') if '--only' in sys.argv else [r.name for r in roots]
        for r in roots:
            for o in r.children_recursive: o.hide_render = r.name not in only
        for r in roots:
            if r.name not in only: continue
            for o in roots:
                for c in o.children_recursive: c.hide_render = o is not r
            # frame object
            pts = [c.matrix_world @ Vector(b) for c in r.children_recursive if c.type == 'MESH' for b in c.bound_box]
            mn = Vector((min(v.x for v in pts), min(v.y for v in pts), min(v.z for v in pts)))
            mx = Vector((max(v.x for v in pts), max(v.y for v in pts), max(v.z for v in pts)))
            ctr = (mn + mx)/2; size = (mx - mn).length
            cam = ctr + Vector(CAMDIR.get(r.name, (.55, -1.0, .45))).normalized()*size*1.6
            setup_render(f'/mnt/project-files/portfolio/renders/h_{r.name}.png', tuple(cam), tuple(ctr), lens=50, res=(560, 460), samples=16, bg='#1b2433')
            bpy.ops.render.render(write_still=True)
            for c in bpy.context.scene.objects:
                if c.type == 'CAMERA' or c.type == 'LIGHT': bpy.data.objects.remove(c)
    if '--out' in sys.argv:
        apply_all(); export(sys.argv[sys.argv.index('--out')+1])
