import sys, time, numpy as np, cv2
sys.path.insert(0, '/home/user/DARKFORGE/series/ep01')
import story_en as story
ts = [float(x) for x in sys.argv[2:]]
out = sys.argv[1]
t0 = time.time(); fr = []
for T in ts:
    f = story.frame_final(T); fr.append(cv2.resize(f, (360, 640), interpolation=cv2.INTER_AREA))
print('time', round(time.time() - t0, 1))
cols = 6
while len(fr) % cols: fr.append(np.zeros_like(fr[0]))
rows = [np.hstack(fr[i:i + cols]) for i in range(0, len(fr), cols)]
cv2.imwrite(out, np.vstack(rows))
