# ----------------------------------------------------------------------------------------------- look-dev pass
# (Caesar 28 Nov: "each texture needs a blender visual upgrade"). HOST_RENDER_RULES 7.9-7.11: paint the big things.
# 1. Curvature per vertex (convex edges vs cavities) baked from the mesh itself -> worn bright edges on every plane
#    border and dark fold/seam cavities, at the 1-30 cm scale a phone shows.
# 2. Value breakup (10-30 cm blotches) and a warm/cool shift so no surface reads as one flat fill.
# 3. Three to four roughness levels per character: skin/wool matte, oilskin/leather/rubber satin, brass glossy.
# 4. Chunky rounded hands: the box fingers get a bevel + subdivision.
import numpy as np

def bake_curvature(o):
    me = o.data
    if 'curv' in me.attributes or len(me.vertices) < 50: return
    n = len(me.vertices)
    co = np.zeros(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    me.calc_normals() if hasattr(me, 'calc_normals') else None
    nr = np.zeros(n * 3, np.float32); me.vertices.foreach_get('normal', nr); nr = nr.reshape(-1, 3)
    ed = np.zeros(len(me.edges) * 2, np.int64); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
    d = co[ed[:, 1]] - co[ed[:, 0]]; L = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; d /= L
    acc = np.zeros(n, np.float32); cnt = np.zeros(n, np.float32)
    np.add.at(acc, ed[:, 0], (nr[ed[:, 0]] * d).sum(1)); np.add.at(acc, ed[:, 1], -(nr[ed[:, 1]] * d).sum(1))
    np.add.at(cnt, ed[:, 0], 1); np.add.at(cnt, ed[:, 1], 1)
    c = acc / np.maximum(cnt, 1)                                   # >0 cavity (neighbours above the tangent plane), <0 convex
    for _ in range(2):                                             # a little blur so it reads as paint, not noise
        s = np.zeros(n, np.float32); k = np.zeros(n, np.float32)
        np.add.at(s, ed[:, 0], c[ed[:, 1]]); np.add.at(s, ed[:, 1], c[ed[:, 0]]); np.add.at(k, ed[:, 0], 1); np.add.at(k, ed[:, 1], 1)
        c = 0.5 * c + 0.5 * s / np.maximum(k, 1)
    c = np.clip(c / max(1e-6, np.percentile(np.abs(c), 95)), -1, 1)
    at = me.attributes.new('curv', 'FLOAT', 'POINT'); at.data.foreach_set('value', c.astype(np.float32))

ROUGH = {  # name fragment -> (roughness, specular, metallic)
    'skin': (0.68, 0.3, 0.0), 'nose': (0.62, 0.3, 0.0), 'lip': (0.5, 0.35, 0.0), 'hair': (0.8, 0.2, 0.0), 'hairlock': (0.8, 0.2, 0.0),
    'knit': (0.85, 0.15, 0.0), 'cap': (0.85, 0.15, 0.0), 'shirt': (0.8, 0.2, 0.0), 'jeans': (0.75, 0.2, 0.0),
    'bib': (0.42, 0.45, 0.0), 'boot': (0.38, 0.45, 0.0), 'strap': (0.45, 0.4, 0.0), 'glove': (0.5, 0.35, 0.0),
    'brass': (0.22, 0.5, 1.0), 'red': (0.35, 0.45, 0.0), 'ivory': (0.4, 0.4, 0.0), 'frame': (0.3, 0.5, 0.0),
}
def lookdev_material(m, edge=0.1, cav=0.45):
    if not m or not m.use_nodes or m.get('lookdev'): return
    nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
    if not b: return
    m['lookdev'] = 1
    key = next((k for k in sorted(ROUGH, key=len, reverse=True) if k in m.name), None)
    if key:
        r, sp, mt = ROUGH[key]
        for l in list(b.inputs['Roughness'].links): nt.links.remove(l)
        b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = mt
        try: b.inputs['Specular IOR Level'].default_value = sp
        except Exception: pass
    bc = b.inputs['Base Color']
    src = bc.links[0].from_socket if bc.links else None
    base = nt.nodes.new('ShaderNodeRGB'); base.outputs[0].default_value = tuple(bc.default_value)
    src = src or base.outputs[0]
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_type = 'GEOMETRY'; at.attribute_name = 'curv'
    # cavity: darken + cool; convex edge: brighten + warm (worn, sunlit edges)
    cv = nt.nodes.new('ShaderNodeMapRange'); cv.inputs['From Min'].default_value = 0.0; cv.inputs['From Max'].default_value = 0.8
    nt.links.new(at.outputs['Fac'], cv.inputs['Value'])
    ex = nt.nodes.new('ShaderNodeMapRange'); ex.inputs['From Min'].default_value = 0.0; ex.inputs['From Max'].default_value = -0.8
    nt.links.new(at.outputs['Fac'], ex.inputs['Value'])
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.08
    # value breakup at 10-30 cm
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 5.0; nz.inputs['Detail'].default_value = 2.0
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    br = nt.nodes.new('ShaderNodeMapRange'); br.inputs['To Min'].default_value = 0.9; br.inputs['To Max'].default_value = 1.08
    nt.links.new(nz.outputs['Fac'], br.inputs['Value'])
    m1 = nt.nodes.new('ShaderNodeMix'); m1.data_type = 'RGBA'; m1.blend_type = 'MULTIPLY'; m1.inputs['Factor'].default_value = 1.0
    nt.links.new(src, m1.inputs['A']); nt.links.new(br.outputs['Result'], m1.inputs['B'])
    m2 = nt.nodes.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'MULTIPLY'      # fold / seam cavities
    m2.inputs['B'].default_value = kit.hexc('#3a3040')
    fm = nt.nodes.new('ShaderNodeMath'); fm.operation = 'MULTIPLY'; fm.inputs[1].default_value = cav
    nt.links.new(cv.outputs['Result'], fm.inputs[0]); nt.links.new(fm.outputs[0], m2.inputs['Factor'])
    nt.links.new(m1.outputs['Result'], m2.inputs['A'])
    m3 = nt.nodes.new('ShaderNodeMix'); m3.data_type = 'RGBA'; m3.blend_type = 'MULTIPLY'      # contact shadow from AO
    nt.links.new(m2.outputs['Result'], m3.inputs['A']); nt.links.new(ao.outputs['Color'], m3.inputs['B'])
    aof = nt.nodes.new('ShaderNodeMath'); aof.operation = 'SUBTRACT'; aof.inputs[0].default_value = 1.0
    nt.links.new(ao.outputs['AO'], aof.inputs[1]); m3.inputs['Factor'].default_value = 0.0
    inv = nt.nodes.new('ShaderNodeMapRange'); inv.inputs['To Min'].default_value = 0.0; inv.inputs['To Max'].default_value = 0.5
    nt.links.new(aof.outputs[0], inv.inputs['Value']); nt.links.new(inv.outputs['Result'], m3.inputs['Factor'])
    ao.inputs['Color'].default_value = (0.25, 0.22, 0.24, 1)
    m4 = nt.nodes.new('ShaderNodeMix'); m4.data_type = 'RGBA'; m4.blend_type = 'SCREEN'        # worn bright edges
    m4.inputs['B'].default_value = kit.hexc('#c8a888')
    em = nt.nodes.new('ShaderNodeMath'); em.operation = 'MULTIPLY'; em.inputs[1].default_value = edge
    nt.links.new(ex.outputs['Result'], em.inputs[0]); nt.links.new(em.outputs[0], m4.inputs['Factor'])
    nt.links.new(m3.outputs['Result'], m4.inputs['A'])
    hs_ = nt.nodes.new('ShaderNodeHueSaturation'); hs_.inputs['Saturation'].default_value = 1.15
    nt.links.new(m4.outputs['Result'], hs_.inputs['Color']); nt.links.new(hs_.outputs['Color'], bc)

def chunky_hands(prefix):
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith(prefix + '_hand_'):
            if 'bev' in o.modifiers: continue
            bv = o.modifiers.new('bev', 'BEVEL'); bv.width = 0.006; bv.segments = 2; bv.limit_method = 'NONE'
            sd = o.modifiers.new('sub', 'SUBSURF'); sd.levels = 1; sd.render_levels = 2
            for i_, m_ in enumerate(o.modifiers):                       # shape first, then the armature/parent deformation
                pass
            for p in o.data.polygons: p.use_smooth = True

for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name.startswith(('nils_', 'theo_')):
        bake_curvature(o)
        for m_ in o.data.materials: lookdev_material(m_)
chunky_hands('nils'); chunky_hands('theo')
