"""v4 characters (Caesar 28 Nov: "weird faces, super low poly, hands shaking ... study the videos again"): Nils and Theo
built with MPFB (MakeHuman for Blender, installed by Caesar's go-ahead; CC0 asset packs in assets-cc0/mpfb/user).
A dense human base with a real skull, skin textures, eyes, lashes, brows, teeth and tongue, plus fitted CC0 clothes.

  blender -b -P v4_char.py -- --who nils|theo --out <dir> [--test]
"""
import math, os, sys
import bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kit
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(n, d=None): return argv[argv.index(n) + 1] if n in argv else d
WHO = arg('--who', 'nils'); OUT = arg('--out'); os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=False)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
import addon_utils
addon_utils.enable('bl_ext.user_default.mpfb', default_set=False)
HS = sys.modules['bl_ext.user_default.mpfb.services.humanservice'].HumanService

info = HS._create_default_human_info_dict()
ph = info['phenotype']
if WHO == 'nils':        # an old fisherman: older, heavier, broad, a little shorter; weathered skin, beard
    ph.update(gender=1.0, age=0.95, muscle=0.55, weight=0.72, height=0.42, proportions=0.35)
    info.update(skin_mhmat='skins/jartur69_old_slavic_male_with_genitals_and_beard/jartur69_old_slavic_male_with_genitals_and_beard.mhmat',
                eyes='high-poly/high-poly.mhclo', eyebrows='mindfront_eyebrows_04/mindfront_eyebrows_04.mhclo',
                eyelashes='eyelashes02/eyelashes02.mhclo', teeth='teeth_base/teeth_base.mhclo', tongue='tongue01/tongue01.mhclo',
                hair='', clothes=['toigo_fisherman_sweater/toigo_fisherman_sweater.mhclo', 'cortu_cargo_pants/cortu_cargo_pants.mhclo',
                                  'culturalibre_male_boots/culturalibre_male_boots.mhclo', 'rehmanpolanski_moustache_viking/rehmanpolanski_moustache_viking.mhclo',
                                  'jujube_newsboy_cap/jujube_newsboy_cap.mhclo'])
else:                    # a young beginner: slim, tall-ish, glasses, a big friendly look
    ph.update(gender=1.0, age=0.32, muscle=0.35, weight=0.38, height=0.55, proportions=0.5)
    info.update(skin_mhmat='skins/middleage_caucasian_male/middleage_caucasian_male.mhmat',
                eyes='high-poly/high-poly.mhclo', eyebrows='mindfront_eyebrows_09/mindfront_eyebrows_09.mhclo',
                eyelashes='eyelashes01/eyelashes01.mhclo', teeth='teeth_base/teeth_base.mhclo', tongue='tongue01/tongue01.mhclo',
                hair='cortu_short_messy_hair/cortu_short_messy_hair.mhclo',
                clothes=['elvs_crude_t-shirt_male/elvs_crude_t-shirt_male.mhclo', 'toigo_wool_pants/toigo_wool_pants.mhclo',
                         'culturalibre_male_boots/culturalibre_male_boots.mhclo', 'kwnet_at_optical_glasses/kwnet_at_optical_glasses.mhclo'])
info['rig'] = 'game_engine'
info['skin_material_type'] = 'ENHANCED_SSS'
st = HS.get_default_deserialization_settings(); st['subdiv_levels'] = 1
base = HS.deserialize_from_dict(info, st)
print('V4 base', base.name, len(base.data.vertices))
def tint(obj_key, hexcol, keep=0.35):
    """Recolour a clothes asset toward our palette while keeping its texture detail (folds, knit, seams)."""
    for o in bpy.data.objects:
        if o.type != 'MESH' or obj_key not in o.name: continue
        for m in o.data.materials:
            if not m or not m.use_nodes: continue
            nt = m.node_tree
            bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if not bsdf: continue
            bc = bsdf.inputs['Base Color']
            src = bc.links[0].from_socket if bc.links else None
            bw = nt.nodes.new('ShaderNodeRGBToBW'); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
            mx.inputs['Factor'].default_value = 1.0; mx.inputs['B'].default_value = kit.hexc(hexcol)
            mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.55; mr.inputs['To Max'].default_value = 1.35
            if src:
                nt.links.new(src, bw.inputs['Color']); nt.links.new(bw.outputs['Val'], mr.inputs['Value'])
                c2 = nt.nodes.new('ShaderNodeCombineColor'); [nt.links.new(mr.outputs['Result'], c2.inputs[i]) for i in range(3)]
                nt.links.new(c2.outputs['Color'], mx.inputs['A'])
            else:
                mx.inputs['A'].default_value = (1, 1, 1, 1)
            nt.links.new(mx.outputs['Result'], bc)
if WHO == 'nils':
    tint('fisherman_sweater', '#3c4c60'); tint('cargo_pants', '#6f6b2e'); tint('newsboy_cap', '#c9531c'); tint('moustache', '#b9b4aa')
else:
    tint('t-shirt', '#f2c230'); tint('wool_pants', '#3a5a80'); tint('male_boots', '#2f6a40')
for o in bpy.data.objects:
    print('  ', o.type, o.name, tuple(round(d, 2) for d in o.dimensions))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f'{WHO}_v4.blend'))

if '--test' in argv:
    sc = bpy.context.scene; kit.eevee_quality(sc, 32); kit.output(sc, 1080, 1350, 60)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = kit.hexc('#8a8278'); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.7
    kit.area('key', (-1.2, -2.0, 2.4), (0, 0, 1.4), color='#ffe6c8', power=350, size=1.0)
    kit.area('rim', (1.2, 1.2, 2.2), (0, 0, 1.5), color='#a8d8f0', power=250, size=0.6)
    top = max((o.matrix_world @ Vector(c)).z for o in bpy.data.objects if o.type == 'MESH' for c in o.bound_box)
    for k, (loc, tgt, lens) in enumerate((((0, -3.4, 1.0), (0, 0, top * 0.52), 40), ((0.25, -0.9, top - 0.12), (0, 0, top - 0.14), 60),
                                          ((-1.6, -2.4, 1.2), (0, 0, top * 0.55), 45))):
        sc.camera = kit.camera(f'c{k}', loc, tgt, lens=lens)
        sc.render.filepath = os.path.join(OUT, f'{WHO}_t{k}.png'); bpy.ops.render.render(write_still=True)
print('V4', WHO, 'done')
