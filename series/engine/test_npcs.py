import time, numpy as np, cv2
import knight, npcs, rig
from gfx import light_layer
t0=time.time(); ko=knight.build(force=True); no=npcs.build_orest(force=True); nw=npcs.build_wraith(force=True); print('build', round(time.time()-t0,1))
K=knight.make_rig(ko); O=npcs.make_orest(no); Wr=npcs.make_wraith(nw)
W_,H_=2100,1000; ps=400
out=np.zeros((H_,W_,3),np.float32)+np.array([34,26,22],np.float32)
def put(R,pose,x,flip=False,hide=(),gy=0.0):
    buf=rig.Buf(W_,H_); R.render(pose,(0,gy),ps,(x,950),buf,flip=flip,hide=hide); L=rig.finish(buf)
    lights=[dict(x=x-250,y=380,z=240,col=np.array([0.5,0.8,1.0])*1.6,k=1.0,r=600),dict(x=x+300,y=560,z=200,col=np.array([0.95,0.65,0.35])*1.0,k=1.0,r=500)]
    lit=light_layer(L,lights,np.array([0.5,0.46,0.5]),rim=np.array([50,35,15]))
    return L,lit
global_out=out
for R,pose,x,fl,hide,gy in [(K,knight.idle_pose(1.0),260,False,('sword_hand',),knight.ground_offset(K,knight.idle_pose(1.0))),
                        (O,npcs.orest_pose(1.0,talk=1.0),760,True,(),0.0),
                        (O,npcs.orest_pose(1.0,point=1.0),1180,False,(),0.0),
                        (Wr,npcs.wraith_pose(1.0),1650,True,(),0.0)]:
    L,lit=put(R,pose,x,fl,hide,gy)
    global_out=global_out*(1-L.a[...,None])+np.clip(lit,0,255)*L.a[...,None]
cv2.imwrite('/home/user/DARKFORGE/series/ep01/_t_npcs.png',np.clip(global_out,0,255).astype(np.uint8))
# face closeup
buf=rig.Buf(900,900); O.render(npcs.orest_pose(1.0),(0,0),2600,(520,1900),buf,hide=[n for n in O.parts if n!='head'])
