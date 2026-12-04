import sys, math, random
sys.path.insert(0, '/mnt/project-files/portfolio/blender')
from lib import *
import bpy, bmesh
from mathutils import Vector, Matrix, Quaternion

def sub(o, lv=2):
    m = o.modifiers.new('sub', 'SUBSURF'); m.levels = lv; m.render_levels = lv; return o

def curve_obj(name, pts, radii, bevel, m, p, res=12, closed=False, poly=False):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = bevel; cu.bevel_resolution = 4; cu.resolution_u = res; cu.use_fill_caps = True
    sp = cu.splines.new('POLY' if poly else 'BEZIER')
    if poly:
        sp.points.add(len(pts)-1)
        for i, (q, r) in enumerate(zip(pts, radii)):
            sp.points[i].co = (*q, 1); sp.points[i].radius = r
    else:
        sp.bezier_points.add(len(pts)-1)
        for i, (q, r) in enumerate(zip(pts, radii)):
            bp = sp.bezier_points[i]; bp.co = q; bp.radius = r
            bp.handle_left_type = bp.handle_right_type = 'AUTO'
    sp.use_cyclic_u = closed
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.object
    finish(o, m, p)
    return o

def rrect(cx, cy, cz, w, h, r, n=6):
    pts = []
    for (sx, sy, a0) in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        ccx = cx + sx*(w/2 - r); ccz = cz + sy*(h/2 - r)
        for k in range(n+1):
            a = math.radians(a0 + 90*k/n)
            pts.append((ccx + r*math.cos(a), cy, ccz + r*math.sin(a)))
    return pts

def build():
    SK = mat('skin_face', '#f2c7a5', 0.5, sss=.25)
    CH = mat('skin_cheek', '#efb397', 0.55)
    HR = mat('hair_silver', '#cfd2d8', 0.35)
    HD = mat('hair_shadow', '#9fa3ab', 0.45)
    BR = mat('hair_brow', '#6d7078', 0.6)
    DN = mat('dark_denim', '#25385f', 0.85)
    DN2 = mat('dark_denim_seam', '#1c2b4b', 0.85)
    ST = mat('light_stitch', '#eef0f2', 0.7)
    TE = mat('light_tee', '#f5f5f3', 0.75)
    WH = mat('light_sclera', '#fbfbfa', 0.25)
    IR = mat('dark_iris', '#3a2618', 0.2)
    PU = mat('dark_pupil', '#0b0b0c', 0.1)
    GL = mat('dark_glasses', '#121315', 0.22)
    LP = mat('skin_mouth', '#b8645a', 0.5)
    MT = mat('metal_button', '#c2c5ca', 0.25, 0.9)
    SPC = mat('light_glint', '#ffffff', 0.1, emit=4)
    root = empty('jae')
    H = Vector((0, 0, 3.1))   # head centre

    # ---------- body (bust) ----------
    def shell(size, loc, top_scale, m, lv=3):
        o = cube(size, loc, m=m, p=root)
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
        hz = size[2]/2
        for v in bm.verts:
            t = (v.co.z + hz)/(2*hz)
            k = 1 - (1-top_scale)*max(0, t-.55)/.45
            k *= 1 - .07*max(0, .35 - t)/.35          # a little waist
            v.co.x *= k
            if t > .8: v.co.y *= 1 - .15*(t-.8)/.2
            if t > .55:                                # sloped shoulders, not a box
                xn = min(1, abs(v.co.x)/(size[0]/2*top_scale))
                v.co.z -= .5*((t - .55)/.45)*xn**2.4
        bm.to_mesh(o.data); bm.free()
        sub(o, 2); apply_mod(o)
        for pl in o.data.polygons: pl.use_smooth = True
        return o
    def apply_mod(o):
        bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
        for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
    jk = shell((2.45, 1.4, 2.3), (0, .1, .95), .72, DN)
    def surf(x, z, off=.0, obj=jk):
        for k in range(30):
            ok, loc, nrm, _ = obj.ray_cast(Vector((x, -6, z - .03*k)) - obj.location, Vector((0, 1, 0)))
            if ok: break
        assert ok, (x, z)
        return (loc + obj.location + nrm*off), nrm
    # tee panel in the open front
    tp = []
    for z in [2.08, 1.8, 1.4, 1.0, .6, .25, .02]:
        w = .3 if z > 1.9 else .36
        tp.append((w, z))
    bm = bmesh.new()
    rows = []
    for w, z in tp:
        row = []
        for k in range(9):
            x = -w + 2*w*k/8
            p, n = surf(x, z, .02); row.append(bm.verts.new(p))
        rows.append(row)
    for i in range(len(rows)-1):
        for k in range(8): bm.faces.new((rows[i][k], rows[i][k+1], rows[i+1][k+1], rows[i+1][k]))
    me = bpy.data.meshes.new('tee'); bm.to_mesh(me); bm.free()
    tee = bpy.data.objects.new('tee', me); bpy.context.collection.objects.link(tee)
    sl = tee.modifiers.new('s', 'SOLIDIFY'); sl.thickness = .03
    finish(tee, TE, root)
    # neckline of tee
    curve_obj('collar_tee', [tuple(surf(-.3, 2.08, .04)[0]), (0, -.62, 1.9), tuple(surf(.3, 2.08, .04)[0])], [1, 1, 1], .05, TE, root)
    for s in (-1, 1):
        # lapel / placket edge bands
        pts = [tuple(surf(s*x, z, .045)[0]) for x, z in ((.32, 2.12), (.38, 1.8), (.4, 1.2), (.4, .6), (.4, -.2))]
        curve_obj('placket', pts, [1.1, 1, 1, 1, 1], .07, DN2, root)
        st = [tuple(surf(s*x, z, .09)[0]) for x, z in ((.52, 2.0), (.54, 1.6), (.54, 1.0), (.54, .4), (.54, -.2))]
        curve_obj('st', st, [1]*5, .012, ST, root)
        # collar wings
        # chest pocket: patch + flap conforming to chest
        cx = s*.64
        for (x0, z0, x1, z1) in ((cx+.17, 1.42, cx+.17, 1.0), (cx+.17, 1.0, cx-.17, 1.0), (cx-.17, 1.0, cx-.17, 1.42)):
            pts = [tuple(surf(x0 + (x1-x0)*t/6, z0 + (z1-z0)*t/6, .05)[0]) for t in range(7)]
            curve_obj('st', pts, [1]*7, .012, ST, root, poly=True)
        fc, fn = surf(cx, 1.46, .035)
        fo = cube((.4, .07, .16), tuple(fc), m=DN2, p=root); sub(fo, 2)
        fo.rotation_mode = 'QUATERNION'; fo.rotation_quaternion = Vector((0, -1, 0)).rotation_difference(fn)
        bp, bn = surf(cx, 1.42, .12)
        sphere(.05, tuple(bp), scale=(1, .5, 1), m=MT, p=root)
        # arm hanging, slightly angled out
        sh = Vector((s*1.0, .14, 1.38)); el = Vector((s*1.18, .2, -.02))
        a = cyl(.37, (el-sh).length, (sh+el)/2, m=DN, p=root, n=40, r2=.33); point_to(a, el-sh)
        sphere(.37, tuple(sh), scale=(1, 1, .9), m=DN, p=root, seg=40, ring=20)
        sphere(.33, tuple(el), m=DN, p=root, seg=40, ring=20)
        rg = torus(.34, .028, tuple(el + (sh-el).normalized()*.05), m=ST, p=root, maj=40, mn=8); point_to(rg, el-sh)
    # rolled collar around the neck
    cp = []
    for k in range(13):
        a_ = math.radians(-70 + 320*k/12) if False else math.radians(-60 + 300*k/12)
        cp.append((math.cos(a_ + math.pi/2)*.62*(-1), .05 + math.sin(a_ + math.pi/2)*.5*(-1) + .0, 2.13 + .06*abs(math.sin(a_))))
    cp = [(.5*math.sin(t), .05 - .45*math.cos(t)*(-1), 2.12) for t in [math.radians(x) for x in range(-140, 141, 20)]]
    cp = [(x, .05 + (y - .05)*-1, z) for x, y, z in cp]
    curve_obj('collar', cp, [1.3, 1.2] + [1]*(len(cp)-4) + [1.2, 1.3], .11, DN, root)
    # neck
    cyl(.36, .7, (0, .05, 2.25), m=SK, p=root, n=40, r2=.4)

    # ---------- head ----------
    before = set(bpy.data.objects)
    hd = sphere(1, H, m=SK, p=root, seg=72, ring=40)
    for v in hd.data.vertices:
        x, y, z = v.co
        if z < 0:  # narrow jaw, rounded chin
            k = 1 - .26*(min(1, -z)**1.6); v.co.x *= k; v.co.y *= (1 - .1*(min(1, -z)**2))
        v.co.z *= 1.04
        if y < 0 and abs(z) < .4: v.co.y *= 1.03  # fuller cheeks front
    for s in (-1, 1):
        sphere(.2, H + Vector((s*.98, .05, -.12)), scale=(.45, .7, 1), m=SK, p=root)  # ears
        sphere(.17, H + Vector((s*.5, -.8, -.36)), scale=(1, .5, .7), m=CH, p=root)    # cheek blush
        # eye
        ec = H + Vector((s*.37, -.76, -.02))
        eb = sphere(.21, ec, scale=(1, .8, 1.08), m=WH, p=root, seg=40, ring=24)
        ir = sphere(.135, ec + Vector((s*-.01, -.135, -.01)), scale=(1, .35, 1.1), m=IR, p=root, seg=32, ring=16)
        sphere(.075, ec + Vector((s*-.01, -.18, -.01)), scale=(1, .3, 1.1), m=PU, p=root)
        sphere(.032, ec + Vector((s*-.01 - .05, -.205, .06)), m=SPC, p=root)
        sphere(.014, ec + Vector((s*-.01 + .04, -.205, -.06)), m=SPC, p=root)
        # upper lid
        lid = sphere(.225, ec + Vector((0, .005, .01)), scale=(1.03, .82, 1.1), m=SK, p=root, seg=40, ring=24)
        bm = bmesh.new(); bm.from_mesh(lid.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < .09], context='VERTS'); bm.to_mesh(lid.data); bm.free()
        lid.rotation_euler = (-.15, 0, 0)
        sl = lid.modifiers.new('s', 'SOLIDIFY'); sl.thickness = .02
        curve_obj('lash', [(ec.x - .2, ec.y - .1, ec.z + .08), (ec.x, ec.y - .19, ec.z + .17), (ec.x + .2, ec.y - .1, ec.z + .08)], [1, 1.2, 1], .018, PU, root)
        # brow
        bz = H.z + .3
        curve_obj('brow', [(s*.17, -.9, bz - .02), (s*.38, -.93, bz + .05), (s*.6, -.82, bz + .02)], [1.2, 1.1, .6], .045, BR, root)
        # glasses lens frame
        f = rrect(s*.4, H.y - 1.0, H.z - .02, .62, .44, .1)
        curve_obj('frame', f, [1]*len(f), .028, GL, root, closed=True, poly=True)
        # temple arm
        curve_obj('temple', [(s*.71, -.98, H.z + .1), (s*.98, -.6, H.z + .08), (s*1.02, .1, H.z + .02)], [1, 1, 1], .026, GL, root)
    curve_obj('bridge', [(-.09, -1.02, H.z + .08), (0, -1.05, H.z + .12), (.09, -1.02, H.z + .08)], [1, 1, 1], .026, GL, root)
    sphere(.12, H + Vector((0, -.98, -.25)), scale=(1, .8, .85), m=SK, p=root)  # nose
    # smile
    def hsurf(x, z, off=.0):
        ok, loc, nrm, _ = hd.ray_cast(Vector((x, -6, z)) - hd.location, Vector((0, 1, 0)))
        return tuple(loc + hd.location + nrm*off)
    curve_obj('mouth', [hsurf(-.24, H.z - .5, -.005), hsurf(-.1, H.z - .6, -.008), hsurf(.1, H.z - .6, -.008), hsurf(.24, H.z - .5, -.005)], [.5, 1, 1, .5], .03, LP, root)

    # ---------- hair ----------
    cap = sphere(1.08, H + Vector((0, .08, .08)), m=HR, p=root, seg=64, ring=32)
    bm = bmesh.new(); bm.from_mesh(cap.data)
    kill = [v for v in bm.verts if (v.co.y < -.2 and v.co.z < .62) or (v.co.z < -.55 + .45*max(0, -v.co.y)) or (abs(v.co.x) > .78 and v.co.z < .05 and v.co.y < .35)]
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(cap.data); bm.free()
    sl = cap.modifiers.new('s', 'SOLIDIFY'); sl.thickness = .06
    rnd = random.Random(11)
    C = H + Vector((0, .08, .1))
    def slerp(a, b, t):
        return Quaternion().slerp(a.rotation_difference(b), t) @ a
    def strand(d0, d1, R0, R1, lift, r, flick=Vector((0, 0, 0)), m_=HR, n=5):
        d0 = Vector(d0).normalized(); d1 = Vector(d1).normalized()
        pts = []; rad = []
        for i in range(n):
            t = i/(n-1)
            d = (d0*(1-t) + d1*t).normalized()
            R = R0 + (R1-R0)*t + lift*math.sin(math.pi*min(1, t*1.15))
            pts.append(tuple(C + d*R + flick*(t**2.5))); rad.append(max(.02, (1 - t**1.4)))
        curve_obj('h', pts, rad, r, m_, root, res=8)
    # crown + top: flow from crown outward and down, tips flick up/out a little
    for i in range(46):
        ph = rnd.uniform(0, 2*math.pi); th0 = rnd.uniform(0, .35)
        d0 = Vector((math.sin(th0)*math.cos(ph), math.sin(th0)*math.sin(ph), math.cos(th0)))
        th1 = th0 + rnd.uniform(.65, 1.0)
        if math.sin(ph) < -.5: th1 = min(th1, .75)  # front top stays high (bangs handle forehead)
        d1 = Vector((math.sin(th1)*math.cos(ph), math.sin(th1)*math.sin(ph), math.cos(th1)))
        fl = (d1*.6 + Vector((0, 0, .25)) + Vector((rnd.uniform(-.2, .2), rnd.uniform(-.1, .2), 0)))*rnd.uniform(.25, .5)
        strand(d0, d1, 1.06, 1.12, rnd.uniform(.1, .22), rnd.uniform(.2, .27), fl, HR if i % 5 else HD)
    # sides and back: hug scalp, flow down, tips out
    for i in range(30):
        ph = rnd.uniform(-.25*math.pi, 1.25*math.pi)  # sides + back (y>~-.7)
        d0 = Vector((math.cos(ph)*.8, math.sin(ph)*.8 + .1, .55))
        d1 = Vector((math.cos(ph)*.95, math.sin(ph)*.95 + .1, -.25))
        fl = Vector((math.cos(ph), math.sin(ph), .3))*rnd.uniform(.12, .25)
        strand(d0, d1, 1.08, 1.08, .1, rnd.uniform(.17, .22), fl, HR if i % 4 else HD)
    # bangs: crown -> forehead, parted slightly to Jae's right, tips stop above the brows
    for i in range(11):
        x = -.85 + i*.17 + rnd.uniform(-.03, .03)
        d0 = Vector((x*.5, -.25, 1))
        d1 = Vector((x*.95 + (.15 if x > .15 else -.05), -1, .3 - abs(x)*.25))
        fl = Vector((x*.2, -.12, -.05))
        strand(d0, d1, 1.08, 1.15 + abs(x)*.05, .16, rnd.uniform(.17, .22), fl, HR if i % 3 else HD)
    hp = empty('head', (0, .05, 2.45)); hp.parent = root
    bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - before:
        if o is hp or o.type != 'MESH': continue
        mw = o.matrix_world.copy(); o.parent = hp; o.matrix_world = mw
    return root

if __name__ == '__main__':
    reset(); build()
    if '--render' in sys.argv:
        for name, loc in (('bust_front', (1.4, -9.5, 3.4)), ('bust_side', (-6.5, -6.8, 3.6))):
            setup_render(f'/mnt/project-files/portfolio/renders/{name}.png', loc, (0, 0, 2.55), lens=60, res=(720, 820), samples=24, bg='#1b2433')
            bpy.ops.render.render(write_still=True)
    if '--out' in sys.argv:
        apply_all(); export(sys.argv[sys.argv.index('--out')+1])
