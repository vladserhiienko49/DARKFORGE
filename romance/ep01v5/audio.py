import sys, glob, json, re, numpy as np, soundfile as sf
from piper import PiperVoice, SynthesisConfig
M=sys.argv[1]; SR=44100; DUR=60; FPS=30
tts=PiperVoice.load(glob.glob(M+'/*.onnx')[0])   # same voices: 1 = Mykyta (Vlad), 2 = Tetiana (Masha)
# line = (start, who, [(phrase, speed, pitch, gain, pause_after)], key words)
L=[
(1.0,'v',[("Зна́єш…",0.93,0.91,.85,.18),("я так чека́в ціє́ї ти́ші з тобо́ю.",1.08,0.915,1,0)],["ти́ші"]),
(4.9,'m',[("Не диви́ся так…",1.04,1.045,.9,.2),("я соро́млюся.",0.92,1.03,.75,0)],["соро́млюся"]),
(8.2,'v',[("Чому́?",0.96,0.93,.85,0)],[]),
(9.6,'m',[("Бо я червоні́ю!",1.1,1.06,1,0)],["червоні́ю"]),
(12.6,'v',[("Ти така́ га́рна,",0.96,0.905,.9,.14),("коли́ усміха́єшся.",1.04,0.915,1,0)],["га́рна"]),
(16.0,'m',[("Пра́вда?",0.95,1.08,.85,0)],[]),
(17.1,'v',[("Пра́вда.",0.9,0.895,.9,0)],[]),
(18.6,'m',[("Вла́де…",0.9,1.03,.75,.22),("обійми́ мене́.",0.98,1.035,.85,0)],["обійми́"]),
(21.4,'v',[("Іди́ сюди́.",0.95,0.9,.9,0)],[]),
(23.8,'v',[("Я по́руч.",1.0,0.91,1,.2),("Я тебе́ трима́ю.",0.93,0.9,.85,0)],["по́руч"]),
(26.9,'m',[("У ме́не так се́рце б'є́ться…",1.1,1.055,.9,0)],["се́рце"]),
(29.5,'v',[("І в ме́не.",1.0,0.905,.9,.15),("Послу́хай.",0.92,0.89,.8,0)],[]),
(34.6,'m',[("Так до́бре з тобо́ю…",0.94,1.02,.8,0)],["до́бре"]),
(37.2,'v',[("І мені́.",0.95,0.9,.85,0)],[]),
(39.4,'m',[("Не відпуска́й мене́.",0.98,1.04,.85,0)],["відпуска́й"]),
(44.5,'v',[("Ніко́ли.",0.96,0.91,1,.25),("Я коха́ю тебе́.",0.9,0.895,.9,0)],["коха́ю"]),
(47.9,'m',[("І я тебе́",1.02,1.05,.95,.1),("коха́ю.",0.88,1.02,.8,0)],["коха́ю"]),
(50.2,'v',[("Ма́шо…",0.86,0.89,.7,0)],["Ма́шо"]),
(55.6,'m',[("Зали́шся зі мно́ю…",0.95,1.03,.75,0)],["Зали́шся"]),
(57.4,'v',[("Наза́вжди.",0.9,0.89,.75,0)],["Наза́вжди"]),
]
def res(x,sr,p):
    n=int(len(x)*SR/sr/p); return np.interp(np.linspace(0,len(x)-1,n),np.arange(len(x)),x)
def say(who,txt,sp,pt):
    low=txt.lower().replace('…','...')
    ch=list(tts.synthesize(low,SynthesisConfig(speaker_id=1 if who=='v' else 2,length_scale=pt/sp,
        noise_scale=0.8 if who=='m' else 0.7,noise_w_scale=0.95)))
    x=res(np.concatenate([c.audio_float_array for c in ch]),ch[0].sample_rate,pt)
    nz=np.where(np.abs(x)>0.012)[0]; x=x[nz[0]:nz[-1]+1]
    x*=0.5/np.percentile(np.abs(x),99)
    f=int(.012*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f); return x
voice=np.zeros(SR*DUR); env={k:np.zeros(SR*DUR) for k in 'vm'}; lines=[]; last=0
for start,who,ph,keys in L:
    s=max(start,last+.3); words=[]; t=s
    for txt,sp,pt,gain,pause in ph:
        x=say(who,txt,sp,pt)*gain; i=int(t*SR); voice[i:i+len(x)]+=x; env[who][i:i+len(x)]=np.abs(x)/gain
        ws=txt.split(); w8=np.array([len(re.findall('[аеєиіїоуюя]',w.lower()))+.25*len(re.sub(r'[^а-яіїєґ]','',w.lower()))+.2 for w in ws])
        edges=t+np.concatenate([[0],np.cumsum(w8)/w8.sum()])*len(x)/SR
        words+=[[w,round(float(edges[k]),3),round(float(edges[k+1]),3),int(w.strip('.,!?…') in keys)] for k,w in enumerate(ws)]
        t+=len(x)/SR+pause
    last=t; lines.append({'who':who,'s':round(s,3),'e':round(t,3),'w':words}); print(who,round(s,2),round(t,2))
rng=np.random.default_rng(3)
def breath(t,dur,g,f):
    n=int(dur*SR); F=np.fft.rfft(rng.standard_normal(n)); fr=np.fft.rfftfreq(n,1/SR)
    F*=np.exp(-((fr-f)/450)**2)+.5*np.exp(-((fr-f*2.4)/600)**2); y=np.fft.irfft(F,n)
    y*=np.sin(np.linspace(0,np.pi,n))**1.6*g/np.abs(y).max(); i=int(t*SR); voice[i:i+n]+=y
for a in [(4.3,.5,.035,1100),(11.4,.7,.035,1200),(20.4,.8,.05,900),(33.9,.8,.05,1000),(43.7,.7,.045,1100),(54.3,1.0,.05,900),(58.7,1.2,.045,1000)]: breath(*a)
def conv(a,b):
    n=len(a)+len(b); return np.fft.irfft(np.fft.rfft(a,n)*np.fft.rfft(b,n),n)[:len(a)]
ir=rng.standard_normal(int(.6*SR))*np.exp(-np.linspace(0,7,int(.6*SR))); ir/=np.sqrt((ir**2).sum())
voice=voice+.08*conv(voice,ir)
T=np.arange(SR*DUR)/SR; mus=np.zeros(SR*DUR); hz=lambda m:440*2**((m-69)/12)
def note(t,m,d,g,decay,att=.008):
    s=int(t*SR); n=min(int(d*SR),SR*DUR-s)
    if n<=0: return
    x=np.arange(n)/SR
    y=sum(a*np.sin(2*np.pi*hz(m)*h*x) for h,a in ((1,1),(2,.35),(3,.12)))
    mus[s:s+n]+=g*y*np.minimum(1,x/att)*np.exp(-x*decay)*np.minimum(1,(n/SR-x)/.3)
chords=[[57,60,64,69],[53,57,60,65],[48,55,60,64],[55,59,62,67]]; t=0; i=0
while t<58.5:
    c=chords[i%4]; big=1.45 if t>=40 else 1
    for m in c[:3]: note(t,m,3.8,.035*big,.15,1.0)
    note(t,c[0]-12,3.2,.07*big,.6,.05)
    for k,j in enumerate([0,1,2,3,2,1,2,3]): note(t+k*.4,c[j]+12,1.8,.045*big,2.2)
    if t>=25:
        for k,j in enumerate([3,2]): note(t+k*1.6,c[j]+24,2.2,.028*big,1.4,.05)
    t+=3.2; i+=1
mus=mus+.25*conv(mus,ir)
duck=conv((env['v']+env['m']>.02).astype(float),np.ones(int(.4*SR))/int(.4*SR))
mus*=1-.45*np.clip(duck,0,1)
mix=voice+mus*.75
mix*=np.minimum(1,(60-T)/1.2)*np.minimum(1,T/.3+.3); mix=np.tanh(mix*1.2); mix*=.92/np.abs(mix).max()
sf.write('mix.wav',mix,SR)
def pf(e): return [round(float(min(1,np.sqrt(np.mean(e[int(i*SR/FPS):int((i+1)*SR/FPS)]**2))/.18)),2) for i in range(DUR*FPS)]
open('data.js','w').write('const DATA='+json.dumps({'v':pf(env['v']),'m':pf(env['m']),'lines':lines},ensure_ascii=False)+';')
