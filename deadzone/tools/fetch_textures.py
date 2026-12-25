"""Фототекстури Poly Haven (CC0, polyhaven.com/license) -> assets/textures: <name>_a.jpg, _n.png, _o.jpg.
python fetch_textures.py [тека_кешу]. Запускати після make_textures.py: замінює однойменні згенеровані."""
import json, os, subprocess, sys
import numpy as np
from PIL import Image
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/textures/'); C = sys.argv[1] if len(sys.argv) > 1 else '/tmp/polyhaven'
# ім'я: (ассет, середня яскравість 0..255, насиченість)
MAP = dict(asphalt=('asphalt_02', 78, .6), concrete=('asphalt_04', 108, .6), panel=('concrete_wall_008', 105, .35), brick=('red_brick_03', 72, .95), plaster=('damaged_plaster', 112, .8),
    corrug=('worn_corrugated_iron', 112, .8), dirt=('rock_ground_02', 62, .7), rubble=('rubble', 84, .5), rust=('rusty_metal_02', 84, .8), wood=('wood_planks_dirt', 66, .8),
    grass=('withered_grass', 74, .75), forest=('forest_ground_04', 58, .8), rock=('rock_face_03', 84, .55), ash=('burned_ground_01', 48, .6), gravel=('gravel_road', 74, .6))
ONLY = sys.argv[2:]
def get(u, o):
    if not os.path.exists(o): subprocess.run(['curl', '-sSf', '-m', '60', '-A', 'texture-fetch', u, '-o', o], check=True)
os.makedirs(C, exist_ok=True)
for n, (a, lum, sat) in MAP.items():
    if ONLY and n not in ONLY: continue
    get('https://api.polyhaven.com/files/' + a, f'{C}/{a}.json'); j = json.load(open(f'{C}/{a}.json')); f = {}
    for k in ('Diffuse', 'nor_gl', 'arm'): f[k] = f'{C}/{a}_{k}.jpg'; get(j[k]['1k']['jpg']['url'], f[k])
    c = np.asarray(Image.open(f['Diffuse']).convert('RGB')).astype(float); g = c.mean(-1, keepdims=True)
    if n == 'rust': w = np.clip((c[..., :1] - c[..., 2:]) / 120, 0, 1); c = c * (1 - w) + np.stack([g[..., 0] * 1.0, g[..., 0] * .5, g[..., 0] * .3], -1) * w; g = c.mean(-1, keepdims=True)
    c = g + (c - g) * sat; c *= lum / c.mean(); Image.fromarray(np.clip(c, 0, 255).astype('uint8')).save(O + n + '_a.jpg', quality=90)
    Image.open(f['nor_gl']).convert('RGB').save(O + n + '_n.png'); Image.open(f['arm']).convert('RGB').resize((512, 512)).save(O + n + '_o.jpg', quality=88); print(n, a)
