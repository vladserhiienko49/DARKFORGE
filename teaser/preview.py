import sys, os, time, numpy as np, cv2
import scenes
from lib import FPS
P = os.environ['DF_ASSETS'] + '/../prev/'
t0 = time.time(); scenes.setup(); print('setup', round(time.time()-t0,1))
ts = [float(x) for x in sys.argv[1:]]
ims = []
for t in ts:
    t1 = time.time(); f = scenes.frame(int(round(t*FPS))); print(t, round(time.time()-t1,2), flush=True)
    ims.append(cv2.resize(f, (360, 640)))
rows = [np.concatenate(ims[i:i+6] + [np.zeros_like(ims[0])]*(6-len(ims[i:i+6])), 1) for i in range(0, len(ims), 6)]
cv2.imwrite(P + 'sheet.png', np.concatenate(rows, 0)[..., ::-1])
