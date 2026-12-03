"""Drawn-look helpers shared by the OMEGA v3+ scripts: cel paint from one painted key direction, inverted-hull ink,
and cage modelling helpers so characters get designed shapes instead of plain primitives."""
import math
import bpy, bmesh
from mathutils import Vector

KEY = tuple(Vector((-0.45, -0.55, 0.7)).normalized())
SHADOW_TINT = (0.58, 0.55, 0.74)


def _em_mat(name, rgba):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; [n.remove(x) for x in list(n)]
    e = n.new('ShaderNodeEmission'); e.inputs['Color'].default_value = rgba
    o = n.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0], o.inputs[0])
    return m


def ink_material(rgba=(0.035, 0.022, 0.016, 1)):
    m = _em_mat('ink_line', rgba); m.use_backface_culling = True
    return m


def toon(name, base, thr=-0.15, key=KEY, tint=SHADOW_TINT, mid_gap=0.5):
    """base: linear RGBA. Shade where dot(normal, key) < thr."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links; [N.remove(x) for x in list(N)]
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); L.new(em.outputs[0], out.inputs[0])
    geo = N.new('ShaderNodeNewGeometry')
    dot = N.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = key
    L.new(geo.outputs['Normal'], dot.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; mr.inputs['From Max'].default_value = 1
    L.new(dot.outputs['Value'], mr.inputs['Value'])
    ramp = N.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
    E = ramp.color_ramp.elements; E[0].position = 0; E[1].position = 0.5 + thr * 0.5
    L.new(mr.outputs['Result'], ramp.inputs[0])
    # three painted values: shade, mid and light. The middle band lets the faceted folds read as planes.
    ramp.color_ramp.elements.new(min(0.98, 0.5 + (thr + mid_gap) * 0.5))
    E = ramp.color_ramp.elements
    sh = (base[0] * tint[0], base[1] * tint[1], base[2] * tint[2], 1)
    md = tuple(b_ * 0.86 + 0.0 for b_ in base[:3]) + (1,)
    E[0].color = sh; E[1].color = md; E[2].color = base
    L.new(ramp.outputs['Color'], em.inputs['Color'])
    return m


def hull(o, ink, w):
    me = o.data
    if ink.name not in [x.name for x in me.materials if x]: me.materials.append(ink)
    s = o.modifiers.new('ink', 'SOLIDIFY')
    s.thickness = w / max(1e-4, max(o.scale)); s.offset = 1.0; s.use_flip_normals = True; s.use_rim = False
    s.material_offset = len(me.materials) - 1; s.use_quality_normals = True
    return s


def mesh_from_bm(name, bm, mat=None, smooth=True, subsurf=0):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    for p in me.polygons: p.use_smooth = smooth
    if subsurf:
        m = o.modifiers.new('sub', 'SUBSURF'); m.levels = subsurf; m.render_levels = subsurf
    return o


def sculpt_sphere(name, r, fn, mat=None, seg=64, rings=48):
    """A UV sphere whose vertices are moved by fn(Vector) -> Vector: the way to design a head shape in code."""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    for v in bm.verts: v.co = fn(v.co.copy())
    return mesh_from_bm(name, bm, mat)


def cage(name, verts, faces, mat=None, subsurf=2, crease=None):
    """A hand-placed low-poly cage smoothed by subdivision: wedges, slabs and tapered forms with soft edges."""
    bm = bmesh.new(); vs = [bm.verts.new(v) for v in verts]
    for f in faces: bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_from_bm(name, bm, mat, subsurf=subsurf)


def tapered_box(name, w0, d0, w1, d1, h, mat=None, subsurf=2, shear=(0, 0)):
    """Bottom (w0 x d0) at z=0, top (w1 x d1) at z=h, top shifted by shear: noses, brows, boots, limbs."""
    sx, sy = shear
    v = [(-w0 / 2, -d0 / 2, 0), (w0 / 2, -d0 / 2, 0), (w0 / 2, d0 / 2, 0), (-w0 / 2, d0 / 2, 0),
         (-w1 / 2 + sx, -d1 / 2 + sy, h), (w1 / 2 + sx, -d1 / 2 + sy, h), (w1 / 2 + sx, d1 / 2 + sy, h), (-w1 / 2 + sx, d1 / 2 + sy, h)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return cage(name, v, f, mat, subsurf)


def prism(name, rings, sides=9, mat=None, jitter=0.0, seed=1, smooth_angle=22.0, scale_y=1.0, cap=True):
    """A faceted tube from rings [(z, rx[, ry, cx, cy])...]; jitter breaks each ring into uneven planes like the folds
    on the Nils Brack sheet. Flat facets, crisp edges."""
    import random
    rnd = random.Random(seed)
    bm = bmesh.new(); loops = []
    for ring in rings:
        z, rx = ring[0], ring[1]
        ry = ring[2] if len(ring) > 2 else rx * scale_y
        cx = ring[3] if len(ring) > 3 else 0.0; cy = ring[4] if len(ring) > 4 else 0.0
        lp = []
        for k in range(sides):
            a = 2 * math.pi * (k + 0.5) / sides
            j = 1 + jitter * (rnd.random() * 2 - 1)
            lp.append(bm.verts.new((cx + rx * j * math.cos(a), cy + ry * j * math.sin(a), z + jitter * 0.3 * rx * (rnd.random() * 2 - 1))))
        loops.append(lp)
    for a_, b_ in zip(loops, loops[1:]):
        for k in range(sides):
            bm.faces.new((a_[k], a_[(k + 1) % sides], b_[(k + 1) % sides], b_[k]))
    if cap:
        bm.faces.new(list(reversed(loops[0]))); bm.faces.new(loops[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    import kit
    return kit.from_bm(name, bm, mat, smooth_angle=smooth_angle)
