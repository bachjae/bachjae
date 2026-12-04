import bpy, bmesh, math, random
from mathutils import Vector, Euler

MATS = {}
def lin(h):
    h = h.lstrip('#'); out = []
    for i in (0, 2, 4):
        c = int(h[i:i+2], 16) / 255
        out.append(c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4)
    return out

def mat(name, color, rough=0.6, metal=0.0, emit=0.0, sss=None):
    """Material names start with a role prefix (light_, dark_, accent_, skin_, hair_, metal_, wood_)
    so the site can swap in toon/ink shading by role."""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*lin(color), 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (1.0, .35, .2)
        b.inputs['Subsurface Scale'].default_value = .08
    if emit:
        b.inputs['Emission Color'].default_value = (*lin(color), 1)
        b.inputs['Emission Strength'].default_value = emit
    MATS[name] = m; return m

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()

def finish(o, m=None, parent=None, smooth=True, angle=0.7):
    if m is not None:
        o.data.materials.clear(); o.data.materials.append(m)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.context.view_layer.objects.active = o
    if smooth:
        try: bpy.ops.object.shade_smooth_by_angle(angle=angle)
        except Exception: bpy.ops.object.shade_smooth()
    else:
        bpy.ops.object.shade_flat()
    if parent is not None:
        o.parent = parent
    return o

def sphere(r, loc, scale=(1,1,1), m=None, p=None, seg=32, ring=20, smooth=True):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=ring)
    o = bpy.context.object; o.scale = scale; return finish(o, m, p, smooth)

def cyl(r, depth, loc, rot=(0,0,0), scale=(1,1,1), m=None, p=None, n=32, r2=None, smooth=True):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=n)
    else:
        bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=depth, location=loc, rotation=rot, vertices=n)
    o = bpy.context.object; o.scale = scale; return finish(o, m, p, smooth)

def cone(r, depth, loc, rot=(0,0,0), m=None, p=None, n=6, smooth=False, r2=0):
    bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=depth, location=loc, rotation=rot, vertices=n)
    return finish(bpy.context.object, m, p, smooth)

def cube(size, loc, rot=(0,0,0), m=None, p=None, bevel=0.0, seg=3, smooth=True):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        md = o.modifiers.new('bev', 'BEVEL'); md.width = bevel; md.segments = seg; md.limit_method = 'ANGLE'
    return finish(o, m, p, smooth)

def torus(R, r, loc, rot=(0,0,0), scale=(1,1,1), m=None, p=None, maj=48, mn=12):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=maj, minor_segments=mn)
    o = bpy.context.object; o.scale = scale; return finish(o, m, p, True)

def empty(name, loc=(0,0,0)):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.location = loc; return o

def point_to(o, direction):
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0,0,1)).rotation_difference(Vector(direction).normalized())

def apply_all():
    for o in bpy.context.scene.objects:
        if o.type != 'MESH': continue
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        for md in list(o.modifiers):
            try: bpy.ops.object.modifier_apply(modifier=md.name)
            except Exception as e: print('mod fail', o.name, md.name, e)

def export(path):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=False, export_apply=True, export_yup=True)

def setup_render(path, cam_loc, target, lens=50, res=(720, 900), samples=24, bg='#2a2a2e'):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.device = 'CPU'
    try: sc.cycles.use_denoising = True
    except Exception: pass
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = path
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (*lin(bg), 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
    cam = bpy.data.cameras.new('cam'); cam.lens = lens
    co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); co.location = cam_loc
    d = Vector(target) - Vector(cam_loc); co.rotation_mode = 'QUATERNION'
    co.rotation_quaternion = d.to_track_quat('-Z', 'Y'); sc.camera = co
    for name, loc, e, size in [('key', (3, -4, 6), 900, 3), ('fill', (-4, -3, 3), 300, 4), ('rim', (0, 4, 5), 600, 3)]:
        L = bpy.data.lights.new(name, 'AREA'); L.energy = e; L.size = size
        lo = bpy.data.objects.new(name, L); sc.collection.objects.link(lo); lo.location = loc
        lo.rotation_mode = 'QUATERNION'; lo.rotation_quaternion = (Vector((0, 0, 1.2)) - Vector(loc)).to_track_quat('-Z', 'Y')
    return co
