"""Набори анімацій по класах (mocap CMU + авторські накладки ударів/поранень)."""
import numpy as np
from human import *
Z = (0, 0, 0)
def D(x, y, z, tw=0): return ('dir', x, y, z, tw)
def claw(k=1): return {'FingersL': (0, 0, -35 * k), 'FingersR': (0, 0, 35 * k), 'FingerTipsL': (0, 0, -40 * k), 'FingerTipsR': (0, 0, 40 * k)}
def clips(kind, r):
    H = r.J[0, 1]; out = {}
    if kind == 'soldier': return soldier(r)
    if kind == 'npc': return npc(r)
    st = r.hold(r.mocap('104_42', 0, 1.), 2, 2.4); lean = dict(infected=18, runner=30, brute=20, stalker=38, titan=22, subject_x=14)[kind]
    crouch = dict(infected=0, runner=-.07, brute=-.03, stalker=-.16, titan=-.05, subject_x=-.02)[kind] * H; cr = -crouch / H * 190
    arms = dict(infected=(D(.18, -1, .25), D(.10, -.75, .7), D(-.25, -1, .1), D(-.05, -.9, .45)), runner=(D(.45, -.8, -.15), D(.15, -.55, .8), D(-.45, -.8, -.15), D(-.15, -.55, .8)), brute=(D(.60, -.85, .1), D(.15, -.95, .35), D(-.60, -.85, .1), D(-.15, -.95, .35)), stalker=(D(.45, -.75, .25), D(.0, -.75, .65), D(-.45, -.75, .25), D(0, -.75, .65)), titan=(D(.75, -.75, .1), D(.15, -.9, .4), D(-.75, -.75, .1), D(-.15, -.9, .4)), subject_x=(D(.25, -1, .1), D(.05, -.8, .5), D(-.5, -.95, .0), D(-.2, -1, .15)))[kind]
    A = {'UpperArmL': arms[0], 'LowerArmL': arms[1], 'UpperArmR': arms[2], 'LowerArmR': arms[3]}
    def legs(c, h=0): return {'UpperLegL': (-c, 0, 3), 'LowerLegL': (2 * c, 0, 0), 'FootL': (-c, 0, 0), 'UpperLegR': (-c, 0, -3), 'LowerLegR': (2 * c, 0, 0), 'FootR': (-c, 0, 0), 'hip': (0, h, 0)}
    P = lambda l=0, hx=0, hz=0, jaw=8, **k: {'Spine': (lean * .5 + l * .5, 0, 0), 'Chest': (lean * .5 + l * .5, 0, 0), 'Neck': (-lean * .4, 0, 0), 'Head': (-lean * .45 + hx, 0, hz), 'Jaw': (jaw, 0, 0), **A, **claw(.8), **legs(cr / 2 if cr else 0, crouch * .9), **k}
    out['idle'] = r.ground(r.overlay(st, [(0, P()), (.8, P(4, 3, 9, 14)), (1.6, P(-1, -4, -7, 5)), (2.4, P())]))
    up = {k: v for k, v in P().items() if k not in legs(0)}; loco = lambda *a, **k: r.ground(r.overlay(r.mocap(*a, loop=True, **k), [(0, up), (9, up)]))
    lt = {k: v for k, v in up.items() if 'Arm' not in k}; sway = lambda *a, m=lt, **k: r.ground(r.overlay(r.mocap(*a, loop=True, **k), [(0, m), (9, m)]))
    scale = lambda f: {k: tuple(q * f for q in v) if v[0] != 'dir' else v for k, v in lt.items()}
    if kind == 'infected':
        out['walk'] = sway('104_42', 3, 12, m=scale(.35)); out['run'] = sway('91_16', 3, 8, m=scale(.7), cyc=(.6, 1.6)); out['walk2'] = sway('120_22', 2, 9, m=scale(.3))
    elif kind == 'runner': out['walk'] = loco('77_29', 3, 9); out['run'] = sway('16_35', m=scale(.9), cyc=(.5, 1.)); out['walk2'] = out['walk']
    elif kind == 'brute': out['walk'] = loco('91_16', 3, 8, cyc=(.8, 1.8), speed=.8); out['run'] = sway('16_35', m=scale(.9), cyc=(.5, 1.), speed=.75)
    elif kind == 'stalker':
        cu = {**up}; q = r.mocap('77_29', 3, 9, loop=True); out['walk'] = r.ground(r.overlay(q, [(0, {**cu, **legs(16, -.1 * H)}), (9, {**cu, **legs(16, -.1 * H)})]), 'all'); out['run'] = r.ground(r.overlay(r.mocap('09_01', loop=True, cyc=(.4, .9)), [(0, scale(1)), (9, scale(1))]))
    elif kind == 'titan': out['walk'] = loco('02_01', 0, 99, cyc=(.8, 1.5), speed=.55); out['run'] = sway('16_35', m=scale(.8), cyc=(.5, 1.), speed=.55)
    elif kind == 'subject_x': out['walk'] = loco('02_01', 0, 99, cyc=(.8, 1.5), speed=.9); out['run'] = sway('16_35', m=scale(1), cyc=(.5, 1.))
    def act(dur, keys): return r.ground(r.overlay(r.hold(st, 0, dur), keys))
    ov = lambda l=0, hx=0, jaw=30, c=0, h=0, yaw=0, **k: {**P(l, hx, 0, jaw), **legs(c + cr / 2, h * H + crouch * .9), 'Chest': (lean * .5 + l * .5, yaw, 0), 'Hips': (0, yaw * .4, 0), **k}
    if kind == 'infected':
        out['attack1'] = act(1.1, [(0, P()), (.35, ov(-14, -8, 35, UpperArmL=D(.5, .35, .8), LowerArmL=D(.2, .8, .6), UpperArmR=D(-.5, .35, .8), LowerArmR=D(-.2, .8, .6))), (.55, ov(22, -10, 42, 10, -.03, UpperArmL=D(.15, -.15, 1), LowerArmL=D(-.15, -.35, 1), UpperArmR=D(-.15, -.15, 1), LowerArmR=D(.15, -.35, 1))), (.75, ov(24, -5, 10, 10, -.03, UpperArmL=D(.1, -.5, 1), LowerArmL=D(-.3, -.5, .7), UpperArmR=D(-.1, -.5, 1), LowerArmR=D(.3, -.5, .7))), (1.1, P())])
        out['attack2'] = act(1., [(0, P()), (.35, ov(-6, 0, 30, yaw=-32, UpperArmR=D(-1, .3, -.3), LowerArmR=D(-.3, .7, .3))), (.55, ov(14, 0, 35, 8, -.02, yaw=34, UpperArmR=D(.0, -.1, 1), LowerArmR=D(.8, -.3, .7))), (1., P())])
    elif kind in ('runner', 'stalker'):
        s = .8 if kind == 'runner' else .75
        out['attack1'] = act(s, [(0, P()), (s * .3, ov(-10, -5, 45, yaw=-35, UpperArmR=D(-.8, .7, .1), LowerArmR=D(-.1, 1, .3))), (s * .5, ov(18, -12, 45, 14, -.05, yaw=30, UpperArmR=D(.2, -.4, 1), LowerArmR=D(.7, -.7, .5), UpperArmL=D(.9, .2, -.1), LowerArmL=D(.3, .8, .3))), (s * .75, ov(18, -12, 40, 14, -.05, yaw=-25, UpperArmL=D(-.2, -.4, 1), LowerArmL=D(-.7, -.7, .5))), (s, P())])
        out['attack2'] = act(.9, [(0, ov(10, 0, 20, 30, -.16, UpperArmL=D(.4, -.6, -.7), LowerArmL=D(.1, -.6, .4), UpperArmR=D(-.4, -.6, -.7), LowerArmR=D(-.1, -.6, .4))), (.35, ov(0, -20, 50, -8, .05, UpperArmL=D(.35, .5, 1), LowerArmL=D(.1, .6, 1), UpperArmR=D(-.35, .5, 1), LowerArmR=D(-.1, .6, 1))), (.6, ov(25, -20, 50, 20, -.08, UpperArmL=D(.1, -.6, .9), LowerArmL=D(-.1, -.9, .6), UpperArmR=D(-.1, -.6, .9), LowerArmR=D(.1, -.9, .6))), (.9, P())])
    else:
        s = dict(brute=1.4, titan=1.9, subject_x=1.0)[kind]
        out['attack1'] = act(s, [(0, P()), (s * .42, ov(-38, -8, 40, 4, 0, UpperArmL=D(.35, 1, .1), LowerArmL=D(-.2, 1, -.5), UpperArmR=D(-.35, 1, .1), LowerArmR=D(.2, 1, -.5))), (s * .56, ov(42, -20, 45, 28, -.12, UpperArmL=D(.25, -.35, 1), LowerArmL=D(-.05, -.6, 1), UpperArmR=D(-.25, -.35, 1), LowerArmR=D(.05, -.6, 1))), (s * .72, ov(42, -20, 30, 28, -.12, UpperArmL=D(.25, -.4, 1), LowerArmL=D(-.05, -.6, 1), UpperArmR=D(-.25, -.4, 1), LowerArmR=D(.05, -.6, 1))), (s, P())])
        out['attack2'] = act(s, [(0, P()), (s * .38, ov(-5, 0, 25, 6, -.02, yaw=-50, UpperArmR=D(-1, .15, -.5), LowerArmR=D(-.8, .2, .1))), (s * .55, ov(18, 0, 40, 14, -.05, yaw=48, UpperArmR=D(.1, -.15, 1), LowerArmR=D(.9, -.2, .6))), (s * .7, ov(18, 0, 30, 14, -.05, yaw=55, UpperArmR=D(.2, -.3, 1), LowerArmR=D(1, -.3, .3))), (s, P())])
    out['roar'] = act(1.9, [(0, P()), (.45, ov(10, 12, 5, 12, -.05)), (.8, ov(-34, -28, 55, 4, 0, UpperArmL=D(.9, -.35, -.35), LowerArmL=D(.6, -.3, .7), UpperArmR=D(-.9, -.35, -.35), LowerArmR=D(-.6, -.3, .7))), (1.05, ov(-30, -22, 48, 5, 0, UpperArmL=D(.95, -.3, -.35), LowerArmL=D(.6, -.2, .7), UpperArmR=D(-.95, -.3, -.35), LowerArmR=D(-.6, -.2, .7))), (1.3, ov(-34, -28, 56, 4, 0, UpperArmL=D(.9, -.35, -.35), LowerArmL=D(.6, -.3, .7), UpperArmR=D(-.9, -.35, -.35), LowerArmR=D(-.6, -.3, .7))), (1.9, P())])
    out['hit'] = act(.5, [(0, P()), (.1, ov(-32, -18, 25, 6, -.02, yaw=22, UpperArmL=D(.7, -.4, .5), LowerArmL=D(.3, .2, 1))), (.5, P())])
    out['stagger'] = act(1.1, [(0, P()), (.2, ov(35, 25, 35, 22, -.10, yaw=-20)), (.6, ov(28, 10, 20, 26, -.12, yaw=10)), (1.1, P())])
    ex = lambda c, k: r.overlay(c, [(0, k), (9, k)])
    d1 = r.mocap('90_18', .3, 2.6, inplace=False, speed=1.15 if kind != 'titan' else .7); d2 = r.mocap('90_16', 3.2, 5.2, inplace=False, speed=1.1 if kind != 'titan' else .7); d2 = r.overlay(d2, [(0, {'hip': (0, 0, 0)}), (.5, {'hip': (0, -.20 * H, 0)}), (9, {'hip': (0, 0, 0)})])
    def fix(c):   # тіло лежить на підлозі, а не висить/тоне
        g, h, dt = c; p = r.fk(c)[:, :, 1].min(1); h = h.copy(); h[:, 1] += np.maximum(.055 * H - p, 0); u = smooth(.5, 1., np.linspace(0, 1, len(h))); h[:, 1] -= u * np.maximum(p - .06 * H, 0); return g, h, dt
    out['death1'] = fix(ex(d1, {'Jaw': (25, 0, 0)})); out['death2'] = fix(ex(d2, {'Jaw': (25, 0, 0)}))
    cr_ = r.mocap('111_03', 3., 11, loop=True, cyc=(1.2, 3.)); cr_ = r.overlay(cr_, [(0, {'Head': (-28, 0, 0), 'Neck': (-18, 0, 0), 'Jaw': (25, 0, 0)}), (9, {'Head': (-28, 0, 0), 'Neck': (-18, 0, 0), 'Jaw': (25, 0, 0)})]); g, h, d = cr_; p = r.fk(cr_)[:, :, 1].min(1); h = h.copy(); h[:, 1] -= np.percentile(p, 30) - .045 * H; out['crawl'] = (g, h, d)
    return out

def ik(r, G, h, side, tgt, pole, hand):
    """Двокісткова IK руки у глобальних координатах (для хвата зброї)."""
    P = r.fk((G, h, 0)); u, l, hd = (BI[b + side] for b in ('UpperArm', 'LowerArm', 'Hand')); a = np.linalg.norm(r.J[l] - r.J[u]); b = np.linalg.norm(r.J[hd] - r.J[l])
    for f in range(len(G)):
        s = P[f, u]; v = tgt[f] - s; d = min(np.linalg.norm(v), (a + b) * .995); n = norm(v); q = norm(pole[f] - (pole[f] @ n) * n); ca = np.clip((a * a + d * d - b * b) / (2 * a * d), -1, 1); e = s + n * a * ca + q * a * np.sqrt(1 - ca * ca); t = s + n * d
        G[f, u] = rot_between(r.D['UpperArm' + side], e - s); G[f, l] = rot_between(r.D['LowerArm' + side], t - e); G[f, hd] = hand[f]
        for c, k in (('Fingers', 55), ('FingerTips', 65), ('Thumb', 20)): 
            sg = -1 if side == 'L' else 1; G[f, BI[c + side]] = hand[f] @ euler(z=sg * k * (1.9 if c == 'FingerTips' else 1))
def soldier(r):
    out = {}; J = r.J; st = r.hold(r.mocap('104_42', 0, 1.), 2, 2.)
    def rifle(c, low=0, rel=None, kick=0):
        G, h, dt = c; G = G.copy(); F = len(G); C = BI['Chest']; T = np.arange(F) * dt
        for b in ('Head', 'Neck', 'Jaw'): G[:, BI[b]] = np.eye(3)
        up = euler(x=6); G[:, C] = slerpR_(G[:, C], np.tile(up @ euler(y=-28), (F, 1, 1)), .85); G[:, BI['Spine']] = slerpR_(G[:, BI['Spine']], np.tile(euler(x=4, y=-14), (F, 1, 1)), .6)
        for s in SIDES: G[:, BI['Shoulder' + s]] = G[:, C]
        P = r.fk((G, h, 0)); chest = P[:, BI['UpperArmR']]; wp = euler(x=low); kz = np.array([kick * np.exp(-t * 14) for t in T])
        R = chest + np.array([.075, -.05 - low * .004, .23]) - np.outer(kz, [0, 0, 1]); L = chest + (wp @ np.array([.10, -.02, .55])) + [0, -low * .003, 0] - np.outer(kz, [0, 0, 1])
        if rel is not None: L = L.copy(); w = np.array([rel(t) for t in T]); L = L + w
        hr = np.tile(wp @ grip('R'), (F, 1, 1)); hl = np.tile(wp @ grip('L'), (F, 1, 1)); ik(r, G, h, 'R', R, np.tile([-.6, -1., -.2], (F, 1)), hr); ik(r, G, h, 'L', L, np.tile([.7, -1., 0], (F, 1)), hl); return G, h, dt
    def grip(s):
        f = J[BI['Fingers' + s]] - J[BI['Hand' + s]]; return (rot_between(f, (-.1, -.12, 1)) if s == 'R' else rot_between(f, (-.35, .15, .9)))
    wk = r.ground(r.mocap('02_01', loop=True, cyc=(.8, 1.4))); rn = r.ground(r.mocap('16_35', loop=True, cyc=(.5, 1.)))
    cr = lambda c, a, d: r.ground(r.overlay(c, [(0, {'UpperLegL': (-a, 0, 4), 'LowerLegL': (2 * a, 0, 0), 'FootL': (-a, 0, 0), 'UpperLegR': (-a, 0, -4), 'LowerLegR': (2 * a, 0, 0), 'FootR': (-a, 0, 0), 'hip': (0, d * J[0, 1], 0)}), (9, {'UpperLegL': (-a, 0, 4), 'LowerLegL': (2 * a, 0, 0), 'FootL': (-a, 0, 0), 'UpperLegR': (-a, 0, -4), 'LowerLegR': (2 * a, 0, 0), 'FootR': (-a, 0, 0), 'hip': (0, d * J[0, 1], 0)})]), 'all')
    b = cr(st, 12, -.03); out['idle'] = rifle(b, 22); out['aim'] = rifle(b); out['walk'] = rifle(wk, 12); out['run'] = rifle(rn, 26); out['walk_aim'] = rifle(wk)
    out['fire'] = rifle((b[0][:7], b[1][:7], b[2]), kick=.045)
    def rel(t): k = smooth(.15, .5, t) - smooth(.8, 1.15, t) + smooth(1.3, 1.6, t) - smooth(1.75, 1.95, t); q = smooth(.5, .8, t) - smooth(.9, 1.2, t); return np.array([.0, -.10, -.18]) * k + np.array([.05, -.28, -.15]) * q
    out['reload'] = rifle(cr(r.hold(st, 0, 2.2), 12, -.03), 8, rel)
    out['hit'] = r.overlay(rifle((b[0][:9], b[1][:9], b[2])), [(0, {'Chest': Z}), (.1, {'Chest': (-22, 15, 0), 'Head': (-12, 0, 0)}), (.4, {'Chest': Z})])
    d = r.mocap('90_18', .3, 2.6, inplace=False); g, h, dt = d; p = r.fk(d)[:, :, 1].min(1); h = h.copy(); h[:, 1] += np.maximum(.05 - p, 0); out['death'] = (g, h, dt); out['down'] = r.hold(out['death'], -1, .5) if False else (g[-2:], h[-2:], .3)
    return out
def npc(r):
    """Солдатський набір + мирне життя: розмова, сидіння, помахування, вільна хода."""
    out = soldier(r); m = lambda *a, **k: r.ground(r.mocap(*a, **k)); arms = {'FingersL': (0, 0, -18), 'FingersR': (0, 0, 18), 'FingerTipsL': (0, 0, -22), 'FingerTipsR': (0, 0, 22)}; f = lambda c, x={}: r.overlay(c, [(0, {**arms, **x}), (99, {**arms, **x})])
    out['stand'] = f(m('40_10', 2, 14, loop=True, cyc=(4., 9.))); out['talk'] = f(m('18_08', 2, 16, loop=True, cyc=(5., 11.))); out['talk2'] = f(m('19_08', 2, 16, loop=True, cyc=(5., 11.))); out['argue'] = f(m('18_10', 1, 12, loop=True, cyc=(3.5, 8.)))
    out['wave'] = f(m('111_37', 0, 99)); out['stroll'] = f(m('02_01', loop=True, cyc=(.8, 1.4))); out['jog'] = f(m('16_35', loop=True, cyc=(.5, 1.)))
    s = r.mocap('13_04', 3, 14, loop=True, cyc=(4., 9.)); out['sit'] = f(r.ground(s))
    st = r.hold(r.mocap('104_42', 0, 1.), 2, 2.4); k = {'UpperLegL': (-95, 0, 6), 'LowerLegL': (118, 0, 0), 'FootL': (-22, 0, 0), 'UpperLegR': (-8, 0, -8), 'LowerLegR': (98, 0, 0), 'FootR': (30, 0, 0), 'Spine': (12, 0, 0), 'Chest': (14, 0, 0), 'Head': (12, 0, 0), 'UpperArmL': D(.12, -.75, .65), 'LowerArmL': D(-.15, -.55, .85), 'UpperArmR': D(-.12, -.75, .65), 'LowerArmR': D(.15, -.6, .8), **arms}
    k2 = {**k, 'Spine': (15, 3, 0), 'Head': (16, -8, 0), 'LowerArmR': D(.25, -.45, .85)}; out['kneel'] = r.ground(r.overlay(st, [(0, k), (1.2, k2), (2.4, k)]), 'all')
    pt = {'UpperArmR': D(-.22, .02, 1), 'LowerArmR': D(-.05, .10, 1), 'HandR': (0, 0, 0), 'Chest': (3, 14, 0)}; out['point'] = r.ground(r.overlay(r.hold(st, 0, 2.), [(0, arms), (.5, {**pt}), (1.5, {**pt}), (2., arms)]))
    return out
def slerpR_(A, B, t):
    from clips import slerpR
    return slerpR(A, B, np.full(len(A), t))
