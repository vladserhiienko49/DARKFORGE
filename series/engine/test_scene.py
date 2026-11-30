import sys, time, numpy as np, cv2
import scenes, knight, npcs, world
from world import grade
t0=time.time()
K=knight.make_rig(); O=npcs.make_orest(); Wr=npcs.make_wraith()
print('rigs', round(time.time()-t0,1)); t0=time.time()
hall=scenes.crypt_scene('hall'); print('hall', round(time.time()-t0,1)); t0=time.time()
road=scenes.outdoor_scene('road'); print('road', round(time.time()-t0,1)); t0=time.time()
grave=scenes.outdoor_scene('grave'); print('grave', round(time.time()-t0,1))
def kn(x, t, walk=True):
    pose = knight.walk_pose(t) if walk else knight.idle_pose(t)
    return dict(rig=K, pose=pose, root=(0, knight.ground_offset(K, pose)), x=x, hide=('sword_hand',))
shots=[]
cam=dict(x=12.0,y=1.35,ps=260)
f=scenes.compose(hall,cam,1.0,[kn(11.0,1.0)]); t0=time.time(); f=scenes.compose(hall,cam,1.1,[kn(11.0,1.1)]); print('frame', round(time.time()-t0,2)); shots.append(grade(f,1.0))
cam=dict(x=3.0,y=1.35,ps=330); f=scenes.compose(road,cam,1.0,[kn(0.0,1.0),dict(rig=O,pose=npcs.orest_pose(1.0,talk=1),x=5.2,flip=True)],eye_k=1.0); shots.append(grade(f,1.0))
cam=dict(x=8.0,y=1.35,ps=330); f=scenes.compose(grave,cam,1.0,[kn(5.0,1.0),dict(rig=Wr,pose=npcs.wraith_pose(1.0),x=11.0,flip=True)],eye_k=1.0); shots.append(grade(f,1.0))
sheet=np.hstack([cv2.resize(s,(540,960)) for s in shots])
cv2.imwrite("/home/user/DARKFORGE/series/ep01/_t_scenes.png",np.nan_to_num(sheet).clip(0,255).astype(np.uint8))
