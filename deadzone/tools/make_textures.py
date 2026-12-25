"""Безшовні PBR-текстури (власна генерація): <name>_a.jpg, _n.png, _o.jpg (AO,Rough,Metal)."""
import numpy as np, os, sys
from scipy import ndimage
from PIL import Image, ImageDraw
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/textures/'); FX = O + '../fx/'; S = 1024
Y, X = np.meshgrid(np.arange(S) / S, np.arange(S) / S, indexing='ij')
def ns(f, seed, fy=None, dx=0, dy=0):
    fy = fy or f; g = np.random.default_rng(seed).random((fy, f)); return ndimage.map_coordinates(g, [((Y + dy) * fy), ((X + dx) * f)], order=1 if f > 200 else 3, mode='grid-wrap')
def fbm(f, seed, o=5, fy=None, **k):
    r = 0; a = .5; t = 0; fy = fy or f
    for i in range(o):
        if max(f, fy) * 2 ** i > S: break
        r = r + a * ns(f * 2 ** i, seed + i, fy * 2 ** i, **k); t += a; a *= .5
    return r / t
def ridge(f, s, o=4): return 1 - np.abs(2 * fbm(f, s, o) - 1)
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): t = t[..., None] if np.ndim(t) == 2 else t; return np.asarray(a) * (1 - t) + np.asarray(b) * t
def cracks(s, w=.012, f=5, th=.0): 
    a = fbm(f, s, 5); return sm(w * 1.0, 0, np.abs(a - .5)) * sm(.50, .66, fbm(3, s + 9, 3))
def save(n, col, h, rough, metal=0, st=6, ao=None):
    col = np.broadcast_to(np.asarray(col, float) if np.ndim(col) == 3 else np.asarray(col, float)[None, None], (S, S, 3)); bl = ndimage.gaussian_filter(h, 12, mode='wrap'); a = np.clip(1 - np.maximum(bl - h, 0) * 1.2, .35, 1) if ao is None else ao
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5; v = np.stack([-gx * st, gy * st, np.ones_like(h) * .35], -1); v /= np.linalg.norm(v, axis=-1, keepdims=True)
    I = lambda q: Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8)); I(col * (a ** .7)[..., None]).save(O + n + '_a.jpg', quality=88); I(v * .5 + .5).resize((S // 1, S // 1)).save(O + n + '_n.png'); I(np.stack([a, np.broadcast_to(rough, (S, S)), np.broadcast_to(metal, (S, S))], -1)).resize((512, 512)).save(O + n + '_o.jpg', quality=85)
G = lambda v: v[..., None] * np.ones(3)
def asphalt():
    g = ns(400, 1); g2 = ns(256, 2); st = sm(.62, .8, g); m = fbm(4, 3); c = np.maximum(cracks(5), cracks(17, .009, 7)); wet = sm(.52, .62, fbm(3, 30, 4)); col = G(.13 + .10 * m + .13 * st * g2) * [1, .99, .96]; col = mix(col, [.03, .03, .03], c * .9); col = mix(col, col * .55, wet); dirt = sm(.55, .75, fbm(6, 40)); col = mix(col, [.17, .145, .11], dirt * .5); save('asphalt', col, g * .35 + st * .25 + m * .4 - c * .9, .88 - .62 * wet, st=5)
def concrete():
    m = fbm(4, 50, 6); f = fbm(64, 51, 3); c = cracks(52); pit = sm(.90, .96, ns(210, 53)); stn = sm(.5, .75, fbm(5, 54, 4, fy=2)); col = mix(G(.36 + .16 * m + .06 * f) * [1, .98, .94], [.22, .19, .15], stn * .55); big = sm(.35, .7, fbm(2, 57, 5)); col = col * (.80 + .32 * big)[..., None]; col = mix(col, [.13, .125, .115], c * .75); save('concrete', col, m * .5 + f * .16 - pit * .25 - c * .6, .86 - .1 * m, st=5)
def panel():
    m = fbm(4, 60, 6); u, v = (X * 2) % 1, (Y * 2) % 1; j = np.maximum(sm(.012, .004, np.minimum(u, 1 - u)), sm(.012, .004, np.minimum(v, 1 - v))); drip = sm(.5, .8, fbm(28, 61, 3, fy=2)) * sm(1, .1, v); col = mix(G(.40 + .14 * m) * [1, .97, .9], [.17, .14, .11], drip * .65); col = mix(col, [.07, .07, .07], j); h = sum(sm(.018, .008, np.hypot(u - a, v - b)) for a in (.1, .9) for b in (.1, .9)); save('panel', mix(col, [.1, .09, .08], h), m * .5 + fbm(64, 62, 3) * .25 - j * 1.2 - h, .85, st=5)
def brick():
    r, k = 16, 6; row = np.floor(Y * r); xo = X * k + (row % 2) * .5; b = np.floor(xo) % k; u, v = xo % 1, (Y * r) % 1; wob = (fbm(40, 70, 3) - .5) * .06; e = np.minimum(np.minimum(u, 1 - u) * (r / k) * 1.0, np.minimum(v, 1 - v)) + wob; body = sm(.05, .13, e); rnd = np.random.default_rng(3).random((r, k))[row.astype(int) % r, b.astype(int)]; rn2 = np.random.default_rng(4).random((r, k))[row.astype(int) % r, b.astype(int)]
    col = mix(mix([.30, .13, .085], [.40, .22, .14], rnd), [.16, .10, .08], sm(.75, .95, rn2)) * (.75 + .5 * fbm(32, 71, 4))[..., None]; soot = sm(.45, .75, fbm(3, 72)); col = mix([.33, .31, .28] * (.8 + .4 * fbm(100, 73, 2))[..., None], col, body); col = mix(col, col * .42, soot); chip = sm(.66, .74, fbm(18, 75, 4)); save('brick', mix(col, [.36, .28, .23], chip * body * .5), body * (.8 + .3 * rnd) + fbm(80, 74, 3) * .3 - chip * .4, .9, st=6)
def plaster():
    m = fbm(4, 80, 6); pe = sm(.55, .575, fbm(4, 81, 6)); f = fbm(90, 82, 3); r = 16; v = (Y * r) % 1; u = (X * 6 + (np.floor(Y * r) % 2) * .5) % 1; e = np.minimum(np.minimum(u, 1 - u) * 2.6, np.minimum(v, 1 - v)); bk = sm(.05, .13, e); drip = sm(.5, .8, fbm(24, 83, 3, fy=2)); a = mix(G(.50 + .14 * m) * [1, .95, .82], [.24, .20, .15], drip * .6); b = mix([.3, .28, .25], [.34, .16, .11], bk) * (.7 + .5 * f)[..., None]; c = cracks(84); save('plaster', mix(mix(a, [.12, .1, .09], c * .8), b, pe), (1 - pe) * 1.1 + pe * bk * .5 + f * .15 + m * .2 - c * .5, .9, st=6)
def rust():
    m = fbm(5, 90, 6); r = sm(.40, .62, m); f = fbm(60, 91, 4); fl = sm(.5, .55, fbm(12, 92, 5)); col = mix(G(.30 + .12 * f) * [.95, 1, 1.02], mix([.30, .13, .055], [.17, .075, .04], f), r); save('rust', col, r * (.4 + .5 * f) + fl * .2 + f * .15, .45 + .45 * r, .75 * (1 - r), st=5)
def paint():
    m = fbm(4, 100, 5); q = fbm(14, 101, 7) + .10 * (fbm(3, 106, 3) - .5); ch = sm(.69, .73, q); ed = sm(.60, .70, q) * (1 - ch); sc = sm(.985, .995, ridge(3, 102, 3)) ; dr = sm(.45, .8, fbm(30, 103, 3, fy=2)); f = fbm(100, 104, 3); col = mix(G(.62 + .12 * m), [.30, .22, .15], dr * .45); col = mix(col, mix([.42, .23, .12], [.27, .15, .09], f), np.clip(ch * .9 + ed * .35, 0, 1)); save('paint', mix(col, [.45, .45, .45], sc * .1), (1 - ch) * .6 + f * .12, .5 + .35 * ch + .15 * dr, .0, st=5)
def corrug():
    w = .5 + .5 * np.sin(X * 2 * np.pi * 16); m = fbm(5, 110, 5); r = sm(.52, .82, m + .12 * (1 - w) + .10 * (fbm(40, 113, 3) - .5)); f = fbm(60, 111, 3); dr = sm(.5, .8, fbm(26, 112, 3, fy=2)); col = mix(G(.55 + .1 * f), [.36, .20, .11] * (.6 + .8 * f)[..., None], np.clip(r + dr * .35, 0, 1)); save('corrug', col * (.72 + .28 * w)[..., None], w * 3 + f * .1, .5 + .4 * r, .25 * (1 - r), st=6)
def tiles():
    k = 8; u, v = (X * k) % 1, (Y * k) % 1; e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); b = sm(.02, .05, e); i, j = (X * k).astype(int), (Y * k).astype(int); r = np.random.default_rng(7).random((k, k))[j, i]; br = (r > .93); c = cracks(120, .01, 6); g = sm(.4, .8, fbm(4, 121)); col = mix([.13, .12, .10], G(.58 + .10 * r) * [.94, 1, .95], b); col = mix(col, G(.25 + .1 * fbm(50, 122, 3)), br * b * .9); col = mix(col, col * [.52, .44, .32], g * .8); save('tiles', mix(col, [.06] * 3, c), b * (1 - .7 * br) + (r - .5) * .15 - c * .6, mix(G(np.full((S, S), .9)), G(.22 + .5 * g), b)[..., 0], st=7)
def labwall():
    u, v = (X * 2) % 1, (Y * 2) % 1; e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); b = sm(.006, .014, e); g = sm(.5, .8, fbm(4, 130)); f = fbm(80, 131, 3); s = sum(sm(.014, .009, np.hypot(u - a, v - c)) for a in (.06, .94) for c in (.06, .94)); col = mix([.08, .09, .10], G(.60 + .05 * f) * [.95, 1, 1.03], b); col = mix(col, col * [.62, .56, .46], g); save('labwall', mix(col, [.25, .26, .27], s), b * 1.2 - s * .5 + f * .05, .35 + .35 * g, st=6)
def labfloor():
    k = 4; u, v = (X * k) % 1, (Y * k) % 1; e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); b = sm(.006, .016, e); g = fbm(4, 140); sp = ns(300, 141); sc = sm(.97, .99, ridge(4, 142, 3)); col = mix([.07] * 3, G(.33 + .07 * (sp > .7) + .05 * g) * [.95, 1, 1.02], b); d = sm(.55, .75, g); save('labfloor', mix(col, [.16, .13, .10], d * .6), b + sc * -.2 + sp * .03, .22 + .5 * d + .2 * sc, st=5)
def dirt():
    m = fbm(4, 150, 6); f = fbm(50, 151, 4); p = sm(.68, .78, ns(90, 152)); p2 = sm(.7, .8, ns(40, 153)); col = mix([.15, .115, .075], [.27, .22, .155], m) * (.65 + .7 * f)[..., None]; col = mix(col, G(.30 + .1 * f), np.maximum(p, p2) * .8); gr = sm(.55, .7, fbm(7, 154)) * sm(.4, .7, fbm(120, 155, 2)); save('dirt', mix(col, [.13, .14, .06], gr * .8), m * .8 + f * .6 + p * .5 + p2 * .8, .95, st=5)
def rubble():
    d = np.full((S, S), 9.); d2 = d.copy(); I = np.zeros((S, S)); rg = np.random.default_rng(9); p = rg.random((170, 2)); c = rg.random(170)
    for (a, b), q in zip(p, c):
        r = np.hypot((X - a + .5) % 1 - .5, (Y - b + .5) % 1 - .5) * (.7 + .6 * q); m = r < d; d2 = np.where(m, d, np.minimum(d2, r)); I = np.where(m, q, I); d = np.where(m, r, d)
    e = sm(.004, .02, d2 - d); f = fbm(60, 160, 4); col = mix([.08, .07, .06], G(.26 + .22 * I) * [1, .96, .9] * (.6 + .7 * f)[..., None], e); col = mix(col, [.33, .16, .11], ((I > .82) * e) * .6); save('rubble', col, e * (.8 + .9 * I) + f * .4, .93, st=7)
def wood():
    k = 6; b = np.floor(X * k); u = (X * k) % 1; r = np.random.default_rng(5).random(k)[b.astype(int)]; gr = fbm(60, 170, 4, fy=3, dy=0) ; gr = ndimage.map_coordinates(gr, [(Y * S + r * 400) % S, X * S], order=1, mode='grid-wrap'); e = sm(.01, .035, np.minimum(u, 1 - u)); col = mix([.17, .115, .07], [.36, .27, .18], gr) * (.65 + .6 * r)[..., None]; g = sm(.5, .7, fbm(5, 172)); save('wood', mix([.03, .025, .02], mix(col, [.16, .15, .13], g * .6), e), e * 1.2 + gr * .6, .85, st=5)
def flesh():
    m = ridge(5, 180, 4); v = sm(.86, .97, ridge(4, 181, 4)); f = fbm(40, 182, 4); col = mix([.10, .018, .018], [.32, .085, .07], m) * (.6 + .8 * f)[..., None]; save('flesh', mix(col, [.06, .01, .03], v * .8), m * 2 + v * .8 + f * .5, .22 + .3 * f, st=6)
def fabric():
    w = np.sin(X * 2 * np.pi * 128) * np.sin(Y * 2 * np.pi * 128) * .5 + .5; m = fbm(5, 190, 5); wr = ridge(3, 191, 4); save('fabric', mix(G(.42 + .16 * w), [.2, .16, .11], sm(.45, .75, m) * .6) * (.7 + .4 * wr)[..., None], w * .3 + wr * 2.2, .95, st=4)
def wpn_metal():
    f = fbm(120, 200, 3); sc = sm(.80, .97, fbm(6, 201, 4, fy=160)); m = fbm(5, 202, 5); save('wpn_metal', G(.20 + .05 * f + .10 * sc * m) * [1, 1, 1.03], f * .12 + sc * .12, .42 + .16 * m + .1 * f, .75, st=2.5)
def wpn_polymer():
    f = ns(300, 210); m = fbm(5, 211, 4); save('wpn_polymer', G(.16 + .035 * f + .04 * m), f * .35, .62 + .18 * m, 0, st=3)
def wpn_wood():
    g = fbm(6, 220, 5, fy=70); r = ridge(5, 221, 3); m = fbm(4, 222); d = sm(.6, .9, fbm(12, 223, 4, fy=240)); save('wpn_wood', mix(mix([.24, .10, .035], [.46, .22, .085], g), [.08, .035, .015], d * .6), g * .3 - d * .15, .36 + .25 * m, st=3)
def fx():
    n = 256; y, x = np.mgrid[0:n, 0:n] / n * 2 - 1; r = np.hypot(x, y); a = np.arctan2(y, x); rs = lambda q: np.asarray(Image.fromarray((q * 255).astype(np.uint8)).resize((n, n))) / 255.
    def out(nm, c, al): Image.fromarray((np.clip(np.concatenate([np.broadcast_to(c, (n, n, 3)), al[..., None]], -1), 0, 1) * 255).astype(np.uint8)).save(FX + nm + '.png')
    f = rs(fbm(4, 300, 6)); f2 = rs(fbm(6, 310, 6)); out('smoke', [1, 1, 1], sm(1, .15, r + (f - .5) * 1.1) * (.35 + .65 * f)); out('glow', [1, 1, 1], np.clip(1 - r, 0, 1) ** 2.2); out('spark', [1, 1, 1], sm(1, 0, np.abs(x) * 7) * sm(1, 0, np.abs(y)))
    ray = np.abs(np.cos(a * 2.5 + 1)) ** 9 + .6 * np.abs(np.cos(a * 3.5)) ** 14; m = np.clip((1 - r) * 1.2 * (ray * .9 + .25) + np.exp(-(r / .22) ** 2) * 1.2, 0, 1) * sm(1, .7, r); out('muzzle', np.stack([np.ones_like(r), .72 + .28 * m, .35 + .6 * m ** 2], -1), m)
    for i in range(3):
        rg = np.random.default_rng(i); q = sm(.62, .2, r + (rs(fbm(6, 320 + i * 9, 5)) - .5) * 1.3)
        for _ in range(26): t, d, s = rg.random() * 6.28, rg.uniform(.35, .9), rg.uniform(.015, .06); q = np.maximum(q, sm(s, s * .5, np.hypot(x - np.cos(t) * d, y - np.sin(t) * d)))
        out(f'blood{i}', np.array([.20, .012, .010]) * (.6 + .7 * f2)[..., None], q * .95)
    h = sm(.20, .13, r + (f - .5) * .12); cr = sm(.55, .15, r + (f2 - .5) * .9); out('hole', np.where(h[..., None] > .5, [.02] * 3, [.34, .32, .30] * (.5 + f)[..., None]), np.maximum(h, cr * .75)); out('scorch', [.02, .018, .015], sm(1, .1, r + (f - .5) * .9) * .9); out('ring', [1, 1, 1], np.exp(-((r - .8) / .07) ** 2)); out('flame', np.stack([np.ones_like(r), .55 + .4 * f * (1 - r), .12 + .25 * (1 - r)], -1), sm(.95, .1, np.hypot(x * 1.5, y) + (f - .5) * 1.4)); out('blob', [1, 1, 1], sm(.9, .55, r + (f2 - .5) * .7))
ALL = [asphalt, concrete, panel, brick, plaster, rust, paint, corrug, tiles, labwall, labfloor, dirt, rubble, wood, flesh, fabric, wpn_metal, wpn_polymer, wpn_wood, fx]
def run(f): f()
if __name__ == '__main__':
    with Pool(4) as p: p.map(run, [f for f in ALL if len(sys.argv) < 2 or f.__name__ in sys.argv], 1)
    ims = sorted(f for f in os.listdir(O) if f.endswith('_a.jpg')); sh = Image.new('RGB', (6 * 210, 4 * 210)); [sh.paste(Image.open(O + f).resize((206, 206)), (i % 6 * 210, i // 6 * 210)) for i, f in enumerate(ims)]; sh.save(os.environ.get('SHEET', '/tmp/sheet.jpg')); print(ims)
