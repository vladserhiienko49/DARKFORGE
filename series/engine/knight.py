"""Knight of Embers of the Spire — heroic ~7.2-head profile rig built from the game's armor spec (tier-2 blue steel)."""
import numpy as np, os, pickle
from gfx import hexc, F
from rig import Cv, Sprite, Rig, catmull

NS = 900          # native px/m for body
NH = 2400         # native px/m for head
HEIGHT = 1.90     # to top of helm dome

def _dim(cv, k): cv.alb *= k; return cv

def head(S, ember=1.0):
    c = Cv(-0.22, 0.22, -0.06, 0.52, S)
    # horn behind helm (near horn: dark curve rising behind the crest)
    c.poly([(-0.02, 0.27), (-0.045, 0.34), (-0.075, 0.41), (-0.11, 0.47), (-0.085, 0.40), (-0.06, 0.32), (-0.04, 0.25)], bev=0.012, mat='horn', smooth=True, edge=0.4)
    outline = [(-0.118, 0.03), (-0.128, 0.15), (-0.118, 0.27), (-0.075, 0.335), (0.0, 0.362), (0.07, 0.338), (0.116, 0.285), (0.132, 0.21), (0.134, 0.09), (0.118, 0.03), (0.0, 0.012)]
    c.poly(outline, bev=0.055, mat='steel', seed=11, edge=0.35)
    # plate seams: brow band, cheek plate, lower trim
    c.poly([(0.128, 0.235), (0.134, 0.205), (0.0, 0.215), (-0.12, 0.225), (-0.12, 0.245), (0.0, 0.245)], bev=0.008, mat='dark', ao=0.3, smooth=False)
    c.poly([(-0.12, 0.085), (0.13, 0.09), (0.134, 0.075), (-0.122, 0.07)], bev=0.008, mat='trim', ao=0.3, smooth=False)
    c.poly([(-0.12, 0.04), (0.118, 0.04), (0.12, 0.03), (0.0, 0.016), (-0.118, 0.03)], bev=0.008, mat='trim', ao=0.3, smooth=False)
    # crest ridge over the dome (gold)
    dome = [(-0.118, 0.275), (-0.095, 0.322), (-0.05, 0.352), (0.0, 0.364), (0.05, 0.357), (0.09, 0.335), (0.118, 0.292)]
    top = [(x * 1.0, y + 0.024) for x, y in dome]
    c.poly(dome + top[::-1], bev=0.01, mat='trim', ao=0.3, smooth=False, spec=0.9)
    # visor T-slit (front) and breath holes
    c.poly([(0.07, 0.185), (0.136, 0.185), (0.136, 0.168), (0.07, 0.168)], bev=0.004, col=hexc('#050405'), ao=0.0, edge=0, smooth=False)
    c.poly([(0.117, 0.185), (0.136, 0.185), (0.136, 0.07), (0.118, 0.07)], bev=0.004, col=hexc('#050405'), ao=0.0, edge=0, smooth=False)
    for i in range(5):
        c.ell(0.085, 0.145 - i * 0.017, 0.006, 0.006, bev=0.004, col=hexc('#07060a'), ao=0.0, edge=0)
    # glowing eye (emission)
    c.ell(0.112, 0.1765, 0.016, 0.0075, bev=0.004, col=hexc('#ff7a30'), emi=hexc('#ff8a38') * 0.9 * ember, ao=0.0, edge=0, spec=0)
    # neck rivets
    for x in (-0.09, -0.03, 0.03, 0.09):
        c.ell(x, 0.058, 0.0075, 0.0075, bev=0.005, mat='trim', ao=0.0, edge=0.2)
    return c

def torso(S):
    c = Cv(-0.30, 0.28, -0.14, 0.82, S)
    # chain under-skirt
    c.poly([(-0.115, -0.12), (0.115, -0.12), (0.12, 0.08), (-0.12, 0.08)], bev=0.02, mat='chain', seed=5, smooth=False)
    # cuirass: rounded breastplate, front bulge
    outline = [(-0.112, -0.01), (-0.135, 0.18), (-0.13, 0.40), (-0.10, 0.545), (0.04, 0.565), (0.11, 0.49), (0.165, 0.35), (0.15, 0.16), (0.108, -0.01)]
    c.poly(outline, bev=0.04, mat='steel', seed=3, edge=0.35)
    # front plate bands + fauld
    for i, y in enumerate((0.07, 0.12, 0.17)):
        c.poly([(0.112 + i * 0.012, y + 0.036), (0.138 + i * 0.01, y + 0.036), (0.14 + i * 0.01, y), (0.112 + i * 0.012, y)], bev=0.01, mat='steel' if i % 2 == 0 else 'dark', ao=0.4, smooth=False)
    # back plate seam
    c.poly([(-0.13, 0.18), (-0.108, 0.18), (-0.108, 0.40), (-0.126, 0.40)], bev=0.012, mat='dark', ao=0.3, smooth=False)
    # gold yoke + shoulder line
    c.poly([(-0.10, 0.52), (0.085, 0.55), (0.10, 0.528), (-0.098, 0.498)], bev=0.01, mat='trim', ao=0.3, smooth=False, spec=0.9)
    # fur collar
    c.ell(0.0, 0.575, 0.145, 0.055, bev=0.04, mat='fur', seed=9, ao=0.5, edge=0.45)
    # gorget / neck
    c.poly([(-0.072, 0.56), (0.08, 0.56), (0.075, 0.70), (-0.065, 0.70)], bev=0.025, mat='steel', seed=4, smooth=False, ao=0.5)
    c.poly([(-0.07, 0.62), (0.078, 0.62), (0.078, 0.635), (-0.07, 0.635)], bev=0.008, mat='trim', ao=0.2, smooth=False)
    return c

def pelvis(S):
    c = Cv(-0.24, 0.26, -0.42, 0.16, S)
    # skirt / fauld
    c.poly([(-0.14, -0.02), (0.15, -0.02), (0.17, -0.19), (0.0, -0.21), (-0.17, -0.19)], bev=0.04, mat='steel', seed=6, edge=0.35)
    c.poly([(-0.16, -0.14), (0.16, -0.14), (0.17, -0.19), (0.0, -0.21), (-0.17, -0.19)], bev=0.012, mat='dark', ao=0.4, smooth=False)
    # side tasset (near)
    c.poly([(-0.06, -0.06), (0.075, -0.06), (0.09, -0.30), (-0.045, -0.33)], bev=0.022, mat='dark', seed=7, smooth=False, edge=0.4)
    c.poly([(-0.045, -0.20), (0.085, -0.20), (0.088, -0.215), (-0.043, -0.225)], bev=0.008, mat='trim', ao=0.1, smooth=False)
    # belt + buckle
    c.rect(0.0, 0.04, 0.28, 0.085, bev=0.02, mat='leather', seed=2)
    c.poly([(0.095, 0.075), (0.14, 0.075), (0.14, 0.005), (0.095, 0.005)], bev=0.012, mat='trim', ao=0.2, smooth=False, spec=0.9)
    c.poly([(0.105, 0.062), (0.13, 0.062), (0.13, 0.018), (0.105, 0.018)], bev=0.006, mat='dark', ao=0.0, smooth=False)
    return c

def uarm(S, far=False):
    c = Cv(-0.18, 0.18, -0.38, 0.17, S)
    c.cap((0, 0.0), (0, -0.30), 0.047, 0.040, mat='steel', seed=13)
    c.cap((0, -0.14), (0, -0.30), 0.05, 0.043, mat='dark', seed=14)
    c.ell(0, -0.31, 0.048, 0.048, mat='dark', seed=15, bev=0.035)
    # pauldron dome + lames
    for k in range(3):
        c.ell(0.0, -0.035 - 0.036 * k, 0.095 - 0.007 * k, 0.028, mat='dark' if k % 2 == 0 else 'steel', seed=20 + k, bev=0.022, ao=0.45)
    c.ell(0.0, 0.02, 0.098, 0.078, mat='steel', seed=17, bev=0.05)
    c.poly([(-0.105, 0.0), (0.105, 0.0), (0.10, -0.012), (-0.10, -0.012)], bev=0.006, mat='trim', ao=0.1, smooth=False, spec=0.9)
    return _dim(c, 0.62) if far else c

def farm(S, far=False):
    c = Cv(-0.11, 0.11, -0.47, 0.07, S)
    c.cap((0, 0), (0, -0.26), 0.043, 0.037, mat='steel', seed=31)
    c.ell(0, 0.0, 0.046, 0.046, mat='dark', seed=32, bev=0.035)
    c.rect(0, -0.215, 0.1, 0.022, bev=0.008, mat='trim', ao=0.1)
    c.cap((0, -0.25), (0, -0.31), 0.056, 0.05, mat='dark', seed=33)
    c.ell(0.004, -0.37, 0.05, 0.065, mat='steel', seed=34, bev=0.045)       # gauntlet fist
    c.ell(0.036, -0.34, 0.022, 0.034, mat='dark', seed=35, bev=0.018, rot=15)  # thumb
    return _dim(c, 0.62) if far else c

def thigh(S, far=False):
    c = Cv(-0.15, 0.15, -0.56, 0.10, S)
    c.cap((0, 0), (0, -0.47), 0.090, 0.076, mat='chain', seed=41)
    c.poly([(-0.02, 0.0), (0.085, -0.01), (0.075, -0.43), (-0.0, -0.43)], bev=0.03, mat='steel', seed=42, ao=0.4, smooth=False)
    c.ell(0.012, -0.47, 0.079, 0.079, mat='steel', seed=43, bev=0.06)
    c.poly([(0.0, -0.43), (0.09, -0.43), (0.095, -0.49), (0.0, -0.50)], bev=0.01, mat='dark', ao=0.4, smooth=False)
    return _dim(c, 0.62) if far else c

def shin(S, far=False):
    c = Cv(-0.13, 0.13, -0.51, 0.09, S)
    c.cap((0, 0), (0, -0.42), 0.070, 0.052, mat='steel', seed=51)
    c.poly([(0.0, -0.02), (0.07, -0.04), (0.06, -0.36), (0.0, -0.36)], bev=0.02, mat='dark', ao=0.3, smooth=False, seed=52)
    c.rect(0, -0.30, 0.13, 0.024, bev=0.008, mat='trim', ao=0.1, rot=0)
    c.cap((0, -0.345), (0, -0.425), 0.062, 0.058, mat='leather', seed=53, bev=0.03)
    return _dim(c, 0.62) if far else c

def foot(S, far=False):
    c = Cv(-0.14, 0.26, -0.12, 0.11, S)
    c.poly([(-0.060, 0.045), (0.035, 0.062), (0.11, 0.0), (0.205, -0.048), (0.215, -0.075), (-0.078, -0.075), (-0.086, -0.01)], bev=0.026, mat='dark', seed=61, edge=0.4)
    c.poly([(-0.082, -0.07), (0.218, -0.07), (0.218, -0.082), (-0.082, -0.082)], bev=0.006, mat='leather', ao=0.1, smooth=False)
    c.poly([(0.07, 0.032), (0.125, -0.012), (0.138, -0.002), (0.08, 0.04)], bev=0.008, mat='steel', ao=0.2, smooth=False)
    return _dim(c, 0.62) if far else c

def cape(S, seg=1):
    L = 0.62 if seg == 1 else 0.56
    c = Cv(-0.20, 0.14, -L - 0.04, 0.07, S)
    w0, w1 = (0.05, 0.10) if seg == 1 else (0.10, 0.125)
    rr = np.random.default_rng(seg)
    hem = [(w1 * (1 - 2 * i / 6.0) - 0.0, -L - 0.012 * rr.random()) for i in range(7)]
    c.poly([(-w0 - 0.04, 0.0), (w0 - 0.04, 0.0)] + [(x - 0.045, y) for x, y in hem], bev=0.04, mat='cloth', seed=70 + seg, smooth=False, ao=0.2, edge=0.3, round_=0.5)
    c.poly([(-0.02, -0.02), (0.0, -0.02), (0.01, -L + 0.03), (-0.015, -L + 0.03)], bev=0.012, col=hexc('#2a0b0b'), ao=0, edge=0, smooth=False)
    if seg == 2:
        c.poly([(x - 0.045, y + 0.02) for x, y in hem] + [(x - 0.045, y) for x, y in hem[::-1]], bev=0.008, mat='trim', ao=0.1, smooth=False)
    return c

def tabard(S, back=False):
    c = Cv(-0.09, 0.09, -0.70, 0.06, S)
    L = 0.62
    c.poly([(-0.032, 0.0), (0.032, 0.0), (0.045, -L), (-0.045, -L)], bev=0.016, mat='cloth', seed=80 + int(back), smooth=False, ao=0.2, round_=0.5)
    c.poly([(-0.045, -L), (0.045, -L), (0.045, -L - 0.03), (-0.045, -L - 0.03)], bev=0.008, mat='trim', ao=0.1, smooth=False)
    return c

def sword_back(S):
    c = Cv(-0.34, 0.16, -0.42, 1.02, S)
    # scabbard along the back (diagonal from right shoulder to left hip, seen edge-on from the side)
    c.poly([(-0.16, 0.66), (-0.125, 0.66), (-0.19, 0.10), (-0.225, 0.10)], bev=0.014, mat='leather', seed=90, smooth=False, ao=0.2)
    c.poly([(-0.17, 0.62), (-0.115, 0.62), (-0.114, 0.585), (-0.168, 0.585)], bev=0.008, mat='trim', smooth=False, ao=0.1)
    c.poly([(-0.232, 0.13), (-0.186, 0.13), (-0.185, 0.095), (-0.231, 0.095)], bev=0.008, mat='trim', smooth=False, ao=0.1)
    # hilt over the shoulder: grip, end-on crossguard, ball pommel
    c.cap((-0.135, 0.665), (-0.113, 0.84), 0.0155, 0.0155, mat='leather', seed=91, bev=0.012)
    c.ell(-0.152, 0.665, 0.016, 0.062, mat='trim', seed=92, bev=0.014, rot=-8, spec=0.9)
    c.ell(-0.107, 0.865, 0.034, 0.034, mat='trim', seed=93, bev=0.03, spec=0.95)
    return c

def sword_hand(S):
    c = Cv(-0.12, 0.12, -0.10, 1.12, S)
    c.cap((0, -0.02), (0, 0.12), 0.0175, 0.0175, mat='leather', seed=95, bev=0.014)
    c.ell(0, -0.045, 0.032, 0.032, mat='trim', bev=0.026, spec=0.9)
    c.ell(0, 0.135, 0.016, 0.07, mat='trim', bev=0.014, rot=90, spec=0.9)
    c.poly([(-0.028, 0.14), (0.028, 0.14), (0.021, 1.05), (0.0, 1.10), (-0.021, 1.05)], bev=0.016, col=hexc('#b9c4d6'), spec=0.95, smooth=False, ao=0.1, edge=0.2)
    c.poly([(-0.004, 0.16), (0.004, 0.16), (0.003, 1.02), (-0.003, 1.02)], bev=0.003, col=hexc('#6d7a8c'), spec=0.5, smooth=False, ao=0, edge=0)
    return c

def shield(S):
    R = 0.27
    c = Cv(-0.31, 0.31, -0.31, 0.31, S)
    c.ell(0, 0, R, R, mat='trim', bev=0.05, spec=0.9)
    c.ell(0, 0, R - 0.028, R - 0.028, mat='steel', seed=97, bev=0.07)
    c.ell(0, 0, 0.075, 0.075, mat='trim', bev=0.06, spec=0.95)
    c.ell(0, 0, 0.035, 0.035, col=hexc('#ffb040'), bev=0.03, emi=hexc('#206090') * 0.4, ao=0.0)
    return c

_CACHE = '/home/user/DARKFORGE/series/engine/_cache_knight.pkl'

def build(force=False):
    if os.path.exists(_CACHE) and not force:
        return pickle.load(open(_CACHE, 'rb'))
    sp = {}
    B = NS * 2; H = NH * 2
    sp['head'] = Sprite(head(H), NH)
    sp['torso'] = Sprite(torso(B), NS); sp['pelvis'] = Sprite(pelvis(B), NS)
    for tag, far in (('n', False), ('f', True)):
        sp['uarm_' + tag] = Sprite(uarm(B, far), NS); sp['farm_' + tag] = Sprite(farm(B, far), NS)
        sp['thigh_' + tag] = Sprite(thigh(B, far), NS); sp['shin_' + tag] = Sprite(shin(B, far), NS); sp['foot_' + tag] = Sprite(foot(B, far), NS)
    sp['cape1'] = Sprite(cape(B, 1), NS); sp['cape2'] = Sprite(cape(B, 2), NS)
    sp['tab_f'] = Sprite(tabard(B), NS); sp['tab_b'] = Sprite(tabard(B, True), NS)
    sp['sword_back'] = Sprite(sword_back(B), NS); sp['sword_hand'] = Sprite(sword_hand(B), NS)
    sp['shield'] = Sprite(shield(B), NS)
    pickle.dump(sp, open(_CACHE, 'wb'), protocol=4)
    return sp

def make_rig(sp=None):
    sp = sp or build()
    P = {}
    def part(n, parent, joint, z, spr): P[n] = dict(parent=parent, joint=joint, z=z, sprite=sp.get(spr) if spr else None)
    part('root', None, (0, 0.93), 0, None)                       # pelvis centre (hip height)
    part('thigh_f', 'root', (-0.01, -0.02), 10, 'thigh_f'); part('shin_f', 'thigh_f', (0.01, -0.47), 11, 'shin_f'); part('foot_f', 'shin_f', (0, -0.425), 12, 'foot_f')
    part('spine', 'root', (0, 0.08), 20, None)
    part('uarm_f', 'spine', (0.0, 0.48), 15, 'uarm_f'); part('farm_f', 'uarm_f', (0, -0.30), 16, 'farm_f'); part('shield', 'farm_f', (0.0, -0.13), 14, 'shield')
    part('cape1', 'spine', (-0.13, 0.50), 18, 'cape1'); part('cape2', 'cape1', (0, -0.60), 19, 'cape2')
    part('sword_back', 'spine', (0, 0), 22, 'sword_back')
    part('tab_b', 'root', (-0.13, -0.02), 24, 'tab_b')
    part('pelvis', 'root', (0, 0), 30, 'pelvis')
    part('torso', 'spine', (0, 0), 32, 'torso')
    part('head', 'spine', (0.02, 0.655), 34, 'head'); P['head']['scale'] = 0.80
    part('tab_f', 'root', (0.145, 0.0), 36, 'tab_f')
    part('thigh_n', 'root', (0.0, -0.02), 40, 'thigh_n'); part('shin_n', 'thigh_n', (0.01, -0.47), 41, 'shin_n'); part('foot_n', 'shin_n', (0, -0.425), 42, 'foot_n')
    part('uarm_n', 'spine', (0.0, 0.48), 44, 'uarm_n'); part('farm_n', 'uarm_n', (0, -0.30), 46, 'farm_n')
    part('sword_hand', 'farm_n', (0.004, -0.37), 47, 'sword_hand')
    return Rig(P)

def walk_pose(t, speed=1.0, sword=False, lean=-3.0):
    """t seconds; returns pose dict. cycle 1.1 s."""
    ph = (t * speed / 1.1) % 1.0
    p = {}
    def leg(tag, q):
        th = 21 * np.sin(2 * np.pi * q)
        flex = -(5 + 38 * max(0.0, np.cos(2 * np.pi * q)) ** 1.6)
        toe = 8 * np.sin(2 * np.pi * q + 0.6) + 14 * max(0.0, -np.sin(2 * np.pi * q - 0.2)) ** 2 * -1
        p['thigh_' + tag] = th; p['shin_' + tag] = flex
        p['foot_' + tag] = -(th + flex) + toe
    leg('n', ph); leg('f', ph + 0.5)
    p['spine'] = lean + 1.2 * np.sin(4 * np.pi * ph)
    p['uarm_n'] = -17 * np.sin(2 * np.pi * ph); p['farm_n'] = 14 + 10 * max(0, np.sin(2 * np.pi * ph + 0.4))
    p['uarm_f'] = 7 * np.sin(2 * np.pi * ph); p['farm_f'] = 18
    p['head'] = -lean * 0.8 + 1.5 * np.sin(4 * np.pi * ph + 0.5)
    p['cape1'] = -8 - 4 * np.sin(2 * np.pi * ph - 0.4) - 3 * np.sin(4 * np.pi * ph); p['cape2'] = -6 - 5 * np.sin(2 * np.pi * ph - 1.1)
    p['tab_f'] = 4 + 6 * np.sin(2 * np.pi * ph + 0.3); p['tab_b'] = -4 - 4 * np.sin(2 * np.pi * ph)
    p['sword_hand'] = 180.0
    return p

def ground_offset(rig, pose, ps=1.0):
    """root y so the lowest sole sits on y=0; also returns lowest-foot x for contact info."""
    W = rig.fk(pose, (0, 0))
    ys = []
    for n in ('foot_n', 'foot_f'):
        M = W[n]; pts = np.array([[-0.08, -0.082, 1], [0.215, -0.082, 1]]).T
        ys.append((M @ pts)[1].min())
    return -min(ys)

def idle_pose(t, breathe=1.0):
    b = np.sin(2 * np.pi * t / 3.6)
    p = {'thigh_n': 3, 'shin_n': -3, 'foot_n': 0, 'thigh_f': -6, 'shin_f': -3, 'foot_f': 6,
         'spine': -1.5 + 0.8 * b * breathe, 'head': 1.0 - 0.6 * b * breathe,
         'uarm_n': -3 + 1.5 * b * breathe, 'farm_n': 14 - 2 * b, 'uarm_f': 3 + 1.2 * b, 'farm_f': 20,
         'cape1': -2 + 1.5 * np.sin(2 * np.pi * t / 2.8), 'cape2': -1 + 2.2 * np.sin(2 * np.pi * t / 2.8 - 0.7),
         'tab_f': 1.5 * np.sin(2 * np.pi * t / 3.1), 'tab_b': -1.5 * np.sin(2 * np.pi * t / 3.1 + .4), 'sword_hand': 180.0}
    return p

def _interp(keys, t):
    """keys: list of (time, dict). linear/smoothstep interpolation of all numeric entries."""
    if t <= keys[0][0]: return dict(keys[0][1])
    if t >= keys[-1][0]: return dict(keys[-1][1])
    for (t0, a), (t1, b) in zip(keys[:-1], keys[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0); u = u * u * (3 - 2 * u)
            out = {}
            for k in set(a) | set(b):
                va, vb = a.get(k, b.get(k, 0.0)), b.get(k, a.get(k, 0.0))
                out[k] = va + (vb - va) * u
            return out

def wake_pose(t):
    """lying on back (head left) -> sit up -> crouch -> stand. returns (pose, root_y)."""
    def P(root, y, spine, head, th_n, sh_n, ft_n, th_f, sh_f, ft_f, ua_n, fa_n, ua_f, fa_f):
        d = dict(root=root, ry=y, spine=spine, head=head, thigh_n=th_n, shin_n=sh_n, foot_n=ft_n, thigh_f=th_f, shin_f=sh_f, foot_f=ft_f,
                 uarm_n=ua_n, farm_n=fa_n, uarm_f=ua_f, farm_f=fa_f, cape1=-0.7 * root, cape2=0, tab_f=-0.6 * root, tab_b=-0.6 * root, sword_hand=180)
        return d
    keys = [
        (0.0, P(90, 0.17, 0, -4, 0, -4, 20, 4, -6, 22, 2, 8, 4, 10)),
        (1.3, P(90, 0.17, 0, -24, 0, -4, 20, 4, -6, 22, 8, 16, 6, 10)),
        (2.3, P(66, 0.17, -14, -12, 24, -30, 20, 24, -20, 22, 40, 40, 20, 30)),
        (3.4, P(14, 0.14, -10, -6, 76, -24, 10, 76, -24, 10, -30, 20, -30, 20)),
        (4.4, P(-6, 0.42, -34, 4, 118, -126, 10, 104, -112, 10, 28, 50, 22, 40)),
        (5.4, P(0, 0.95, -3, 1, 3, -3, 0, -6, -3, 6, -3, 14, 3, 20)),
    ]
    d = _interp(keys, t)
    y = d.pop('ry')
    return d, y
