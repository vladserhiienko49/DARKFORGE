const GY=1600,L1=292,L2=282,A1=196,A2=182;
// two-bone IK; s = side the middle joint bends to (+1: toward +x, -1: toward -x)
function ik(ax,ay,bx,by,l1,l2,s,down=0){let dx=bx-ax,dy=by-ay,d=Math.hypot(dx,dy)||1;const m=l1+l2-.5;if(d>m){bx=ax+dx/d*m;by=ay+dy/d*m;dx=bx-ax;dy=by-ay;d=m}
 const a=(l1*l1-l2*l2+d*d)/(2*d),h=Math.sqrt(Math.max(0,l1*l1-a*a));let nx=-dy/d,ny=dx/d;if(nx*s+ny*down<0){nx=-nx;ny=-ny}return [ax+dx/d*a+nx*h,ay+dy/d*a+ny*h,bx,by]}
const mix=(a,b,u)=>[lerp(a[0],b[0],u),lerp(a[1],b[1],u)];
const C=300,ST=.6;
// foot relative to hip for a walked distance d: planted (no sliding) in stance, lifted arc in swing
function foot(d,off,w,rest){const u=((d/C+off)%1+1)%1;let x,lift=0,ang=0;
 if(u<ST){x=C*ST/2-u*C;ang=u<.1?-.25*(1-u/.1):u>.45?(u-.45)/.15*.35:0}
 else{const s=(u-ST)/(1-ST);x=lerp(-C*ST/2,C*ST/2,s*s*(3-2*s))-0;lift=Math.sin(Math.PI*s)*62;ang=lerp(.5,-.25,s)}
 return {x:lerp(rest,x,w),lift:lift*w,ang:ang*w}}
const SKIN={true:['#ffdcc4','#f1ba9c','#c98672'],false:['#eebb95','#d69876','#a06550']};
function rig(p){
 const u=((p.d/C)%1+1)%1,bob=-9*Math.cos(u*4*Math.PI)*p.w,br=Math.sin(p.t*2.1+(p.girl?1:0))*2.5;
 const hip=[p.x,GY-593+9*p.w+bob*.8],lean=p.lean*p.face,sh=[hip[0]+lean,hip[1]-292+br],hd=[sh[0]+(12+p.tilt*40)*p.face,sh[1]-112+(p.drop||0)];
 const legs=[0,.5].map((o,i)=>{const f=foot(p.d,o,p.w,i?-22:34),ax=hip[0]+f.x*p.face,ay=GY-26-f.lift;return {k:ik(hip[0],hip[1],ax,ay,L1,L2,p.face),ang:f.ang,swing:f.x}});
 return {hip,sh,hd,legs,br};
}
// automatic arm: relaxed hang / counter-swing with the walk
function hang(p,r,i){const a=(i?1:-1)*p.w*.42*Math.sin((p.d/C)*2*Math.PI+1.2)+.05+Math.sin(p.t*1.2+i*2)*.02,b=a+.2+Math.max(0,a)*.6;
 const ex=r.sh[0]+Math.sin(a)*A1*p.face,ey=r.sh[1]+28+Math.cos(a)*A1;return [ex+Math.sin(b)*A2*p.face,ey+Math.cos(b)*A2]}
function shade(dim){if(dim){g.fillStyle='rgba(60,20,50,.2)';g.fillRect(-4000,-500,9000,3000)}}
function hand(p,x,y,ang,sk,sk2){g.save();g.translate(x,y);g.rotate(ang);g.scale(.72,.72*(p.face>0?1:-1));
 path('M -6 -14 C 10 -22 30 -20 44 -15 C 62 -14 68 -6 56 -3 C 70 -1 70 10 54 10 C 62 15 56 23 42 21 C 30 26 12 20 -6 14 Z',grad(0,-20,40,20,sk,sk2),3.5);
 path('M 2 -14 C 10 -30 30 -36 33 -28 C 28 -22 22 -18 22 -13 Z',sk,3);line('M 34 -4 L 55 -3 M 34 8 L 53 10','rgba(130,60,50,.6)',2.2);ell(-3,0,13,13,sk2);g.restore()}
function arm(p,r,i,target){
 const [sk,sk2]=SKIN[p.girl],rest=hang(p,r,i),sx=r.sh[0]+(i?6:-8)*p.face,sy=r.sh[1]+30;
 let t=rest;if(target&&target.a>0)t=mix(rest,target.p,sm(target.a));
 const [ex,ey,wx,wy]=ik(sx,sy,t[0],t[1],A1,A2,-p.face,1.1);
 limb([[sx,sy,p.girl?25:36],[lerp(sx,ex,.45),lerp(sy,ey,.45),p.girl?21:30],[ex,ey,p.girl?16:23],[lerp(ex,wx,.28),lerp(ey,wy,.28),p.girl?19:27],[wx,wy,p.girl?10.5:15]],i?grad(sx,sy,wx,wy,sk,sk2,sk):sk2,'rgba(140,55,55,.3)','rgba(255,225,170,.55)',3.2);
 if(!p.girl)limb([[sx,sy-4,40],[lerp(sx,ex,.62),lerp(sy,ey,.62),33]],i?'#f3ead9':'#d3c9bb','rgba(90,70,110,.3)','rgba(255,240,200,.7)',3.2);
 hand(p,wx,wy,Math.atan2(wy-ey,wx-ex),sk,sk2);
}
function leg(p,r,i){
 const [sk,sk2]=SKIN[p.girl],l=r.legs[i],[kx,ky,ax,ay]=l.k,[hx,hy]=r.hip,F=p.face,g_=p.girl,f=i?grad(hx,hy,ax,ay,sk,sk2,sk):sk2;
 // foot first, the shin covers the ankle
 g.save();g.translate(ax,ay);g.scale(F,1);g.rotate(l.ang);
 if(g_){path('M -17 -8 C -24 8 -20 22 -6 24 L 30 24 C 58 24 80 22 84 16 C 80 6 55 4 40 0 C 26 -6 18 -14 14 -20 Z',sk2,3.2);path('M -22 23 L 84 21 C 88 30 80 34 66 34 L -16 34 C -24 32 -26 27 -22 23 Z','#d9a35f',3);line('M 40 1 Q 46 14 40 24','#e4587f',7)}
 else{path('M -24 -10 C -32 10 -28 26 -12 28 L 40 28 C 74 28 96 24 98 14 C 92 2 66 2 46 -4 C 32 -10 24 -20 18 -24 Z',sk2,3.5);path('M -30 26 L 98 22 C 102 34 92 40 76 40 L -22 40 C -32 36 -34 30 -30 26 Z','#4a5670',3);line('M 46 -2 Q 54 14 46 28','#2f3a52',8)}
 g.restore();
 const th=(u,o)=>[lerp(hx,kx,u)+(o||0)*F,lerp(hy,ky,u)],sn=(u,o)=>[lerp(kx,ax,u)+(o||0)*F,lerp(ky,ay,u)];
 limb([[...th(0),g_?52:52],[...th(.4),g_?43:45],[...th(.82),g_?28:33],[kx,ky,g_?25:30],[...sn(.3,-7),g_?29:35],[...sn(.7,-2),g_?17:22],[ax,ay,g_?13:18]],f,'rgba(140,55,55,.3)','rgba(255,225,170,.55)',3.4);
 if(!g_){limb([[...th(0),66],[...th(.5),56],[...th(.86),44]],i?'#2f7f8f':'#246370','rgba(10,35,55,.4)','rgba(190,255,240,.45)',3.5)}
 if(!i)return;
}
function torso(p,r){
 const [sk,sk2]=SKIN[p.girl],[hx,hy]=r.hip,[sx,sy]=r.sh,F=p.face,lx=sx-hx;
 g.save();g.translate(hx,hy);g.scale(F,1);
 const k=lx*F,h=sy-hy,P=(x,y)=>`${x+k*clamp(-y/292)} ${y*(-h/292)}`;
 const d=a=>a.replace(/\((-?\d+),(-?\d+)\)/g,(m,x,y)=>P(+x,+y));
 if(p.girl){
  const body=path(d('M (-18,-318) C (-48,-295) (-55,-255) (-52,-215) C (-50,-170) (-30,-140) (-30,-110) C (-32,-75) (-62,-45) (-62,0) C (-62,32) (-40,55) (-5,55) C (30,55) (50,30) (48,0) C (45,-40) (30,-75) (32,-108) C (36,-145) (40,-160) (44,-172) C (66,-190) (68,-214) (48,-232) C (40,-262) (30,-292) (14,-318) Z'),grad(-60,-200,60,-60,sk2,sk,sk),3.5);
  inside(body,()=>{g.save();g.filter='blur(9px)';line(d('M (-52,-230) C (-30,-160) (-25,-100) (-58,-10)'),'rgba(140,55,55,.4)',22);line(d('M (50,-228) C (40,-150) (30,-100) (46,-10)'),'rgba(255,230,185,.7)',14);g.restore();line(d('M (22,-92) Q (18,-80) (22,-68)'),'rgba(150,70,60,.6)',3);
   // bikini top and bottom
   path(d('M (-70,-222) C (-20,-212) (10,-200) (30,-176) C (55,-168) (80,-190) (75,-214) C (68,-232) (50,-240) (34,-252) C (10,-232) (-30,-240) (-70,-240) Z'),grad(-60,-240,60,-170,'#ff8fab','#d9386d'),3);
   path(d('M (-80,-22) C (-30,-14) (20,-20) (70,-34) L (70,4) C (40,14) (20,35) (10,70) L (-25,70) C (-40,40) (-60,22) (-80,20) Z'),grad(-60,-30,50,50,'#ff7fa0','#c22c60'),3)});
  line(d('M (30,-248) L (4,-316)'),'#d9386d',6);
 }else{
  const sh=path(d('M (-28,-322) C (-70,-300) (-82,-250) (-72,-190) C (-62,-130) (-52,-90) (-60,20) C (-20,34) (35,32) (62,18) C (55,-60) (58,-110) (68,-170) C (80,-235) (60,-295) (22,-324) Z'),grad(-70,-250,70,-40,'#d9d0c4','#f7efe0','#e6dccb'),4);
  inside(sh,()=>{g.save();g.filter='blur(12px)';line(d('M (-72,-260) C (-60,-160) (-45,-80) (-55,10)'),'rgba(100,80,120,.35)',34);g.restore();
   path(d('M (10,-325) L (80,-320) L (80,-90) Z'),sk,3);line(d('M (18,-322) L (54,-200) L (62,-160)'),'#cabfae',11);line(d('M (-50,-60) Q (0,-40) (55,-70)'),'rgba(120,100,90,.3)',4)});
  path(d('M (-62,-4) C (-20,8) (30,6) (62,-6) L (60,40) C (30,70) (-30,70) (-64,42) Z'),grad(-60,0,60,60,'#2f7f8f','#246370'),3.5);
 }
 g.restore();
}
function headAt(p,r){g.save();g.translate(r.hd[0],r.hd[1]);g.scale(.56*p.face,.56);HAIR=0;head(p);g.restore()}
function back(p,r,far){arm(p,r,0,far);g.save();leg(p,r,0);g.restore();g.save();leg(p,r,1);g.restore()}
function shadowOn(x,w){const q=g.createRadialGradient(0,0,0,0,0,1);q.addColorStop(0,'rgba(60,30,50,.42)');q.addColorStop(1,'rgba(60,30,50,0)');g.save();g.translate(x,GY+14);g.scale(w,34);g.fillStyle=q;g.beginPath();g.arc(0,0,1,0,TAU);g.fill();g.restore()}
// ---------- scenery (world coords, ground y = 1600) ----------
function palm(x,y,h,t,s){g.save();g.translate(x,y);g.scale(s,s);const sw=Math.sin(t*.9+x)*14,tx=40+sw,ty=-h;
 path(`M -24 0 C -18 ${-h*.4} -5 ${-h*.75} ${tx-9} ${ty} L ${tx+10} ${ty} C 24 ${-h*.7} 14 ${-h*.35} 24 0 Z`,grad(-24,0,24,0,'#6b4530','#a8754a'),3);
 for(let y2=-40;y2>-h+30;y2-=34)line(`M ${-18+(-y2/h)*tx} ${y2} q 20 10 38 -2`,'rgba(60,30,20,.45)',3);
 for(let i=0;i<8;i++){const a=-3.35+i*.53+Math.sin(t*1.3+i)*.05,ex=tx+Math.cos(a)*260,ey=ty+Math.sin(a)*130+110,cx=tx+Math.cos(a)*170,cy=ty+Math.sin(a)*190-30;
  path(`M ${tx} ${ty} Q ${cx} ${cy-26} ${ex} ${ey} Q ${cx} ${cy+38} ${tx} ${ty} Z`,i%2?'#2f7a4c':'#3f9459',3);line(`M ${tx} ${ty} Q ${cx} ${cy+4} ${ex} ${ey}`,'rgba(180,230,140,.6)',3)}
 ell(tx-14,ty+18,17,19,'#7a4a26');ell(tx+18,ty+20,17,19,'#8d5a30');g.restore()}
function sky(t,cx,eve){
 g.fillStyle=grad(0,0,0,1010,'#3f9be0','#9fd6f2','#ffe4bd');g.fillRect(0,0,W,H);
 g.globalAlpha=eve;g.fillStyle=grad(0,0,0,1010,'#44489a','#e57b86','#ffc377');g.fillRect(0,0,W,H);g.globalAlpha=1;
 const sx=820-cx*.02,sy=lerp(330,760,eve);glow(sx,sy,420,'255,235,180',.75);ell(sx,sy,66,66,'#fff6d8');
 for(let i=0;i<7;i++){const x=((i*260+t*9-cx*.05)%1500+1500)%1500-200,y=170+rnd(i)*330;g.save();g.filter='blur(3px)';for(let k=0;k<5;k++)ell(x+k*42,y-Math.sin(k*.8)*26,55+rnd(i+k)*30,30+rnd(k)*14,'rgba(255,255,255,.75)');g.restore()}
}
function scenery(t,cx,eve){
 // sea
 g.fillStyle=grad(0,880,0,1120,'#2b7fb8','#5cc3c9');g.fillRect(cx-1500,880,3000,240);
 for(let i=0;i<120;i++){const x=cx-1100+rnd(i)*2200+Math.sin(t+i)*14,y=890+rnd(i+5)*190;g.fillStyle=`rgba(255,255,255,${.18+.35*Math.abs(Math.sin(t*2+i))})`;g.fillRect(x,y,14+rnd(i+2)*34,3)}
 g.fillStyle='#f0d3a0';g.fillRect(cx-1500,1105,3000,190);
 // back railing, bushes, palms
 for(let x=-2300;x<2300;x+=610){palm(x+rnd(x)*120,1200,520+rnd(x+1)*140,t,1)}
 for(let x=-2300;x<2300;x+=95){ell(x,1195+rnd(x)*14,70,52,['#3f8a55','#2f7348','#55a062'][Math.abs(Math.round(x/95))%3]);if(rnd(x+3)>.6){ell(x+12,1170,11,11,'#ff6f91');ell(x+12,1170,4,4,'#ffe08a')}}
 // loungers and umbrellas
 for(const x of [-1750,-700,1420]){g.fillStyle='#8a6248';g.fillRect(x-6,960,12,320);path(`M ${x-210} 1010 Q ${x} 850 ${x+210} 1010 Q ${x+105} 985 ${x+70} 1012 Q ${x} 980 ${x-70} 1012 Q ${x-105} 985 ${x-210} 1010 Z`,'#ff8a70',4);path(`M ${x-70} 1012 Q ${x-40} 900 ${x} 925 Q ${x+40} 900 ${x+70} 1012 Q ${x} 980 ${x-70} 1012 Z`,'#fff0dc',3);
  box(x+40,1225,230,34,12,'#f4efe6',4);path(`M ${x+40} 1240 L ${x-30} 1160 L ${x} 1145 L ${x+80} 1225 Z`,'#f4efe6',4);box(x+55,1210,200,18,9,'#2f9aa8',3);box(x+60,1255,14,44,4,'#8a6248',3);box(x+235,1255,14,44,4,'#8a6248',3)}
 // pool
 box(cx-1500,1292,3000,24,0,'#fbf3e4');const pool=new Path2D();pool.rect(cx-1500,1316,3000,190);g.fillStyle=grad(0,1316,0,1506,'#1f8fc0','#4fd0d6');g.fill(pool);
 inside(pool,()=>{for(let i=0;i<150;i++){const x=cx-1200+((rnd(i)*2400+t*22)%2400),y=1325+rnd(i+7)*175;line(`M ${x} ${y} q 22 ${Math.sin(t*2.4+i)*9} 46 0 t 44 0`,`rgba(220,255,250,${.2+.3*Math.abs(Math.sin(t*1.7+i))})`,3)}
  for(let x=-2300;x<2300;x+=610){g.fillStyle='rgba(20,80,70,.18)';g.fillRect(x+Math.sin(t*2)*6,1316,40,170)}});
 for(const x of [-1150,900]){g.strokeStyle='#e8eef2';g.lineWidth=14;g.beginPath();g.moveTo(x,1345);g.quadraticCurveTo(x,1265,x+46,1270);g.lineTo(x+46,1300);g.moveTo(x+70,1360);g.quadraticCurveTo(x+70,1280,x+116,1285);g.lineTo(x+116,1315);g.stroke()}
 // deck
 g.fillStyle='#fbf3e4';g.fillRect(cx-1500,1500,3000,30);g.fillStyle=grad(0,1530,0,2200,'#d9a873','#b37b52');g.fillRect(cx-1500,1530,3000,800);
 for(let y=1560,i=0;y<2250;y+=34+i*7,i++){g.fillStyle='rgba(95,50,30,.3)';g.fillRect(cx-1500,y,3000,3);for(let x=-2600+(i%2)*170;x<2600;x+=340)g.fillRect(x,y,3,34+i*7)}
}
window.render=function(f){
 const t=f/FPS;g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.filter='none';
 // Masha walks in from the left (distance integrates a soft start and stop)
 const mx=-1900+walk(t,7,29,2050),md=mx+1900;
 const mw=sm((t-7)/.6)*(1-sm((t-28.1)/.9));
 const vstep=walk(t,29.6,33,90)+walk(t,36.5,39.5,62),vw=Math.max(sm((t-29.6)/.4)*(1-sm((t-32.6)/.4)),sm((t-36.5)/.4)*(1-sm((t-39.1)/.4)));
 const mstep=walk(t,36.5,39.5,58),mw2=sm((t-36.5)/.4)*(1-sm((t-39.1)/.4));
 const turn=K(t,[[22.6,1],[23.5,-1]]);
 const hug=K(t,[[38.3,0],[41,1]]),rest=K(t,[[46,0],[49,1]]);
 const V={t,girl:false,face:turn<0?-1:1,x:480-vstep,d:vstep,w:vw,lean:hug*16,
  tilt:K(t,[[0,0],[5,-.06],[8,0],[20,.05],[22.3,-.04],[25,.03],[33,0],[40,.1],[47,.14],[55,.18]]),
  eye:K(t,[[0,.9],[22,.9],[23.6,1.1],[26,.95],[41,.8],[42.5,0],[45,0],[46,.6],[50,.55],[53,0]]),down:K(t,[[0,.4],[5,0],[9,.5],[22,0],[40,.2],[46,.6]]),
  brow:K(t,[[22,0],[24,-.0],[24.5,.6],[28,.1]]),mouth:t>24.2&&t<26?.18:0,smile:K(t,[[0,.15],[23.5,.3],[25,1]]),blush:K(t,[[40,0],[44,.35]]),heart:hug,sway:Math.sin(t*1.9)*7};
 const M={t,girl:true,face:1,x:mx+mstep,d:md+mstep,w:Math.max(mw,mw2),lean:hug*26,
  tilt:K(t,[[0,0],[12,.02],[17,-.05],[21,.03],[27,.0],[30,.14],[33,.02],[35,-.1],[39,0],[41,.1],[46,.12],[49,.2],[60,.22]])+Math.sin(t*2)*.012,
  eye:K(t,[[0,.95],[18,.95],[19,.6],[20,.95],[29.3,.9],[30,.3],[32,.3],[33,.95],[41,.8],[42,0],[45.5,0],[46.5,.7],[49,0]]),down:K(t,[[0,0],[29,0],[30,.9],[32.3,.8],[33.3,0]]),
  brow:K(t,[[0,0],[27,.5],[30,.3]]),mouth:(t>27&&t<28.4)||(t>34.3&&t<35.4)?.3*Math.abs(Math.sin(t*5)):0,smile:K(t,[[0,.4],[12,.7],[25,1]]),blush:K(t,[[24,.1],[30,.7],[35,.5],[42,.85]]),heart:hug,
  sway:Math.sin(t*3.1)*(8+Math.max(mw,mw2)*26)-Math.max(mw,mw2)*22};
 // camera: scale, centre x, centre y
 const S=[[0,7,1.06,1.22,420,470,1110,1060],[7,11,1.9,1.9,mx+10,mx+40,1420,1420],[11,17,1.12,1.18,mx+120,mx+140,1110,1100],[17,22,2.15,2.35,mx+40,mx+50,720,720],
  [22,27,1.55,1.68,460,450,880,860],[27,33,.98,1.08,250,300,1080,1070],[33,38.3,1.55,1.75,310,320,850,830],[38.3,45,1.2,1.42,320,325,990,920],[45,49.5,2.1,2.35,325,325,770,755],[49.5,60.1,1.55,.86,325,330,850,1060]];
 const s=S.find(x=>t>=x[0]&&t<x[1])||S.at(-1),u=sm((t-s[0])/(s[1]-s[0]));
 const z=lerp(s[2],s[3],u),cx=lerp(s[4],s[5],u),cy=lerp(s[6],s[7],u),eve=sm((t-30)/26);
 sky(t,cx,eve);
 g.translate(W/2,H/2);g.scale(z,z);g.translate(-cx,-cy);
 if(z>1.45){const main=g,q=.34;bc.width=W*q;bc.height=H*q;g=bc.getContext('2d');g.scale(q,q);g.translate(W/2,H/2);g.scale(z,z);g.translate(-cx,-cy);scenery(t,cx,eve);g=main;g.save();g.setTransform(1,0,0,1,0,0);g.filter='blur(2px)';g.drawImage(bc,0,0,W,H);g.restore()}else scenery(t,cx,eve);
 M.drop=hug*14+rest*46;
 const rv=rig(V),rm=rig(M);
 shadowOn(V.x,150);shadowOn(M.x,135);
 // hand targets (world)
 const hold=sm((t-34)/1.6),HA=[(V.x+M.x)/2,rm.hip[1]-25];
 const vNear={p:mix(HA,[rm.hip[0]-52,rm.hip[1]-70],hug),a:Math.max(hold,hug)},vFar={p:[rm.sh[0]-48,rm.sh[1]+95+Math.sin(t*1.5)*8*rest],a:hug};
 const mNear={p:mix(mix(HA,[rv.sh[0]+38,rv.sh[1]+70],hug),[rv.sh[0]-34,rv.sh[1]+125],rest),a:Math.max(hold,hug)},mFar={p:[rv.hip[0]+48,rv.hip[1]-90],a:hug};
 // the turn is a quick squash around his own axis
 const tw=(fn)=>{g.save();g.translate(V.x,0);g.scale(Math.max(.28,Math.abs(turn)),1);g.translate(-V.x,0);fn();g.restore()};
 tw(()=>{back(V,rv,vFar);torso(V,rv);headAt(V,rv)});
 back(M,rm,mFar);torso(M,rm);headAt(M,rm);
 arm(M,rm,1,mNear);tw(()=>arm(V,rv,1,vNear));
 for(let i=0;i<9;i++){const d=t-(42+i*.8);if(d>0&&d<3.2)heart((V.x+M.x)/2+(rnd(i)-.5)*220+Math.sin(d*3+i)*16,rm.hd[1]-90-d*70,1+rnd(i+4),Math.sin(d/3.2*Math.PI)*.8)}
 g.setTransform(1,0,0,1,0,0);
 g.globalCompositeOperation='soft-light';glow(850,500,1200,eve>.5?'255,130,80':'255,215,140',.55);g.globalCompositeOperation='source-over';
 g.fillStyle=`rgba(255,130,70,${eve*.09})`;g.fillRect(0,0,W,H);
 for(let i=0;i<26;i++){const x=(rnd(i)*1080+t*12)%1080,y=(rnd(i+4)*1700-t*9%1700+1700)%1700;glow(x,y,11,'255,245,200',.5*eve*Math.abs(Math.sin(t*1.5+i)))}
 const q=g.createRadialGradient(540,900,600,540,960,1300);q.addColorStop(0,'rgba(0,0,0,0)');q.addColorStop(1,'rgba(40,10,30,.42)');g.fillStyle=q;g.fillRect(0,0,W,H);
 g.textAlign='center';g.fillStyle='#fff';g.shadowColor='rgba(40,10,30,.8)';g.shadowBlur=18;
 for(const [a,b,title,sub,y] of [[.3,3.6,'Тільки ти','серія 2',190],[55,60,'Тільки ти','далі буде…',300]])if(t>a&&t<b){g.globalAlpha=Math.min(1,(t-a)*1.5,(b-t)*1.5);g.font='80px N';g.fillText(title,540,y);g.font='40px N';g.fillText(sub,540,y+70)}
 g.globalAlpha=1;g.shadowBlur=0;
 let fl=0;for(const x of [7,11,17,22,27,33,38.3,45,49.5]){const d=Math.abs(t-x);if(d<.14)fl=1-d/.14}
 g.fillStyle=`rgba(255,244,225,${fl*.55})`;g.fillRect(0,0,W,H);
 g.fillStyle=`rgba(20,8,20,${Math.max(1-t*2.5,(t-58.8)/1.1,0)})`;g.fillRect(0,0,W,H);
 return c.toDataURL('image/jpeg',.93).slice(23);
}
// distance covered between a and b with soft acceleration / deceleration
function walk(t,a,b,len){const u=clamp((t-a)/(b-a)),e=.07;const s=u<e?u*u/(2*e):u>1-e?1-e-(1-u)*(1-u)/(2*e):u-e/2;return len*s/(1-e)}
function heart(x,y,s,a){g.save();g.translate(x,y);g.scale(s,s);g.globalAlpha=a;path('M 0 8 C -18 -6 -12 -22 0 -10 C 12 -22 18 -6 0 8 Z','#ff8aa3');g.restore();g.globalAlpha=1}
