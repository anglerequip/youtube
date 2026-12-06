"""Grip hands for Nils's thermos cup (right hand) and phone (left hand); exec'd in skit.py after the props exist."""
from mathutils import Euler

bpy.data.objects['mug_handle'].hide_render = True          # a thermos cup: no handle for the fingers to fight
bpy.data.objects['mug_handle'].hide_viewport = True

# cup: body radius 0.055, height 0.11 in mug_g; the palm on the outer (-X) side, fingers across the front
_RC = 0.055; _FR = 0.0117
_mug_objs, _mw = grip_hand('nils_cupgrip', MUG, NSKIN, 0.0, 0.0, _RC, _FR, _RC * (math.pi + 0.35), 0.08, _RC * 1.25,
                           [0.094, 0.07, 0.046, 0.022], 0.072, 0.045, ink_w=0.0014, wrist_out=0.02, wrist_dz=-0.035)
MUG_WRIST = _mw + Vector(MUG.location)

# phone: 0.075 x 0.009 x 0.15 in phone_g, screen on -Y. Palm on the back, fingers round the -X edge, thumb round +X
_PA, _PB, _PR, _PF = 0.0335, 0.0005, 0.004, 0.0109
_s_k = 0.0005 + _PR * math.pi / 2 + (2 * _PA - 0.008)
# fingers stop at the -X edge and the thumb at the +X edge so nothing covers the site text (reviewer 2026-12-05)
_ph_objs, PHONE_WRIST = grip_hand('nils_phonegrip', PHONE, NSKIN, _PA, _PB, _PR, _PF, _s_k, 0.016, 0.058,
                                  [0.033, 0.011, -0.011, -0.033], -0.062, 0.003, ink_w=0.0012, wrist_out=0.03, wrist_dz=-0.03,
                                  heel_r=0.011)   # a thin heel: the default (palm height / 3) poked through the screen


def place_nils_props(t):
    hz = NILS.root.rotation_euler.z
    if MOOD.get('mug', True):
        tilt = math.radians(NT['mug'](t))
        place_held(MUG_PIV, MUG_WRIST, NILS.arm['R'][2], Euler((tilt, 0, hz + math.radians(MOOD.get('mug_yaw', 0))), 'XYZ'), 1.3)
        hide_hand(NILS, 'R', True)
    else:
        MUG_PIV.scale = (1e-4,) * 3
        hide_hand(NILS, 'R', False)
    ph = NT['phone'](t)
    if ph > 0.01:
        face_to = hz + math.radians(MOOD.get('phone_yaw', -28))
        place_held(PHONE, PHONE_WRIST, NILS.arm['L'][2], Euler((math.radians(-12), 0, face_to), 'XYZ'), 1.4 * ph)
        hide_hand(NILS, 'L', True)
    else:
        PHONE.scale = (1e-4,) * 3
        hide_hand(NILS, 'L', False)


def cyl_grip(name, parent, skin, rc, fr, zc, theta_k=math.pi + 0.35, finger_len=None, palm_len=None, direction=1, ink_w=0.0014):
    """a fist around a cylinder of radius rc along the parent's local Z, fingers centred at height zc"""
    zs = [zc + fr * 2.05 * (1.5 - k) for k in range(4)]
    return grip_hand(name, parent, skin, 0.0, 0.0, rc, fr, rc * theta_k, finger_len or fr * 7.5, palm_len or max(rc * 1.3, fr * 3.5),
                     zs, zc + fr * 1.2, fr * 4.0, ink_w=ink_w, direction=direction, wrist_out=fr * 1.6, wrist_dz=-fr * 2.5)
