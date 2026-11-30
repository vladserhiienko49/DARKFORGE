import sys, time, numpy as np, cv2
import knight, rig
from gfx import light_layer, hexc
t0 = time.time(); sp = knight.build(force=True); print('build', round(time.time() - t0, 1))
R = knight.make_rig(sp)
W_, H_ = 1800, 1000; ps = 430
bg = np.zeros((H_, W_, 3), np.float32) + np.array([30, 24, 22], np.float32)
bg[:, :, :] *= (0.6 + 0.4 * np.linspace(1, 0.3, H_)[:, None, None])
cells = []
poses = [('idle', knight.idle_pose(1.0))] + [('walk%d' % i, knight.walk_pose(i * 1.1 / 4)) for i in range(4)]
out = bg.copy()
for i, (n, pose) in enumerate(poses):
    buf = rig.Buf(W_, H_)
    gy = knight.ground_offset(R, pose)
    R.render(pose, (0, gy), ps, (180 + i * 340, 940), buf, hide=('sword_hand',))
    L = rig.finish(buf)
    lights = [dict(x=100 + i * 340, y=300, z=260, col=np.array([0.4, 0.75, 1.0]) * 1.8, k=1.0, r=500),
              dict(x=320 + i * 340, y=500, z=200, col=np.array([0.9, 0.7, 0.45]) * 0.7, k=1.0, r=700)]
    lit = light_layer(L, lights, np.array([0.55, 0.5, 0.5]), rim=np.array([60, 40, 20]))
    out = out * (1 - L.a[..., None]) + np.clip(lit, 0, 255) * L.a[..., None]
cv2.imwrite('/home/user/DARKFORGE/series/ep01/_t_knight.png', np.clip(out, 0, 255).astype(np.uint8))
# head closeup
buf = rig.Buf(1000, 1000); R.render({}, (0, 0), 1800, (350, 1150 - 0), buf, hide=[n for n in R.parts if n != 'head'] )
