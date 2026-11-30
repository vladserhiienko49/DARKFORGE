"""Orest the lamplighter and the Ashen Wraith (both built facing right; flip at render)."""
import numpy as np, os, pickle
from gfx import hexc, F, MATS
from rig import Cv, Sprite, Rig

MATS.update({
    'skin': ('#b98f6e', 0.10, 0.18, 'mottle'), 'robe': ('#3e3a33', 0.0, 0.40, 'cloth'), 'amber': ('#d89a48', 0.25, 0.30, 'cloth'),
    'hair': ('#6a5a48', 0.05, 0.45, 'mottle'), 'wood': ('#4a3322', 0.08, 0.40, 'brush'), 'iron': ('#2a2b2e', 0.5, 0.3, 'brush'),
    'rope': ('#7a6648', 0.0, 0.45, 'mottle'), 'bone': ('#9e957f', 0.15, 0.40, 'mottle'), 'rust': ('#5c4636', 0.35, 0.40, 'brush'),
    'cloak': ('#2b2b31', 0.0, 0.40, 'cloth'), 'bronze': ('#7a5a3c', 0.5, 0.3, 'brush'),
})
NS, NH = 900, 2400

# ------------------------------------------------------------------ ORESTA
def o_head(S):
    c = Cv(-0.16, 0.16, -0.10, 0.32, S)
    c.cap((-0.012, 0.045), (-0.015, -0.07), 0.042, 0.048, mat='skin', seed=3, bev=0.03)        # neck
    face = [(-0.088, 0.115), (-0.084, 0.185), (-0.045, 0.232), (0.02, 0.243), (0.068, 0.222), (0.083, 0.19), (0.088, 0.168),
            (0.079, 0.152), (0.099, 0.123), (0.085, 0.108), (0.092, 0.097), (0.081, 0.086), (0.086, 0.075), (0.070, 0.06),
            (0.074, 0.036), (0.040, 0.012), (-0.02, 0.018), (-0.07, 0.05)]
    c.poly(face, bev=0.04, mat='skin', seed=4, edge=0.25, ao=0.1)
    # stubble on jaw/chin
    c.poly([(0.075, 0.075), (0.07, 0.04), (0.04, 0.012), (-0.02, 0.018), (-0.06, 0.05), (-0.01, 0.07), (0.03, 0.085), (0.06, 0.092)], bev=0.01, col=hexc('#b58d6d'), spec=0.0, ao=0, edge=0, smooth=True)
    # hair (grey-brown, receding, short sides)
    c.poly([(-0.092, 0.115), (-0.09, 0.19), (-0.05, 0.238), (0.01, 0.249), (0.03, 0.235), (-0.01, 0.20), (-0.045, 0.17), (-0.05, 0.125)], bev=0.02, mat='hair', seed=5, edge=0.3)
    # ear
    c.ell(-0.02, 0.128, 0.017, 0.028, mat='skin', bev=0.012, seed=6, ao=0.4)
    # brow, eye, eyelid, wrinkles
    c.poly([(0.088, 0.172), (0.07, 0.178), (0.045, 0.175), (0.048, 0.168), (0.07, 0.168)], bev=0.006, mat='hair', ao=0, edge=0, spec=0)
    c.ell(0.065, 0.155, 0.014, 0.0075, bev=0.005, col=hexc('#ddd5c2'), ao=0, edge=0, spec=0.2)
    c.ell(0.068, 0.155, 0.0075, 0.0075, bev=0.004, col=hexc('#4a3a28'), ao=0, edge=0, spec=0.4)
    for y in (0.205, 0.195):
        c.poly([(0.0, y), (0.065, y + 0.004), (0.066, y + 0.0015), (0.0, y - 0.0025)], bev=0.002, col=hexc('#8a6a54'), ao=0, edge=0, spec=0, smooth=False)
    c.poly([(0.04, 0.14), (0.05, 0.12), (0.052, 0.118), (0.043, 0.14)], bev=0.002, col=hexc('#8a6a54'), ao=0, edge=0, spec=0, smooth=False)
    c.poly([(0.07, 0.094), (0.082, 0.084), (0.084, 0.086), (0.073, 0.096)], bev=0.002, col=hexc('#7a5a48'), ao=0, edge=0, spec=0, smooth=False)
    return c

def o_torso(S):
    c = Cv(-0.24, 0.24, -0.10, 0.66, S)
    c.poly([(-0.12, 0.02), (-0.15, 0.30), (-0.115, 0.55), (-0.02, 0.60), (0.09, 0.57), (0.15, 0.40), (0.15, 0.12), (0.12, 0.02)], bev=0.05, mat='robe', seed=21, edge=0.3)
    # scarf / shoulder band (amber)
    c.poly([(-0.10, 0.54), (0.0, 0.595), (0.09, 0.565), (0.10, 0.50), (0.0, 0.54), (-0.10, 0.49)], bev=0.02, mat='amber', seed=22, ao=0.4)
    c.poly([(0.08, 0.545), (0.115, 0.5), (0.13, 0.30), (0.10, 0.32), (0.085, 0.47)], bev=0.012, mat='amber', seed=23, ao=0.3, smooth=False)
    # rope belt + pouch + oil flask
    c.poly([(-0.125, 0.06), (0.125, 0.06), (0.125, 0.10), (-0.125, 0.10)], bev=0.014, mat='rope', smooth=False)
    c.ell(0.10, 0.02, 0.04, 0.05, mat='leather', seed=24, bev=0.03)
    c.poly([(-0.045, 0.02), (-0.015, 0.02), (-0.018, -0.07), (-0.043, -0.07)], bev=0.01, col=hexc('#2f4a3a'), spec=0.5, smooth=False)
    return c

def o_skirt(S):
    c = Cv(-0.26, 0.26, -0.90, 0.10, S)
    c.poly([(-0.13, 0.0), (0.13, 0.0), (0.20, -0.85), (0.10, -0.89), (-0.02, -0.865), (-0.12, -0.89), (-0.20, -0.84)], bev=0.05, mat='robe', seed=31, edge=0.3)
    c.poly([(-0.20, -0.835), (0.20, -0.845), (0.205, -0.88), (-0.205, -0.87)], bev=0.01, mat='amber', seed=32, ao=0.1, smooth=False)
    for x in (-0.07, 0.03, 0.10):
        c.poly([(x - 0.006, -0.05), (x + 0.006, -0.05), (x + 0.012, -0.82), (x - 0.012, -0.82)], bev=0.004, col=hexc('#2a2722'), ao=0, edge=0, smooth=False)
    return c

def o_uarm(S, far=False):
    c = Cv(-0.10, 0.10, -0.30, 0.08, S)
    c.cap((0, 0.0), (0, -0.26), 0.05, 0.04, mat='robe', seed=41)
    return c

def o_farm(S, far=False):
    c = Cv(-0.10, 0.10, -0.32, 0.06, S)
    c.cap((0, 0), (0, -0.22), 0.04, 0.033, mat='robe', seed=42)
    c.poly([(-0.04, -0.20), (0.04, -0.20), (0.04, -0.215), (-0.04, -0.215)], bev=0.008, mat='amber', smooth=False, ao=0.1)
    c.ell(0.0, -0.25, 0.036, 0.042, mat='skin', seed=43, bev=0.03)
    c.ell(0.02, -0.235, 0.015, 0.025, mat='skin', seed=44, bev=0.012, rot=15)
    return c

def o_cane(S):
    c = Cv(-0.08, 0.08, -1.10, 0.10, S)
    c.cap((0, 0.06), (0.01, -1.07), 0.016, 0.012, mat='wood', seed=51, bev=0.012)
    c.ell(0, 0.065, 0.026, 0.026, mat='wood', seed=52, bev=0.022)
    return c

def o_lantern(S):
    c = Cv(-0.16, 0.16, -0.46, 0.10, S)
    c.cap((0, 0.08), (0, 0.0), 0.003, 0.003, mat='iron', bev=0.003)                          # ring
    c.cap((0, 0.0), (0, -0.14), 0.004, 0.004, mat='iron', bev=0.004)                        # chain
    c.poly([(-0.045, -0.15), (0.045, -0.15), (0.03, -0.17), (-0.03, -0.17)], bev=0.008, mat='iron', smooth=False)
    c.poly([(-0.04, -0.17), (0.04, -0.17), (0.04, -0.36), (-0.04, -0.36)], bev=0.01, col=hexc('#f0a850'), emi=hexc('#40a0ff') * 0.0 + hexc('#ffb860') * 1.1, smooth=False, ao=0, edge=0, spec=0)
    for x in (-0.04, 0.0, 0.04):
        c.poly([(x - 0.004, -0.17), (x + 0.004, -0.17), (x + 0.004, -0.36), (x - 0.004, -0.36)], bev=0.003, mat='iron', smooth=False, ao=0)
    c.poly([(-0.05, -0.36), (0.05, -0.36), (0.055, -0.385), (-0.055, -0.385)], bev=0.01, mat='iron', smooth=False)
    return c

def o_foot(S):
    c = Cv(-0.10, 0.20, -0.10, 0.08, S)
    c.poly([(-0.06, 0.05), (0.03, 0.06), (0.10, 0.0), (0.17, -0.06), (0.17, -0.08), (-0.07, -0.08)], bev=0.02, mat='leather', seed=61, edge=0.4)
    return c

_CO = '/home/user/DARKFORGE/series/engine/_cache_orest.pkl'
def build_orest(force=False):
    if os.path.exists(_CO) and not force: return pickle.load(open(_CO, 'rb'))
    B, H = NS * 2, NH * 2; sp = {}
    sp['head'] = Sprite(o_head(H), NH); sp['torso'] = Sprite(o_torso(B), NS); sp['skirt'] = Sprite(o_skirt(B), NS)
    sp['uarm_n'] = Sprite(o_uarm(B), NS); sp['farm_n'] = Sprite(o_farm(B), NS)
    f1 = o_uarm(B); f1.alb *= 0.6; sp['uarm_f'] = Sprite(f1, NS)
    f2 = o_farm(B); f2.alb *= 0.6; sp['farm_f'] = Sprite(f2, NS)
    sp['cane'] = Sprite(o_cane(B), NS); sp['lantern'] = Sprite(o_lantern(B), NS)
    sp['foot_n'] = Sprite(o_foot(B), NS); f3 = o_foot(B); f3.alb *= 0.6; sp['foot_f'] = Sprite(f3, NS)
    pickle.dump(sp, open(_CO, 'wb'), protocol=4); return sp

def make_orest(sp=None):
    sp = sp or build_orest(); P = {}
    def part(n, parent, joint, z, spr): P[n] = dict(parent=parent, joint=joint, z=z, sprite=sp.get(spr) if spr else None)
    part('root', None, (0, 0.88), 0, None)
    part('foot_f', 'root', (-0.05, -0.80), 5, 'foot_f'); part('foot_n', 'root', (0.07, -0.80), 6, 'foot_n')
    part('skirt', 'root', (0, 0), 10, 'skirt')
    part('spine', 'root', (0, 0.0), 12, None)
    part('uarm_f', 'spine', (0.0, 0.52), 8, 'uarm_f'); part('farm_f', 'uarm_f', (0, -0.26), 9, 'farm_f'); part('cane', 'farm_f', (0.0, -0.26), 7, 'cane')
    part('torso', 'spine', (0, 0), 14, 'torso')
    part('head', 'spine', (0.02, 0.585), 16, 'head')
    part('uarm_n', 'spine', (0.02, 0.52), 18, 'uarm_n'); part('farm_n', 'uarm_n', (0, -0.26), 19, 'farm_n'); part('lantern', 'farm_n', (0.0, -0.26), 20, 'lantern')
    return Rig(P)

def orest_pose(t, talk=0.0, point=0.0, lift=0.0, nod=0.0):
    b = np.sin(2 * np.pi * t / 3.8); sw = np.sin(2 * np.pi * t / 2.6)
    g = talk * np.sin(2 * np.pi * t * 1.7)
    p = {'spine': 7 + 0.8 * b, 'head': -4 + 0.8 * b + 2.5 * g + nod * np.sin(2 * np.pi * t * 1.1) * 4 - lift * 4,
         'uarm_n': 20 + 1.2 * b + 20 * lift - 4 * g, 'farm_n': 36 - 8 * lift + 4 * g,
         'uarm_f': 8 + b, 'farm_f': 14 + 0.5 * b, 'cane': -8,
         'lantern': -(10 + 5 * sw) * (1 - 0.5 * lift) - 0.0}
    if point > 0:
        p['uarm_n'] = 20 + 55 * point; p['farm_n'] = 36 - 28 * point; p['lantern'] = -(20 + 10 * sw) * (1 - point)
    p['lantern'] = -(p['spine'] + p['uarm_n'] + p['farm_n']) + 7 * sw * (1 - point * 0.6)
    p['foot_n'] = 0; p['foot_f'] = 0
    return p

# ------------------------------------------------------------------ WRAITH
def w_head(S):
    c = Cv(-0.20, 0.20, -0.06, 0.46, S)
    sk = [(-0.095, 0.05), (-0.105, 0.17), (-0.07, 0.28), (0.0, 0.31), (0.075, 0.28), (0.1, 0.20), (0.098, 0.12), (0.075, 0.07), (0.05, 0.03), (-0.03, 0.03)]
    c.poly(sk, bev=0.05, mat='bone', seed=71, edge=0.4)
    c.poly([(0.0, 0.34), (-0.02, 0.40), (-0.06, 0.45), (-0.04, 0.37), (-0.03, 0.30)], bev=0.01, mat='horn', smooth=True)      # crest/horn
    c.ell(0.055, 0.185, 0.026, 0.032, bev=0.01, col=hexc('#120406'), emi=hexc('#d0352a') * 1.2, ao=0, edge=0, spec=0)          # red socket
    c.poly([(0.075, 0.12), (0.115, 0.095), (0.1, 0.065), (0.07, 0.085)], bev=0.01, col=hexc('#1a1412'), ao=0, edge=0, spec=0)  # nose hole/snout
    for i in range(5):
        c.rect(0.055 + i * 0.012, 0.045, 0.006, 0.026, bev=0.003, col=hexc('#2a2420'), ao=0, edge=0)                            # teeth gaps
    return c

def w_torso(S):
    c = Cv(-0.30, 0.26, -0.10, 0.75, S)
    c.poly([(-0.13, 0.0), (-0.15, 0.25), (-0.12, 0.55), (0.0, 0.62), (0.10, 0.52), (0.145, 0.30), (0.12, 0.02)], bev=0.045, mat='rust', seed=72, edge=0.4)
    for i, y in enumerate((0.10, 0.22, 0.34)):                                   # exposed ribs
        c.poly([(-0.10, y), (0.12, y + 0.01), (0.12, y + 0.035), (-0.10, y + 0.025)], bev=0.01, mat='bone' if i % 2 else 'bronze', seed=73 + i, smooth=False, ao=0.3)
    c.poly([(-0.12, 0.52), (0.11, 0.58), (0.12, 0.55), (-0.11, 0.47)], bev=0.012, mat='bronze', seed=79, smooth=False)
    return c

def w_cloak(S, seg=1):
    L = 0.9 if seg == 1 else 0.8
    c = Cv(-0.28, 0.22, -L - 0.05, 0.08, S)
    rr = np.random.default_rng(seg + 10)
    hem = [(0.14 - 0.28 * i / 8.0, -L + 0.07 * rr.random()) for i in range(9)]
    c.poly([(-0.12, 0.0), (0.08, 0.0)] + [(x - 0.06, y) for x, y in hem], bev=0.04, mat='cloak', seed=80 + seg, smooth=False, ao=0.2, edge=0.25, round_=0.4)
    return c

def w_arm(S, far=False):
    c = Cv(-0.12, 0.14, -0.62, 0.08, S)
    c.cap((0, 0), (0.0, -0.30), 0.045, 0.036, mat='rust', seed=91)
    c.ell(0, 0.0, 0.07, 0.055, mat='bronze', bev=0.04, seed=92)
    c.cap((0.0, -0.30), (0.02, -0.55), 0.034, 0.028, mat='bone', seed=93)
    c.ell(0.02, -0.58, 0.04, 0.045, mat='bone', seed=94, bev=0.03)
    if far: c.alb *= 0.62
    return c

def w_sword(S):
    c = Cv(-0.14, 0.14, -0.10, 1.25, S)
    c.cap((0, -0.02), (0, 0.14), 0.02, 0.02, mat='leather', seed=95, bev=0.016)
    c.ell(0, 0.16, 0.014, 0.085, mat='bronze', bev=0.014, rot=90)
    c.poly([(-0.032, 0.17), (0.032, 0.17), (0.026, 1.10), (0.0, 1.20), (-0.026, 1.10)], bev=0.02, col=hexc('#5a5f66'), spec=0.5, smooth=False, edge=0.35)
    c.poly([(-0.02, 0.5), (0.0, 0.52), (-0.01, 0.62), (-0.025, 0.58)], bev=0.006, col=hexc('#2a2c30'), ao=0, edge=0, smooth=False)   # chips
    return c

def w_leg(S, far=False):
    c = Cv(-0.14, 0.24, -0.98, 0.08, S)
    c.cap((0, 0), (0, -0.46), 0.06, 0.05, mat='bone', seed=96)
    c.cap((0, -0.46), (0.0, -0.88), 0.05, 0.04, mat='rust', seed=97)
    c.poly([(-0.05, -0.86), (0.04, -0.86), (0.18, -0.93), (0.19, -0.97), (-0.07, -0.97)], bev=0.02, mat='rust', seed=98, edge=0.4)
    if far: c.alb *= 0.62
    return c

_CW = '/home/user/DARKFORGE/series/engine/_cache_wraith.pkl'
def build_wraith(force=False):
    if os.path.exists(_CW) and not force: return pickle.load(open(_CW, 'rb'))
    B, H = NS * 2, NH * 2; sp = {}
    sp['head'] = Sprite(w_head(H), NH); sp['torso'] = Sprite(w_torso(B), NS)
    sp['cloak1'] = Sprite(w_cloak(B, 1), NS); sp['cloak2'] = Sprite(w_cloak(B, 2), NS)
    sp['arm_n'] = Sprite(w_arm(B), NS); sp['arm_f'] = Sprite(w_arm(B, True), NS); sp['sword'] = Sprite(w_sword(B), NS)
    sp['leg_n'] = Sprite(w_leg(B), NS); sp['leg_f'] = Sprite(w_leg(B, True), NS)
    pickle.dump(sp, open(_CW, 'wb'), protocol=4); return sp

def make_wraith(sp=None):
    sp = sp or build_wraith(); P = {}
    def part(n, parent, joint, z, spr): P[n] = dict(parent=parent, joint=joint, z=z, sprite=sp.get(spr) if spr else None)
    part('root', None, (0, 1.0), 0, None)
    part('leg_f', 'root', (-0.03, 0), 4, 'leg_f'); part('leg_n', 'root', (0.04, 0), 20, 'leg_n')
    part('cloak1', 'root', (-0.10, 0.62), 3, 'cloak1')
    part('spine', 'root', (0, 0.02), 8, None)
    part('arm_f', 'spine', (0.0, 0.52), 6, 'arm_f')
    part('torso', 'spine', (0, 0), 10, 'torso')
    part('head', 'spine', (0.03, 0.60), 12, 'head')
    part('arm_n', 'spine', (0.02, 0.52), 22, 'arm_n'); part('sword', 'arm_n', (0.02, -0.58), 21, 'sword')
    return Rig(P)

def wraith_pose(t, rise=1.0, menace=0.0):
    b = np.sin(2 * np.pi * t / 3.2)
    return {'spine': 5 + b - 6 * (1 - rise), 'head': -6 + 2 * b + 8 * menace, 'arm_n': 18 + 2 * b + 20 * menace, 'sword': 160 - 40 * menace,
            'arm_f': 10 - 2 * b, 'cloak1': -5 - 3 * np.sin(2 * np.pi * t / 2.4), 'leg_n': 4, 'leg_f': -5}
