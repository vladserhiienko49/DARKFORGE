"""python make_characters.py [name ...] -> assets/characters/<name>.glb + текстури."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from human import *; from clips import Rig
from PIL import Image
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/characters'); SZ = 1024
MALE = {'caucasian-male-young': 1}; U = 'universal-male-young-'
LONGARM = {'armslegs/*-upperarm-scale-vert-incr': 1.4, 'armslegs/*-lowerarm-scale-vert-incr': 1.6, 'armslegs/*-hand-scale-incr': 1.2, 'armslegs/*-hand-fingers-length-incr': 2.2}
GAUNT = {'cheek/*-cheek-inner-decr': 1., 'cheek/*-cheek-volume-decr': 1.2, 'cheek/*-cheek-bones-incr': 1.2, 'nose/nose-volume-decr': .8, 'mouth/mouth-lowerlip-volume-decr': 1.}
C = dict(
 infected_a=dict(m={**MALE, U + 'averagemuscle-minweight': 1}, t=GAUNT, seed=1, skin=((.50, .47, .38), (.36, .38, .30)), rot=.55, blood=.55, cloth=dict(shirt=(.30, .33, .36), pants=(.13, .16, .22), boots=(.10, .08, .07), sleeve=.75, leg=1.95, tear=.50, dirt=.8, plaid=1), eye=(.75, .72, .55), set='infected'),
 infected_b=dict(m={'caucasian-female-young': 1, 'universal-female-young-averagemuscle-averageweight': 1}, t=GAUNT, seed=2, skin=((.55, .50, .43), (.40, .36, .36)), rot=.5, blood=.7, hair=(.07, .05, .04), cloth=dict(shirt=(.52, .49, .42), pants=(.22, .20, .19), boots=(.14, .12, .11), sleeve=1.6, leg=1.9, tear=.53, dirt=.8), eye=(.8, .75, .6), set='infected'),
 infected_c=dict(m={'african-male-old': .4, 'caucasian-male-old': .6, 'universal-male-old-averagemuscle-maxweight': .7, 'universal-male-old-averagemuscle-averageweight': .3}, t=GAUNT, seed=3, skin=((.46, .44, .33), (.30, .32, .25)), rot=.65, blood=.5, cloth=dict(shirt=(.62, .27, .06), pants=(.17, .19, .20), boots=(.09, .08, .07), sleeve=1.8, leg=1.98, tear=.56, dirt=.95, hivis=1), eye=(.7, .7, .5), set='infected'),
 runner=dict(m={**MALE, U + 'maxmuscle-minweight': 1}, t={**GAUNT, 'armslegs/*-lowerarm-scale-vert-incr': .8, 'armslegs/*-hand-fingers-length-incr': 1.6, 'mouth/mouth-scale-vert-incr': 1.2, 'armslegs/lowerlegs-height-incr': .7}, seed=4, skin=((.50, .34, .28), (.34, .17, .14)), rot=.7, blood=.55, flesh=.25, ribs=1, cloth=dict(shirt=None, pants=(.16, .15, .14), boots=None, leg=1.05, tear=.55, dirt=1.), eye=(1., .55, .15), claws=.045, set='runner'),
 brute=dict(m={**MALE, U + 'maxmuscle-maxweight': 1.15}, t={'stomach/stomach-pregnant-incr': .5, 'armslegs/*-upperarm-muscle-incr': 1.6, 'armslegs/*-lowerarm-muscle-incr': 1.6, 'armslegs/*-lowerarm-scale-depth-incr': 1.4, 'armslegs/*-lowerarm-scale-horiz-incr': 1.4, 'armslegs/*-upperarm-scale-depth-incr': 1.4, 'armslegs/*-upperarm-shoulder-muscle-incr': 1.6, 'armslegs/*-hand-scale-incr': 2.2, 'torso/torso-scale-horiz-incr': 1.3, 'head/head-scale-horiz-decr': .6, 'neck/neck-scale-horiz-incr': 1.6} , seed=5, scale=1.32, skin=((.47, .41, .33), (.33, .25, .22)), rot=.75, blood=.6, lumps=.035, cloth=dict(shirt=None, pants=(.19, .18, .13), boots=(.08, .07, .06), leg=1.7, tear=.55, dirt=1.), eye=(.9, .3, .1), plates=1, set='brute'),
 stalker=dict(m={**MALE, U + 'averagemuscle-minweight': 1.5}, t={**GAUNT, **LONGARM, 'armslegs/lowerlegs-height-incr': 1.4, 'head/head-scale-vert-incr': 1.2, 'head/head-back-scale-depth-incr': 1.6, 'mouth/mouth-scale-horiz-incr': 1.4, 'eyes/*-eye-scale-decr': 1.}, seed=6, scale=1.06, skin=((.16, .155, .16), (.075, .07, .085)), rot=.7, blood=.35, ribs=1, wet=1, cloth=None, eye=(.9, .95, 1.), eglow=1.5, claws=.13, spikes='back', set='stalker'),
 titan=dict(m={**MALE, U + 'maxmuscle-maxweight': 1.45}, t={'armslegs/*-upperarm-muscle-incr': 2.4, 'armslegs/*-lowerarm-muscle-incr': 2.6, 'armslegs/*-lowerarm-scale-depth-incr': 2.8, 'armslegs/*-lowerarm-scale-horiz-incr': 2.8, 'armslegs/*-lowerarm-scale-vert-incr': 1.6, 'armslegs/*-upperarm-scale-depth-incr': 2., 'armslegs/*-upperarm-scale-horiz-incr': 2., 'armslegs/*-upperarm-shoulder-muscle-incr': 2.2, 'armslegs/*-hand-scale-incr': 3.4, 'torso/torso-scale-horiz-incr': 2., 'torso/torso-scale-depth-incr': 1.2, 'torso/torso-vshape-incr': 1.2, 'head/head-scale-vert-decr': 1.}, seed=7, scale=2.15, skin=((.27, .21, .19), (.15, .10, .10)), rot=.8, blood=.3, lumps=.05, glow=(1., .32, .05), cloth=None, eye=(1., .4, .05), eglow=4, claws=.05, spikes='titan', set='titan'),
 subject_x=dict(m={**MALE, U + 'maxmuscle-minweight': 1.2}, t={**GAUNT, 'armslegs/r-upperarm-muscle-incr': 3., 'armslegs/r-lowerarm-muscle-incr': 3., 'armslegs/r-lowerarm-scale-depth-incr': 4., 'armslegs/r-lowerarm-scale-horiz-incr': 4., 'armslegs/r-upperarm-scale-depth-incr': 3., 'armslegs/r-lowerarm-scale-vert-incr': 2.4, 'armslegs/r-hand-scale-incr': 3., 'armslegs/lowerlegs-height-incr': 1.2, 'head/head-back-scale-depth-incr': 1.}, seed=8, scale=1.28, skin=((.66, .64, .66), (.46, .42, .52)), rot=.45, blood=.3, lumps=.02, ribs=.7, glow=(.1, .75, 1.), cloth=dict(shirt=None, pants=(.60, .62, .60), boots=None, leg=1.0, tear=.56, dirt=.6), eye=(.3, .9, 1.), eglow=4, claws=.10, spikes='x', set='subject_x'),
)
SOL = dict(m={**MALE, U + 'averagemuscle-averageweight': .5, U + 'maxmuscle-averageweight': .5}, t={}, skin=((.66, .48, .38), (.56, .37, .29)), rot=0, blood=0, eye=(.3, .4, .45), set='soldier', solid=1)
for i, (n, sh, pn, v) in enumerate((('assault', (.24, .25, .18), (.24, .25, .18), (.12, .13, .10)), ('sniper', (.33, .30, .21), (.25, .23, .17), (.22, .20, .14)), ('medic', (.25, .28, .30), (.20, .22, .24), (.16, .17, .18)), ('engineer', (.34, .27, .17), (.20, .19, .17), (.13, .12, .11)))):
    C['ally_' + n] = dict(SOL, seed=20 + i, cloth=dict(shirt=sh, pants=pn, boots=(.09, .08, .06), sleeve=2., leg=2.05, tear=0, dirt=.35, camo=1, vest=v), role=n)
C['ally_medic']['m'] = {'african-male-young': 1, U + 'averagemuscle-averageweight': 1}; C['ally_medic']['skin'] = ((.33, .21, .15), (.27, .16, .11)); C['ally_engineer']['m'] = {'asian-male-young': 1, U + 'maxmuscle-averageweight': 1}

CIV = dict(SOL, set='npc')
C['ally_assault']['set'] = 'npc'
F_ = {'caucasian-female-young': 1, 'universal-female-young-averagemuscle-averageweight': 1}; OLD = {'caucasian-male-old': .75, 'caucasian-male-young': .25, 'universal-male-old-averagemuscle-averageweight': .7, 'universal-male-old-averagemuscle-maxweight': .3}
C['survivor_m'] = dict(CIV, seed=31, role='civ', hair=(.12, .09, .06), cloth=dict(shirt=(.27, .22, .15), pants=(.13, .15, .19), boots=(.10, .08, .06), sleeve=1.95, leg=2.0, tear=0, dirt=.7, plaid=0, vest=(.16, .17, .13)), civ=dict(hat='beanie', hatc=(.16, .17, .20), pack=(.20, .22, .15), scarf=(.30, .12, .09)))
C['survivor_f'] = dict(CIV, seed=32, m=F_, role='civ', skin=((.70, .52, .43), (.62, .43, .35)), hair=(.16, .08, .04), cloth=dict(shirt=(.17, .25, .26), pants=(.20, .18, .15), boots=(.11, .08, .06), sleeve=1.95, leg=2.0, tear=0, dirt=.55, vest=(.2, .18, .14)), civ=dict(hat='hair', hatc=(.15, .075, .04), pack=(.28, .18, .10), scarf=(.42, .38, .30)))
C['trader'] = dict(CIV, seed=33, m=OLD, role='civ', skin=((.62, .44, .35), (.52, .34, .27)), hair=(.42, .40, .38), cloth=dict(shirt=(.36, .28, .17), pants=(.15, .15, .13), boots=(.08, .06, .05), sleeve=1.95, leg=2.0, tear=0, dirt=.6, vest=(.30, .20, .11)), civ=dict(hat='cap', hatc=(.13, .15, .12), pack=(.24, .20, .13), scarf=(.20, .21, .23), vest=1, beard=(.40, .38, .36)))
C['doctor'] = dict(CIV, seed=34, m={'asian-female-young': .6, 'caucasian-female-young': .4, 'universal-female-young-averagemuscle-minweight': 1}, role='civ', skin=((.72, .55, .45), (.64, .46, .37)), hair=(.05, .04, .04), cloth=dict(shirt=(.62, .63, .60), pants=(.36, .38, .38), boots=(.09, .08, .08), sleeve=1.95, leg=2.0, tear=0, dirt=.45, vest=(.62, .63, .60)), civ=dict(hat='hair', hatc=(.045, .035, .035), pack=None, scarf=(.60, .61, .58)))
C['bandit_a'] = dict(CIV, seed=35, role='civ', cloth=dict(shirt=(.10, .10, .10), pants=(.20, .19, .15), boots=(.06, .05, .05), sleeve=1.95, leg=2.0, tear=0, dirt=.8, vest=(.17, .11, .07)), civ=dict(hat='hood', hatc=(.09, .09, .09), pack=None, scarf=(.10, .09, .09), vest=1, mask=1))
C['bandit_b'] = dict(CIV, seed=36, role='civ', m={**MALE, U + 'maxmuscle-averageweight': .6, U + 'maxmuscle-maxweight': .4}, cloth=dict(shirt=(.32, .08, .06), pants=(.12, .12, .13), boots=(.07, .06, .05), sleeve=.9, leg=2.0, tear=0, dirt=.8, vest=(.12, .12, .12)), civ=dict(hat='beanie', hatc=(.05, .05, .05), pack=(.13, .12, .10), scarf=(.42, .09, .07), vest=1, wrap=1))
C['wolf'] = dict(CIV, seed=37, role='civ', cloth=dict(shirt=(.33, .32, .27), pants=(.23, .23, .19), boots=(.09, .08, .06), sleeve=1.95, leg=2.0, tear=0, dirt=.5, camo=1, vest=(.21, .22, .16)), civ=dict(hat='cap', hatc=(.26, .26, .20), pack=(.22, .23, .16), scarf=(.14, .17, .13), vest=1, wrap=1))

C['arms'] = dict(C['ally_assault'], arms=1)
BASE = Base(); 
def cone(c, d, L, r, seg=7, rings=5, bend=.25, up=(0, 0, -1)):
    d = norm(np.array(d, float)); a = norm(np.cross(d, [.31, .2, .93])); b = np.cross(d, a); V = []; F = []
    for k in range(rings + 1):
        t = k / rings; rr = r * (1 - t) ** .8 + 1e-4; o = np.array(c) + d * L * t + np.array(up) * bend * L * t * t
        for j in range(seg): an = 2 * np.pi * j / seg; V.append(o + (a * np.cos(an) + b * np.sin(an)) * rr * (1 + .12 * np.sin(j * 3 + k)))
    for k in range(rings):
        for j in range(seg):
            p, q = k * seg + j, k * seg + (j + 1) % seg; F += [[p, q, p + seg], [q, q + seg, p + seg]]
    return np.array(V), np.array(F)
def rbox(c, s, R=None, bev=.18):
    """Коробка зі скошеними краями (підсумки, пластини, рюкзак)."""
    s = np.array(s, float) / 2; b = min(s) * 2 * bev; V = []; F = []
    for ax in range(3):
        for sg in (-1, 1):
            i, j = (ax + 1) % 3, (ax + 2) % 3; k = len(V)
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = np.zeros(3); p[ax] = sg * s[ax]; p[i] = u * (s[i] - b); p[j] = v * (s[j] - b); V.append(p)
            F += [[k, k + 1, k + 2], [k, k + 2, k + 3]] if sg > 0 else [[k, k + 2, k + 1], [k, k + 3, k + 2]]
    from scipy.spatial import ConvexHull
    V = np.array(V); h = ConvexHull(V); F = []
    for t, e in zip(h.simplices, h.equations):
        n = np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]]); F.append(t if n @ e[:3] > 0 else t[::-1])
    return (V if R is None else V @ np.array(R).T) + np.array(c), np.array(F)

def make(name):
    global SZ
    c = C[name]; SZ = 2048 if c.get('arms') else 1024; no = Noise(c['seed']); V, J = BASE.build(c['m'], {k: v for k, v in c['t'].items() if os.path.exists(f"{MH}/targets/{k.replace('*', 'l')}.target")})
    W = BASE.W; bF = BASE.F['body']; bT = BASE.FT['body']; tF = BASE.F['helper-tights']; tT = BASE.FT['helper-tights']; N = vnormals(V, bF); H = V[bF].max((0, 1))[1]
    I = BI; arm = sum(W[:, I[b + s]] for b in ('UpperArm', 'LowerArm', 'Hand', 'Fingers', 'FingerTips', 'Thumb') for s in SIDES); leg = sum(W[:, I[b + s]] for b in ('UpperLeg', 'LowerLeg', 'Foot', 'Toe') for s in SIDES)
    head = W[:, I['Head']] + W[:, I['Jaw']]
    # параметр уздовж кінцівки: 0 плече/стегно, 1 лікоть/коліно, 2 кисть/стопа, 3 кінець
    at = np.zeros(len(V)); lt = np.zeros(len(V))
    for s in SIDES:
        for tgt, ch, m in ((at, ('UpperArm', 'LowerArm', 'Hand', 'FingerTips'), arm), (lt, ('UpperLeg', 'LowerLeg', 'Foot', 'Toe'), leg)):
            side = (V[:, 0] > 0) == (s == 'L'); best = np.full(len(V), 1e9)
            for k in range(3):
                a, b = J[I[ch[k] + s]], J[I[ch[k + 1] + s]]; u = np.clip(((V - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); d = np.linalg.norm(V - a - u[:, None] * (b - a), axis=1); q = side & (d < best); best[q] = d[q]; tgt[q] = (k + u)[q]
    at = np.where(arm > .35, at, 0); lt = np.where(leg > .35, lt, 0)
    if c.get('lumps'):   # пухлини/нарости — справжнє зміщення геометрії
        k = c['lumps'] * smooth(.52, .75, no.fbm(V, 7, 2)) * (1 - smooth(.3, .6, head)) * (1 - .7 * smooth(1.9, 2.1, at)) * (1 - smooth(1.8, 2., lt)); V = V + N * k[:, None]; N = vnormals(V, bF)
    bv = BVHTree.FromPolygons([Vector(v) for v in V], bF.tolist()); rng = np.random.default_rng(0); D = norm(rng.normal(size=(36, 3))); used = np.unique(bF); ao = np.ones(len(V))
    for i in used:
        n = N[i]; o = Vector(V[i] + n * .004); h = 0; w = 0
        for d in D:
            q = d if d @ n > 0 else -d; k = q @ n; w += k
            if bv.ray_cast(o, Vector(q), .22)[0] is not None: h += k
        ao[i] = 1 - h / w
    # ---------- шкіра ----------
    groups = ['body', 'helper-l-eye', 'helper-r-eye', 'helper-upper-teeth', 'helper-lower-teeth', 'helper-tongue']
    allF = np.concatenate([BASE.F[g] for g in groups]); allT = np.concatenate([BASE.FT[g] for g in groups]); gid = np.concatenate([np.full(len(BASE.F[g]), i) for i, g in enumerate(groups)])
    idx, bc = raster(BASE.T[allT], allT, SZ); f = lambda a: interp(a, allF, idx, bc)
    P = f(V); A = f(ao); hd = f(head); aT = f(at); lT = f(lt); NN = f(N); g = gid[idx.ravel()]
    kk = .80 if c['rot'] else 1; a, b = np.array(c['skin'][0]) * kk, np.array(c['skin'][1]) * kk; m1 = no.fbm(P, 9, 4); m2 = no.fbm(P + 5, 38, 3); fine = no.fbm(P, 260, 2)
    col = a + (b - a) * smooth(.35, .65, m1)[:, None]; col = col * (.82 + .36 * m2)[:, None]; hgt = fine * .10 + m2 * .12; rough = .62 + .2 * m2
    rot = c['rot']; hY = J[I['Head'], 1]; eyeL = V[BASE.F['helper-l-eye'].ravel()].mean(0); eyeR = V[BASE.F['helper-r-eye'].ravel()].mean(0); er = np.linalg.norm(V[BASE.F['helper-l-eye'].ravel()] - eyeL, axis=1).max()
    mouth = V[BASE.F['helper-upper-teeth'].ravel()].mean(0) + [0, -.008, .02]
    if rot:
        vein = no.ridge(P, 16, 3); v = smooth(.80, .95, vein) * smooth(.4, .6, no.fbm(P + 9, 5, 2)); col = col * (1 - .55 * v[:, None] * np.array([.75, 1, .7])); hgt += v * .18
        br = smooth(.52, .70, no.fbm(P + 20, 6, 3)); col = col * (1 - rot * br[:, None] * np.array([.35, .60, .50]))
        w0 = no.fbm(P + 31, 8.5, 4); th = .70 - .13 * rot - .10 * c.get('flesh', 0); wd = smooth(th, th + .035, w0); rim = smooth(th - .05, th, w0) * (1 - wd)
        fl = np.array([.23, .045, .035]) * (.55 + .9 * no.ridge(P * [1, .35, 1], 60, 2))[:, None]; col = col * (1 - .65 * rim[:, None]); col = col * (1 - wd[:, None]) + fl * wd[:, None]; hgt += rim * .35 - wd * (.45 - .4 * no.ridge(P * [1, .3, 1], 60, 2)); rough = rough * (1 - wd) + .28 * wd
        if c.get('ribs'):
            tor = f(W[:, I['Chest']] + W[:, I['Spine']]); y = (P[:, 1] - J[I['Spine'], 1]) / (J[I['Neck'], 1] - J[I['Spine'], 1]); r = np.sin((P[:, 1] + np.abs(P[:, 0]) * .45) * 150) * smooth(.15, .3, y) * (1 - smooth(.72, .9, y)) * smooth(.6, .9, tor) * smooth(.03, .07, np.abs(P[:, 0])); hgt += r * .5 * c['ribs']; col = col * (1 + .16 * r[:, None] * c['ribs'])
        for e in (eyeL, eyeR): col = col * (1 - .75 * np.exp(-(np.linalg.norm((P - e) * [1, 1.15, .7], axis=1) / .024) ** 2)[:, None] * (g == 0)[:, None] * np.array([.8, 1, .95]))
        bl = c['blood']; dm = np.linalg.norm((P - mouth) * [1, .7, .8], axis=1); drip = no.fbm(P * [1, .12, 1], 90, 3)
        B = smooth(.35, .75, (1 - smooth(.012, .085, dm)) * bl * 1.5 + (drip - .5) * .9 * (dm < .16)) + smooth(1.35, 2.2, aT) * smooth(.42, .56, no.fbm(P + 3, 20, 3)) * bl * 1.1 + smooth(.60, .68, no.fbm(P + 44, 5, 4)) * bl
        B = np.clip(B, 0, 1) * (g != 1) * (g != 2); col = col * (1 - B[:, None] * .92) + np.array([.17, .012, .010]) * (B * .92)[:, None]; rough = rough * (1 - B) + .25 * B
        dirt = smooth(1.4, 2.6, lT) * .6 + .3 * smooth(.5, .7, no.fbm(P + 60, 12, 3)); col = col * (1 - .6 * dirt[:, None])
    else:
        red = np.exp(-(np.linalg.norm((P - mouth) * [1, 1.6, 1], axis=1) / .024) ** 2); col = col * (1 - red[:, None] * np.array([.12, .38, .32])); st = hd * smooth(-.07, -.03, -(P[:, 1] - mouth[1] - .02)) * smooth(-.02, .05, P[:, 2] - J[I['Head'], 2]); col = col * (1 - ((.24 * st * (.7 + .3 * smooth(.35, .65, fine))) if not c.get('civ') else (.0 if any('female' in q for q in c['m']) else .30) * st * (.6 + .4 * smooth(.35, .65, fine))))[:, None]
        col = np.where((aT > 1.93)[:, None], np.array([.07, .07, .065]) * (.7 + .6 * m2)[:, None], col); rough = np.where(aT > 1.93, .85, rough)
    scalp = hd * smooth(.02, .05, P[:, 1] - eyeL[1] - .025 * smooth(-.02, .06, P[:, 2]) ) * smooth(.0, .02, .055 - (P[:, 2] - eyeL[2] + .06)) * (g == 0)
    if name not in ('stalker', 'titan', 'subject_x', 'brute', 'runner'):
        hh = scalp * smooth(.40 if rot else .1, .55 if rot else .2, no.fbm(P + 80, 14, 3)) * (.6 + .4 * no.fbm(P * [1, .25, 1], 300, 2)); hc = np.array(c.get('hair', (.10, .08, .06))); col = col * (1 - hh[:, None]) + hc * hh[:, None] * (.6 + .8 * no.fbm(P * [1, .2, 1], 200, 2))[:, None]; hgt += hh * no.fbm(P * [1, .2, 1], 250, 2) * .5
    glow = np.zeros((len(P), 3)); 
    for k, e in ((1, eyeL), (2, eyeR)):
        q = g == k; d = np.linalg.norm((P[q] - e)[:, :2], axis=1) / er; front = P[q][:, 2] > e[2]; ec = np.tile(np.array([.70, .62, .55] if rot else [.82, .80, .78]), (q.sum(), 1)); ec = ec * (1 - .5 * smooth(.35, 1, d)[:, None] * np.array([.3, 1, 1])) if rot else ec
        ir = (d < .46) & front; ec[ir] = np.array(c['eye']) * (.55 + .45 * (d[ir] / .46))[:, None]; ec[(d < (.10 if rot else .19)) & front] = .02; ec[(np.abs(d - .46) < .05) & front] *= .35; col[q] = ec; rough[q] = .12; hgt[q] = .3
        if c.get('eglow'): glow[np.where(q)[0][ir]] = np.array(c['eye']) * min(1, c['eglow'] / 2)
    te = (g == 3) | (g == 4); col[te] = np.array([.55, .47, .30] if rot else [.85, .82, .74]) * (.6 + .6 * m2[te])[:, None]; rough[te] = .35; col[g == 5] = np.array([.35, .10, .10])
    if c.get('glow'):
        core = smooth(.90, .985, no.ridge(P + 12, 7, 3)) * smooth(.45, .62, no.fbm(P + 70, 4, 2)) * (g == 0); gc = np.array(c['glow']); ch = J[I['Chest']] + [0, .05 * H / 1.7, 0]; dd = np.linalg.norm((P - ch) * [1, 1, .3], axis=1); core = np.maximum(core, (1 - smooth(.03, .085, dd)) * (P[:, 2] > ch[2])); glow += gc * core[:, None]; col = col * (1 - core[:, None]) + gc * .5 * core[:, None]; hgt -= core * .3
    AO = .35 + .65 * A; col = np.clip(col * AO[:, None] ** 1.3, 0, 1)
    if c.get('wet'): rough = rough * .55
    img = lambda x: (np.clip(x, 0, 1).reshape(SZ, SZ, -1) * 255).astype(np.uint8)
    Image.fromarray(img(col)).save(f'{OUT}/{name}_skin.jpg', quality=90); Image.fromarray(height_to_normal(ndimage.gaussian_filter(hgt.reshape(SZ, SZ), .6), 9)).save(f'{OUT}/{name}_skin_n.png')
    orm = np.stack([A, rough, np.zeros_like(A)], -1); Image.fromarray(img(orm)).resize((512, 512)).save(f'{OUT}/{name}_skin_orm.jpg', quality=88)
    if glow.any(): Image.fromarray(img(glow)).resize((512, 512)).save(f'{OUT}/{name}_skin_e.jpg', quality=88)
    G = GLB(); sc = c.get('scale', 1.); root = G.skeleton(J * sc); prims = []
    ms = G.mat('skin', f'{name}_skin.jpg', f'{name}_skin_n.png', f'{name}_skin_orm.jpg', emtex=f'{name}_skin_e.jpg' if glow.any() else None, emis=(1, 1, 1) if glow.any() else None)
    # ---------- одяг ----------
    cl = c['cloth']; hide = np.zeros(len(V), bool)
    neckY = J[I['Neck'], 1]; waist = J[I['Hips'], 1] + .045
    def region(P, aT, lT, arm_, leg_):
        """>0 — тканина є; повертає (шорстка маска, код: 0 сорочка, 1 штани, 2 взуття)"""
        k = np.where((lT > cl.get('bootline', 1.72)) & (cl['boots'] is not None), 2, np.where((P[:, 1] > waist) | (arm_ > .4), 0, 1)); s = np.ones(len(P))
        coll = neckY + .015 - .5 * np.maximum(P[:, 2] - J[I['Neck'], 2] - .03, 0) * .9
        s0 = np.minimum(np.where(arm_ > .3, (cl.get('sleeve', 0) - aT) * 3, 1), (coll - P[:, 1]) * 40) if cl['shirt'] else np.full(len(P), -1.)
        s1 = np.where(leg_ > .3, (cl['leg'] - lT) * 3, 1); tn = no.fbm(P + 90, 9, 4); th = cl['tear']
        r = np.where(k == 0, s0, np.where(k == 1, s1, 1.)); return np.where((k < 2) & (th > 0), np.minimum(r, (tn - (1 - th) + .06 + .0) * 12 + .25), r), k, r
    if cl:
        tv = np.unique(tF); rm = np.full(len(V), -1); rm[tv] = np.arange(len(tv)); F = rm[tF]; X = V[tv].copy(); nb = [set() for _ in tv]
        for t in F:
            for p in range(3): nb[t[p]] |= {t[(p + 1) % 3], t[(p + 2) % 3]}
        nb = [np.array(list(q)) for q in nb]; _, k0, _ = region(V[tv], at[tv], lt[tv], arm[tv], leg[tv]); Y = X.copy()
        for _ in range(3): Y = np.where((k0 < 2)[:, None], .5 * Y + .5 * np.array([Y[q].mean(0) for q in nb]), Y)
        Nt = vnormals(Y, F); loose = np.choose(k0, [.016, .012, .010]) + .016 * no.fbm(X, 14, 2) * (k0 < 2) + (.010 * smooth(.55, 0, np.abs(lt[tv] - cl['leg'])) if cl['boots'] is None else 0)
        ds = ((Y - X) * Nt).sum(1); Y = Y + Nt * (np.maximum(-ds, 0) + loose)[:, None]; Nt = vnormals(Y, F)
        if c.get('solid'): 
            bl_ = (k0 == 1) & (lt[tv] > 1.45); Y[bl_] += Nt[bl_] * .008   # напуск штанів на берці
        uv = BASE.T[tT]; lo, hi = uv.min((0, 1)), uv.max((0, 1)); uv = (uv - lo) / (hi - lo) * .98 + .01; i2, b2 = raster(uv, tT, SZ); h = lambda a: interp(a, tF, i2, b2)
        P = h(V); aT, lT, ar, lg = h(at), h(lt), h(arm), h(leg); mask, k, hard = region(P, aT, lT, ar, lg); Yi = interp(Y, F, i2, b2)
        cs = [np.array(cl[q] or (0, 0, 0)) for q in ('shirt', 'pants', 'boots')]; col = np.stack(cs)[k]
        if cl.get('camo'):
            q = no.fbm(P * [1, .8, 1], 13, 3); q2 = no.fbm(P * [1, .7, 1] + 40, 17, 3); cam = np.ones(len(P)); cam = np.where(q > .55, .62, cam); cam = np.where(q2 > .57, 1.35, cam); cam = np.where(q2 < .40, .42, cam); col = np.where((k < 2)[:, None], col * cam[:, None], col)
        if cl.get('plaid'): 
            pl = (np.sin(P[:, 0] * 160) > .55) * .5 + (np.sin(P[:, 1] * 160) > .55) * .5; col = np.where((k == 0)[:, None], col * (1 - .45 * pl[:, None]) + np.array([.16, .02, .02]) * pl[:, None] * .7, col)
        if cl.get('hivis'):
            st = (np.abs(P[:, 1] - (waist + .13)) < .025) | (np.abs(P[:, 1] - (waist + .30)) < .022) & (ar < .3); col = np.where((st & (k == 0))[:, None], [.62, .63, .58], col)
        wr = no.ridge(P * [1, 1.9, 1], 9, 3); wj = smooth(.35, 0, np.abs(aT - 1)) * (ar > .3) + smooth(.35, 0, np.abs(lT - 1)) * (lg > .3) + smooth(.6, 0, np.abs(lT - 1.65)) * (lg > .3) + .5
        hg = np.where(k < 2, wr * (.8 + wj) * 1.1 + no.fbm(P, 30, 3) * .5, no.fbm(P, 60, 3) * .5 + (np.abs(((lT * 14) % 1) - .5) < .12) * .3 * (NN[:, 2].mean() < 9)); weave = (np.sin(P[:, 0] * 2600) * np.sin(P[:, 1] * 2600)) * .06; hg = hg + weave * (k < 2)
        seam = np.minimum(np.abs(P[:, 0]) if True else 9, 9); hg = np.where((k == 0) & (seam < .004) & (P[:, 2] > 0), hg - .5, hg); belt = np.abs(P[:, 1] - waist) < .018; col = np.where((belt & (ar < .3))[:, None], [.06, .05, .04], col); hg = np.where(belt & (ar < .3), 1.6, hg)
        pk = (np.abs(lT - .62) < .13) & (np.abs(P[:, 0]) > J[I['UpperLegL'], 0] + .055) & (k == 1); hg = np.where(pk, hg + .5, hg)
        col = col * (.62 + .55 * wr * .7 + .25 * no.fbm(P, 50, 3))[:, None]; dt = cl['dirt']; dn = np.clip(smooth(.42, .68, no.fbm(P + 14, 7, 4)) + smooth(1.0, 2.2, lT) * .7, 0, 1) * dt; col = col * (1 - .55 * dn[:, None]) + np.array([.12, .095, .065]) * .5 * dn[:, None]
        if c['blood']:
            q = no.fbm(P * [1, .45, 1] + 27, 7.5, 4) + .20 * smooth(.28, 0, np.abs(P[:, 1] - neckY + .1)) * (P[:, 2] > 0); B = smooth(.60 - .1 * c['blood'], .70 - .1 * c['blood'], q); col = col * (1 - .9 * B[:, None]) + np.array([.13, .010, .008]) * .9 * B[:, None]
        edge = smooth(.35, .0, mask); col = col * (1 - .5 * edge[:, None]); aoC = interp(ao[tv] * 0 + 1, F, i2, b2); al = (mask > 0).astype(float)
        crease = .75 + .25 * smooth(0, .3, np.abs(P[:, 0])) ; rgba = np.concatenate([np.clip(col * crease[:, None], 0, 1), al[:, None]], 1)
        Image.fromarray(img(rgba)).save(f'{OUT}/{name}_cloth.png'); Image.fromarray(height_to_normal(ndimage.gaussian_filter(hg.reshape(SZ, SZ), .8), 7)).save(f'{OUT}/{name}_cloth_n.png')
        mb, _, hb = region(V, at, lt, arm, leg); hide = (hb if c.get('solid') else mb) > .45; hide &= head < .2; hide |= (lt > 1.8) & (leg > .3) & (cl['boots'] is not None)
        tri = np.array([region(Y[F].mean(1), at[tF].mean(1), lt[tF].mean(1), arm[tF].mean(1), leg[tF].mean(1))[2] > -.5])[0]; F2, T2, tF2 = F[tri], tT[tri], tF[tri]
        mc = G.mat('cloth', f'{name}_cloth.png', f'{name}_cloth_n.png', rough=.92, cutoff=.5, double=True)
        
        if c.get('arms'): q = arm[tF2].min(1) > .55; F2, T2 = F2[q], T2[q]
        prims.append(part(G, Y * sc, Nt, (BASE.T - lo) / (hi - lo) * .98 + .01, F2, T2, W[tv], mc))
    CF = F if cl else None; F = np.concatenate([BASE.F[g] for g in groups]); T = allT; keep = ~hide[F].all(1) & ((arm[F].min(1) > .55) | (not c.get('arms'))); prims.insert(0, part(G, V * sc, vnormals(V, np.concatenate([BASE.F[q] for q in groups])), BASE.T, F[keep], T[keep], W, ms))
    # ---------- кістяні/механічні деталі ----------
    ex = {'bone': [], 'gear': [], 'glow': []}
    def add(kind, VF, bone, col): ex[kind].append((VF[0], VF[1], BI[bone], col))
    def surf(p, d):
        r = bv.ray_cast(Vector(p + np.array(d) * .8), Vector(-np.array(d, float)), 1.); return np.array(r[0]) if r[0] is not None else np.array(p)
    bc_ = (.62, .55, .42) if name != 'stalker' else (.10, .09, .09)
    if c.get('claws'):
        for s in SIDES:
            for fi in range(1, 6):
                tip = V[BASE.joints[f'finger{fi}-3.{s}____tail']].mean(0); pr = V[BASE.joints[f'finger{fi}-3.{s}____head']].mean(0); k = c['claws'] * (1.8 if name == 'subject_x' and s == 'R' else .5 if name == 'subject_x' else 1) * (.6 if fi in (1, 5) else 1); add('bone', cone(pr * .35 + tip * .65, tip - pr, k, .0065 + k * .07, 6, 5, .3, (0, -.3, .9)), ('Thumb' if fi == 1 else 'FingerTips') + s, bc_)
    if c.get('spikes'):
        rg = np.random.default_rng(3); n = 9
        for k in range(n):
            t = k / (n - 1); p = J[I['Hips']] * (1 - t) + J[I['Neck']] * t; q = surf(p, (0, 0, -1)); b = 'Hips' if t < .15 else 'Spine' if t < .5 else 'Chest'; Lk = {'back': .10, 'titan': .16, 'x': .05}[c['spikes']] * (.5 + np.sin(t * np.pi)); add('bone', cone(q + [0, 0, .02], (0, .5, -1), Lk, .022 if c['spikes'] != 'titan' else .035, 7, 5, .3, (0, 1, 0)), b, bc_)
        if c['spikes'] == 'titan':
            for s, x in (('L', 1), ('R', -1)):
                for k in range(9):
                    d = norm(np.array([x * rg.uniform(.2, 1), rg.uniform(.3, 1), rg.uniform(-.8, .5)])); q = surf(J[I['UpperArm' + s]], d); add('bone', cone(q - d * .03, d, rg.uniform(.08, .24), rg.uniform(.02, .04), 7, 5, .2), 'Shoulder' + s, bc_)
                for k in range(5):
                    p = J[I['LowerArm' + s]] * (1 - k / 5) + J[I['Hand' + s]] * k / 5; d = norm(np.array([x, .5, -.4])); q = surf(p, d); add('bone', cone(q - d * .02, d + [0, -.8, 0], .13 - k * .012, .028, 7, 4, .2), 'LowerArm' + s, bc_)
        if c['spikes'] == 'x':
            for k in range(6):
                p = J[I['LowerArmR']] * (1 - k / 6) + J[I['HandR']] * k / 6; q = surf(p, (-.8, .3, -.5)); add('bone', cone(q, (-.6, .0, -.8), .20 - k * .02, .022, 6, 5, .35, (0, -1, 0)), 'LowerArmR', (.50, .52, .60))
            for x in (-.05, .0, .05): q = surf(J[I['Chest']] + [x, .08, 0], (0, 0, -1)); add('gear', cone(q + [0, 0, .01], (x * 4, .2, -1), .16, .012, 8, 6, -.9, (0, 1, 0)), 'Chest', (.08, .08, .09)); add('glow', rbox(q + [x * .5, -.03, -.03], (.028, .07, .028)), 'Chest', c['glow'])
    if c.get('plates'):
        for s, x in (('L', 1), ('R', -1)):
            q = surf(J[I['UpperArm' + s]] + [0, .02, 0], norm(np.array([x, .9, 0]))); add('gear', rbox(q + np.array([x * .005, .0, 0]), (.19, .018, .20), euler(z=-x * 42)), 'Shoulder' + s, (.20, .16, .13))
            for k in range(3): d = norm(np.array([x, .9, 0])); add('bone', cone(q + [x * .02 * k, 0, (k - 1) * .06], d, .09, .013), 'Shoulder' + s, (.22, .20, .18))
    if c.get('solid') and not c.get('arms'):
        v = np.array(cl['vest']); r = c['role']; ch, sp = J[I['Chest']], J[I['Spine']]; fz = lambda y, x=0: surf(np.array([x, y, ch[2]]), (0, 0, 1))[2]; bz = lambda y, x=0: surf(np.array([x, y, ch[2]]), (0, 0, -1))[2]; top = J[I['Neck'], 1]
        civ = c.get('civ')
        if not civ or civ.get('vest'):
            tv2 = tv; sel = (np.abs(Y[CF].mean(1)[:, 0]) < .172) & (Y[CF].mean(1)[:, 1] < top - .035) & (Y[CF].mean(1)[:, 1] > waist + .035) & (arm[tF].mean(1) < .55); vf = CF[sel]; ids = np.unique(vf); rr = np.full(len(Y), -1); rr[ids] = np.arange(len(ids)); VV = Y[ids] + Nt[ids] * .026; f3 = rr[vf]
            import collections; e = collections.Counter(tuple(sorted((t[i], t[(i + 1) % 3]))) for t in f3 for i in range(3)); rim = [(t[i], t[(i + 1) % 3]) for t in f3 for i in range(3) if e[tuple(sorted((t[i], t[(i + 1) % 3])))] == 1]; base = len(VV); VV = np.concatenate([VV, Y[ids] - Nt[ids] * .004]); f3 = np.concatenate([f3, np.array([[b_, a_, a_ + base] for a_, b_ in rim]), np.array([[b_, a_ + base, b_ + base] for a_, b_ in rim])])
            ex['gear'].append((VV, f3, W[tv][ids].repeat(1, 0) if False else np.concatenate([W[tv][ids]] * 2), v))
            y0 = waist + .10
            for k in (-1, 0, 1): add('gear', rbox((k * .078, y0, fz(y0, k * .07) + .062), (.070, .125, .042)), 'Spine', v * .85); add('gear', rbox((k * .078, y0 + .055, fz(y0, k * .07) + .066), (.074, .03, .046)), 'Spine', v * .7)
            add('gear', rbox((0, top - .145, fz(top - .14) + .038), (.25, .19, .022)), 'Chest', v * .95); add('gear', rbox((.085, top - .09, fz(top - .09, .08) + .055), (.05, .10, .03)), 'Chest', (.05, .05, .05)); add('gear', cone((.10, top - .05, fz(top - .09, .08) + .055), (0, 1, 0), .16, .004, 5, 3, 0), 'Chest', (.03, .03, .03))
            bw = {'assault': (.27, .30, .12), 'sniper': (.24, .24, .08), 'medic': (.30, .36, .16), 'engineer': (.32, .38, .18)}.get(r); bw and add('gear', rbox((0, top - .20, bz(top - .2) - .035 - bw[2] / 2), bw), 'Chest', v * 1.1); bw and add('gear', rbox((0, top - .24, bz(top - .2) - .045 - bw[2]), (bw[0] * .7, bw[1] * .4, .05)), 'Chest', v * .9)
            if r == 'medic':
                for z in (bz(top - .2) - .075 - bw[2], fz(top - .14) + .052): add('gear', rbox((0, top - .16, z), (.10, .032, .008)), 'Chest', (.75, .04, .03)); add('gear', rbox((0, top - .16, z), (.032, .10, .008)), 'Chest', (.75, .04, .03))
            if r == 'engineer':
                add('gear', cone((.13, top - .36, bz(top - .2) - .14), (0, 1, 0), .5, .016, 8, 3, 0), 'Chest', (.45, .22, .05)); add('gear', rbox((-.16, top - .25, bz(top - .2) - .1), (.05, .22, .05)), 'Chest', (.10, .10, .11))
            for s, x in (('L', 1), ('R', -1)):
                kn = J[I['LowerLeg' + s]]; q = surf(kn, (0, 0, 1)); add('gear', rbox(q + [0, 0, .028], (.105, .14, .035)), 'LowerLeg' + s, v * .8); add('gear', rbox(J[I['UpperLeg' + s]] + [x * .115, -.16, 0], (.045, .15, .11)), 'UpperLeg' + s, v * .9)
                q = surf(J[I['LowerArm' + s]], (x * .5, .2, -.8)); add('gear', rbox(q, (.075, .08, .06)), 'LowerArm' + s, v * .8)
        # шолом: купол зі скальпа
        hc = np.array([0, eyeL[1] + .045, J[I['Head'], 2] + .012]); u, w_ = np.meshgrid(np.linspace(0, 2 * np.pi, 25)[:-1], np.linspace(0, 1, 9)); hr = np.abs(V[BASE.F['body'].ravel()][(head[BASE.F['body'].ravel()] > .8) & (V[BASE.F['body'].ravel()][:, 1] > eyeL[1])][:, 0]).max(); zz = V[BASE.F['body'].ravel()][(head[BASE.F['body'].ravel()] > .8) & (V[BASE.F['body'].ravel()][:, 1] > eyeL[1] + .04)]; z0, z1 = zz[:, 2].min(), zz[:, 2].max(); hc[2] = (z0 + z1) / 2; th = w_ * np.pi / 2; low = -.055 * smooth(.2, -.4, np.cos(u - np.pi / 2)) - .03 * np.abs(np.cos(u)) ** 3
        if civ:
            hat = civ['hat']; tk = {'beanie': .021, 'cap': .019, 'hood': .034, 'hair': .021}[hat]; low = -.055 * smooth(.2, -.4, np.cos(u - np.pi / 2)) - .03 * np.abs(np.cos(u)) ** 3; low = low * {'beanie': .75, 'cap': .35, 'hood': 2.6, 'hair': 1.15}[hat]; hr += tk - .022; z1 += tk - .022; z0 -= tk - .022 + (.022 if hat == 'hair' else 0)
            if hat in ('hair', 'hood'): low = low * smooth(.75, .2, np.sin(u)) + .012 * (np.sin(u) > .6)
        hv = np.stack([np.cos(u) * np.cos(th) ** (.72 if civ else 1) * (hr + .022), np.sin(th) * (H - hc[1] + (.02 if not civ else tk)) + low * (1 - w_) * 1.1, np.sin(u) * np.cos(th) ** (.72 if civ else 1) * ((z1 - z0) / 2 + .024)], -1).reshape(-1, 3) + hc; hf = [t for a_ in range(8) for b_ in range(24) for t in ([a_ * 24 + b_, (a_ + 1) * 24 + b_, a_ * 24 + (b_ + 1) % 24], [a_ * 24 + (b_ + 1) % 24, (a_ + 1) * 24 + b_, (a_ + 1) * 24 + (b_ + 1) % 24])]; k = len(hv); inner = (hv - hc) * .93 + hc; hf += [t for b_ in range(24) for t in ([b_, (b_ + 1) % 24, b_ + k], [(b_ + 1) % 24, (b_ + 1) % 24 + k, b_ + k])]; add('gear', (np.concatenate([hv * 1. if not civ else hc + (hv - hc) * (1 + (.018 * np.sin(np.arange(len(hv)) * 2.4) if hat == 'hair' else .012 * np.sin(np.arange(len(hv)) * 1.7))[:, None]), inner]), np.array(hf)), 'Head', np.array(civ['hatc']) if civ else np.array(cl['shirt']) * (.7 if r != 'sniper' else .9))
        if not civ:
            add('gear', rbox((0, hc[1] + .055, z1 + .028), (.05, .045, .03)), 'Head', (.05, .05, .05))
            for x in (-1, 1): add('gear', rbox((x * (hr + .012), hc[1] - .045, hc[2] - .005), (.03, .075, .06)), 'Head', (.07, .07, .065)); add('gear', rbox((x * (hr + .024), hc[1] + .03, hc[2]), (.012, .02, .10)), 'Head', (.05, .05, .05))
            if r in ('assault', 'engineer'): add('gear', rbox((0, hc[1] + .02 if r == 'assault' else hc[1] - .033, z1 + .022), (.15, .055, .035)), 'Head', (.04, .05, .055))
        if civ:
            neck = V[BASE.joints['neck01____head']].mean(0)
            if hat == 'cap': add('gear', rbox((0, hc[1] + .018, z1 + .055), (.15, .010, .095), euler(x=12)), 'Head', np.array(civ['hatc']) * .8)
            if hat == 'beanie': uu = np.linspace(0, 2 * np.pi, 25)[:-1]; ring = [(np.array([np.cos(q) * (hr + .026), y, np.sin(q) * ((z1 - z0) / 2 + .029)]) + hc + [0, -.055 * float(smooth(.2, -.4, np.cos(q - np.pi / 2))) * .75, 0]) for y in (-.012, .028) for q in uu]; add('gear', (np.array(ring), np.array([t_ for q in range(24) for t_ in ([q, (q + 1) % 24, q + 24], [(q + 1) % 24, (q + 1) % 24 + 24, q + 24], [q, q + 24, (q + 1) % 24], [(q + 1) % 24, q + 24, (q + 1) % 24 + 24])])), 'Head', np.array(civ['hatc']) * 1.25)
            if hat == 'hair':
                for k in range(5): add('gear', cone((0, hc[1] - .01 - k * .035, z0 - .012 - .012 * np.sin(k)), (0, -1, -.25 + k * .1), .075, .034 - k * .004, 9, 4, .1), 'Head', np.array(civ['hatc']) * (.9 + .1 * (k % 2)))
            if civ.get('beard'):
                for k in range(15): a_ = (k - 7) / 7.; add('gear', cone(np.array([a_ * .058, mouth[1] - .030 + .028 * a_ * a_, 0]) + [0, 0, surf(np.array([a_ * .052, mouth[1] - .030 + .03 * a_ * a_, mouth[2]]), (0, 0, 1))[2] - .008], (a_ * .5, -1, .35), .055, .015, 6, 4, .2), 'Jaw', np.array(civ['beard']) * (.8 + .3 * (k % 3) / 2))
            if civ.get('mask'):
                mz = surf(np.array([0, mouth[1], mouth[2]]), (0, 0, 1))[2]; add('gear', rbox((0, mouth[1] - .002, mz - .002), (.092, .085, .06), None, .35), 'Head', (.05, .055, .05))
                for x in (-1, 1): add('gear', cone((x * .036, mouth[1] - .018, mz + .010), (x * .8, -.35, .7), .042, .030, 12, 3, 0), 'Head', (.09, .10, .07)); add('gear', rbox((x * .034, eyeL[1], mz + .006), (.054, .042, .016)), 'Head', (.03, .04, .045))
            if civ.get('wrap'):
                w0 = V[BASE.F['body'].ravel()]; q = head[BASE.F['body'].ravel()] > .5; w0 = w0[q]; uu = np.linspace(0, 2 * np.pi, 25)[:-1]; ys = (eyeL[1] - .030, mouth[1] + .012, mouth[1] - .025, mouth[1] - .062); rg_ = []
                for iy, y in enumerate(ys):
                    s_ = w0[np.abs(w0[:, 1] - y) < .012]; cx, rx = 0, np.abs(s_[:, 0]).max() + .009; zf, zb = s_[:, 2].max() + .009, s_[:, 2].min() - .006; rg_ += [np.array([np.cos(q_) * rx, y, (zf + zb) / 2 + np.sin(q_) * (zf - zb) / 2]) for q_ in uu]
                add('gear', (np.array(rg_), np.array([t_ for i_ in range(3) for q_ in range(24) for t_ in ([i_ * 24 + q_, i_ * 24 + (q_ + 1) % 24, i_ * 24 + q_ + 24], [i_ * 24 + (q_ + 1) % 24, i_ * 24 + (q_ + 1) % 24 + 24, i_ * 24 + q_ + 24])])), 'Head', np.array(civ['scarf']))
            if civ.get('pack'):
                pc = np.array(civ['pack']); zb = bz(top - .22); add('gear', rbox((0, top - .23, zb - .085), (.29, .40, .15), None, .3), 'Chest', pc); add('gear', rbox((0, top - .28, zb - .18), (.21, .20, .05), None, .3), 'Chest', pc * .85); add('gear', rbox((0, top - .05, zb - .09), (.30, .06, .17), None, .3), 'Chest', pc * 1.15); add('gear', rbox((0, top + .012, zb - .09), (.36, .095, .095), None, .42), 'Chest', pc * .7)
                for x in (-1, 1): [add('gear', rbox((x * .105, top - .06 - k * .055, fz(top - .06 - k * .055, x * .105) + .024 + (.03 if civ.get('vest') else 0)), (.045, .064, .02)), 'Chest', pc * .7) for k in range(5)]
            if civ.get('coat'):   # поли халата
                for x in (-1, 1):
                    for sd in (-1, 1): add('gear', rbox(J[I['UpperLeg' + ('L' if x > 0 else 'R')]] + [x * .02, -.17, sd * .095], (.17, .40, .012)), 'UpperLeg' + ('L' if x > 0 else 'R'), np.array(civ['coat']))
                    add('gear', rbox(J[I['UpperLeg' + ('L' if x > 0 else 'R')]] + [x * .105, -.17, 0], (.012, .40, .19)), 'UpperLeg' + ('L' if x > 0 else 'R'), np.array(civ['coat']))
        # балаклава/шарф
        q = V[BASE.joints['neck01____head']].mean(0); u, w_ = np.meshgrid(np.linspace(0, 2 * np.pi, 21)[:-1], np.linspace(0, 1, 5)); rr = .078 + .012 * np.sin(w_ * np.pi) + .006 * np.sin(u * 5 + w_ * 6); add('gear', (np.stack([np.cos(u) * rr, w_ * .075 - .01, np.sin(u) * rr * 1.02 + .012], -1).reshape(-1, 3) + q, np.array([t for a_ in range(4) for b_ in range(20) for t in ([a_ * 20 + b_, (a_ + 1) * 20 + b_, a_ * 20 + (b_ + 1) % 20], [a_ * 20 + (b_ + 1) % 20, (a_ + 1) * 20 + b_, (a_ + 1) * 20 + (b_ + 1) % 20])])), 'Neck', np.array(civ['scarf']) if civ else np.array(cl['shirt']) * .8)
    for kind, mk in (('bone', dict(rough=.55)), ('gear', dict(rough=.85)), ('glow', dict(rough=.4, emis=c.get('glow', (1, 1, 1))))):
        if not ex[kind]: continue
        vs, ns, fs, ws, cs = [], [], [], [], []; o = 0
        for v_, f_, b_, col_ in ex[kind]:
            if kind != 'bone' and len(v_) < 60 or kind == 'gear' and len(v_) == 24: v_ = v_[f_].reshape(-1, 3); f_ = np.arange(len(v_)).reshape(-1, 3)
            n = vnormals(v_, f_); w = np.zeros((len(v_), len(BONES)), np.float32)
            if isinstance(b_, np.ndarray): w = b_
            else: w[:, b_] = 1
            s_ = (.75 + .5 * no.fbm(v_, 40, 2)) * (np.linspace(.35, 1.1, len(v_)) if kind == 'bone' else 1); cs.append(np.concatenate([np.clip(np.array(col_)[None] * s_[:, None], 0, 1), np.ones((len(v_), 1))], 1)); vs.append(v_); ns.append(n); fs.append(f_ + o); ws.append(w); o += len(v_)
        v_ = np.concatenate(vs); prims.append(G.prim(v_ * sc, np.concatenate(ns), v_[:, [0, 1]] * 3 + v_[:, [2, 2]], np.concatenate(fs), G.mat(kind, **mk), np.concatenate(ws), np.concatenate(cs)))
    G.j['meshes'].append(dict(name=name, primitives=prims)); G.j['nodes'].append(dict(name='Body', mesh=0, skin=0)); G.j['scenes'][0]['nodes'].append(len(G.j['nodes']) - 1)
    from anims import clips
    if c.get('arms'): G.save(f'{OUT}/{name}.glb'); return
    for n, (g_, h_, d_) in clips(c['set'], Rig(J * sc)).items(): r_ = Rig(J * sc); G.anim(n, d_, root, r_.local(g_), h_, J)
    G.save(f'{OUT}/{name}.glb'); print(name, 'tris', sum(G.j['accessors'][p['indices']]['count'] for p in prims) // 3, 'H %.2f' % (H * sc), os.path.getsize(f'{OUT}/{name}.glb') // 1024, 'KB', flush=True)

def part(G, V, N, UV, F, T, W, mat):
    key = F.ravel().astype(np.int64) * 100000 + T.ravel(); u, i = np.unique(key, return_inverse=True); v = u // 100000; t = u % 100000; uv = UV[t].copy(); uv[:, 1] = 1 - uv[:, 1]
    return G.prim(V[v], N[v], uv, i.reshape(-1, 3), mat, W[v])
if __name__ == '__main__':
    from multiprocessing import Pool
    L = sys.argv[1:] or list(C); 
    with Pool(4) as p: p.map(make, L, 1)
