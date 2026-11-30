import sys, numpy as np, cv2
import knight, npcs, rig
from gfx import light_layer
from PIL import Image, ImageDraw, ImageFont
K=knight.make_rig(); O=npcs.make_orest(); Wr=npcs.make_wraith()
W_,H_=2000,1250; ps=520
bg=np.zeros((H_,W_,3),np.float32)+np.array([30,26,24],np.float32)
y=np.linspace(1,0.6,H_)[:,None,None]; bg=bg*y
GY=1130
def put(R,pose,x,flip=False,hide=(),root=(0,0),amb=(0.5,0.47,0.55)):
    buf=rig.Buf(W_,H_); R.render(pose,root,ps,(x,GY),buf,flip=flip,hide=hide); L=rig.finish(buf)
    lights=[dict(x=x-420,y=300,z=380,col=np.array([.55,.8,1.1])*1.5,k=1,r=900),dict(x=x+420,y=700,z=300,col=np.array([.95,.65,.4])*0.9,k=1,r=800)]
    return L, light_layer(L,lights,np.array(amb),rim=np.array([50,35,20]))
out=bg.copy()
for R,pose,x,fl,hide,root in [(K,knight.idle_pose(1.0),380,False,('sword_hand',),(0,knight.ground_offset(K,knight.idle_pose(1.0)))),
                          (O,npcs.orest_pose(1.0),1000,False,(),(0,0)),(Wr,npcs.wraith_pose(1.0),1620,False,(),(0,0))]:
    L,lit=put(R,pose,x,fl,hide,root); out=out*(1-L.a[...,None])+np.clip(lit,0,255)*L.a[...,None]
img=np.clip(out,0,255).astype(np.uint8)
# 7-head grid on the knight (helm height 0.28 m)
head=0.28*ps; top=GY-1.99*ps
pil=Image.fromarray(img[:,:,::-1]); d=ImageDraw.Draw(pil)
F1=ImageFont.truetype('/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf',30); F2=ImageFont.truetype('/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf',22)
for i in range(8):
    yy=top+i*head; d.line((40,yy,720,yy),fill=(120,110,80),width=1); d.text((44,yy-22),str(i),font=F2,fill=(170,155,110))
d.text((60,40),'EMBERS OF THE SPIRE — персонажі (профіль для 2D-рига)',font=F1,fill=(220,205,175))
d.text((60,86),'Лицар ≈7 голів (шолом 0.28 м із 1.99 м) · Орест · Попелястий вартовий. Дизайн з броні/кольорів гри.',font=F2,fill=(150,140,125))
for x,t in ((380,'ЛИЦАР'),(1000,'ОРЕСТ, ліхтарник'),(1620,'ПОПЕЛЯСТИЙ ВАРТОВИЙ')):
    w=d.textlength(t,font=F1); d.text((x-w/2,1180),t,font=F1,fill=(215,200,170))
pil.save('/home/user/DARKFORGE/series/knight/characters_v2.png'); print('ok')
