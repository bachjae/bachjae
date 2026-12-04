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

def motorcycle():
    p = empty('riding')
    BL = mat('accent_yamaha_blue', '#1d4fd8', .3)
    WH = mat('light_fairing', '#f3f4f6', .35)
    BK = mat('dark_tire', '#141518', .7)
    GR = mat('dark_frame', '#2b2e35', .5)
    MT = mat('metal_chrome', '#c9ccd2', .2, 1)
    GLS = mat('dark_screen', '#18212c', .05)
    LT = mat('light_lamp', '#fffbe8', .2, emit=3)
    wheel(p, (1.25, 0, .55), .55, .24, BK, GR, MT)
    wheel(p, (-1.15, 0, .56), .56, .3, BK, GR, MT)
    prof = [(1.36, 1.22), (1.18, 1.06), (.8, .98), (.66, .58), (.2, .4), (-.3, .42), (-.5, .62), (-.55, .98),
            (-.95, 1.2), (-1.38, 1.44), (-1.25, 1.52), (-.75, 1.42), (-.22, 1.36), (.2, 1.56), (.58, 1.52), (.88, 1.5), (1.15, 1.38)]
    def wf(x, z):
        if x < -.4: return .2 + .25*max(0, (x + 1.4))/1.0
        if x > .75: return .36 - .2*(x - .75)/.65
        return .38 if z > .9 else .32
    profile_solid(prof, wf, BL, p, name='fairing')
    # white racing panels + number board feel
    for s_ in (-1, 1):
        tb((.7, .03, .12), (.1, s_*.34, .78), WH, p, fz=.4, dz=.18, lv=1, cuts=1)
        tb((.45, .03, .06), (-.95, s_*.25, 1.32), WH, p, fz=.5, dz=.1, lv=1, cuts=1, rot=(0, .3, 0))
        sphere(.06, (1.3, s_*.1, 1.17), scale=(.5, 1.5, .5), m=LT, p=p)
        sphere(.05, (.92, s_*.34, 1.55), scale=(1.2, 1.3, .6), m=GR, p=p)
        f = cyl(.035, .95, (1.1, s_*.17, .98), rot=(0, -.33, 0), m=MT, p=p, n=16)
    tb((.36, .5, .04), (.98, 0, 1.53), GLS, p, fy=.6, rot=(0, -.6, 0), lv=2, cuts=1)
    tb((.6, .5, .1), (-.42, 0, 1.4), BK, p, fy=.9, by=.75, lv=2, rot=(0, .06, 0))
    sphere(.045, (-1.36, 0, 1.47), scale=(.4, 2.4, .6), m=mat('accent_tail', '#ff3b30', .3, emit=2), p=p)
    cyl(.075, .5, (-.62, -.28, .58), rot=(0, math.pi/2 - .3, 0), m=MT, p=p, n=24)
    rb((.9, .07, .1), (-.62, .2, .58), GR, p, rot=(0, -.05, 0))
    cyl(.022, .55, (.86, 0, 1.42), rot=(math.pi/2, 0, 0), m=GR, p=p)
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

def guzheng():
    p = empty('guzheng')
    WD = mat('wood_paulownia', '#8a4b2a', .45)
    WD2 = mat('wood_dark', '#4b2616', .5)
    ST = mat('metal_string', '#d8c28a', .3, .8)
    BR = mat('light_bridge', '#f4efe6', .35)
    RD = mat('accent_red', '#b3262d', .4)
    L = 2.6
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, .25))
    o = bpy.context.object; o.scale = (L, .52, .16); bpy.ops.object.transform_apply(scale=True)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=8, use_grid_fill=True)
    for v in bm.verts:
        t = v.co.x/(L/2)
        if v.co.z > 0: v.co.z += .1*(1 - t*t) - .1*(v.co.y/.26)**2
        v.co.y *= 1 - .12*(t + 1)/2   # narrows towards the far end
    bm.to_mesh(o.data); bm.free(); sub(o, 2); finish(o, WD, p)
    for x in (-L/2 + .12, L/2 - .12):
        rb((.2, .54, .08), (x, 0, .41), WD2, p, lv=2)
    n = 21
    for i in range(n):
        y = -.2 + .4*i/(n-1)
        k = 1 - .12*.5
        cyl(.0022, L - .3, (0, y*.94, .44), rot=(0, math.pi/2, 0), m=ST, p=p, n=6)
        bx = -.6 + .9*(i/(n-1))  # diagonal line of bridges
        z = .25 + .07 + .1*(1 - (bx/(L/2))**2)
        tb((.05, .012, .06), (bx, y*.94, z + .05), BR, p, fz=.3, lv=1, cuts=0)
    # decorative end with red tassel
    sphere(.05, (-L/2 - .06, 0, .3), m=RD, p=p)
    for k in range(5):
        cyl(.008, .3, (-L/2 - .06, -.02 + .01*k, .12), m=RD, p=p, n=6)
    # carved motif panel
    rb((.35, .3, .015), (L/2 - .45, 0, .39), WD2, p, lv=1, rot=(0, -.08, 0))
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
    PK = mat('skin_brain', '#e89aa8', .5, sss=.3)
    PK2 = mat('skin_brain2', '#e58fa1', .6)
    for s in (-1, 1):
        h = sphere(.62, (s*.26, 0, .95), scale=(.48, 1, .74), m=PK, p=p, seg=96, ring=64)
        tx = bpy.data.textures.new('gyri', 'VORONOI'); tx.distance_metric = 'DISTANCE'; tx.color_mode = 'INTENSITY'; tx.noise_scale = .22; tx.noise_intensity = 1.0
        tx.weight_1 = -1; tx.weight_2 = 1
        d = h.modifiers.new('d', 'DISPLACE'); d.texture = tx; d.strength = .12; d.mid_level = 0
        sub(h, 1)
    for s in (-1, 1):
        t = sphere(.3, (s*.3, -.18, .62), scale=(.6, 1.3, .55), m=PK, p=p, seg=48, ring=24)
    sphere(.34, (0, .5, .55), scale=(1.2, .7, .55), m=PK2, p=p, seg=48, ring=24)
    cyl(.1, .4, (0, .3, .35), rot=(-.4, 0, 0), m=PK2, p=p, n=24)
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
