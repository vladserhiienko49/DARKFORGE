import sys, glob, json, numpy as np, soundfile as sf, subprocess, os
from piper import PiperVoice, SynthesisConfig
M = sys.argv[1]; SR = 44100; DUR = 60
tts = PiperVoice.load(glob.glob(M+'/*.onnx')[0])
# (start, speaker, speed, pitch, text)
L = [
 (1.6,'v',0.92,0.96,"Маша… Ти все-таки прийшла."),
 (5.6,'m',0.9,1.03,"Я… не могла не прийти."),
 (11.0,'v',0.95,0.96,"Знаєш, я весь вечір дивився тільки на годинник."),
 (15.4,'m',0.92,1.03,"А зараз? Куди дивишся зараз?"),
 (18.6,'v',0.9,0.96,"На найгарніші очі у цьому місті."),
 (22.2,'m',0.9,1.04,"Владе… не треба, я червонію."),
 (26.2,'v',0.85,0.95,"Можна тебе обійняти?"),
 (29.0,'m',0.82,1.03,"Так…"),
 (32.0,'m',0.85,1.02,"Як тепло з тобою."),
 (41.0,'v',0.85,0.95,"Я кохаю тебе, Машо."),
 (44.6,'m',0.82,1.03,"І я тебе кохаю… Дуже."),
 (56.0,'m',0.88,1.0,"Владе… хто це пише?"),
]
voice = np.zeros(SR*DUR); env = {'v':np.zeros(SR*DUR),'m':np.zeros(SR*DUR)}; times=[]
def res(x, sr, pitch):
    n = int(len(x)*SR/sr/pitch)
    return np.interp(np.linspace(0,len(x)-1,n), np.arange(len(x)), x)
for i,(t,who,sp,pt,txt) in enumerate(L):
    ch = list(tts.synthesize(txt.lower().replace('…','...'), SynthesisConfig(speaker_id=1 if who=='v' else 2, length_scale=pt/sp, noise_scale=0.75, noise_w_scale=0.9)))
    x = res(np.concatenate([c.audio_float_array for c in ch]), ch[0].sample_rate, pt)
    nz = np.where(np.abs(x)>0.01)[0]; x = x[nz[0]:nz[-1]+1]
    x *= 0.5/np.percentile(np.abs(x),99)
    nxt = L[i+1][0] if i+1<len(L) else 59.6
    if len(x)/SR > nxt-t-0.15:   # fit into slot
        sf.write('/tmp/_a.wav',x,SR)
        k = min(1.35,len(x)/SR/(nxt-t-0.15))
        subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/_a.wav','-af',f'atempo={k}','/tmp/_b.wav'],check=True)
        x,_ = sf.read('/tmp/_b.wav')
    s=int(t*SR); e=min(s+len(x),SR*DUR)
    voice[s:e]+=x[:e-s]; env[who][s:e]=np.abs(x[:e-s]); times.append((who,t,(e-s)/SR,txt))
rng = np.random.default_rng(3)
def breath(t, dur, gain, f):
    n=int(dur*SR); w=rng.standard_normal(n)
    F=np.fft.rfft(w); fr=np.fft.rfftfreq(n,1/SR)
    F*=np.exp(-((fr-f)/450)**2)+0.5*np.exp(-((fr-f*2.4)/600)**2)
    y=np.fft.irfft(F,n); y/=np.abs(y).max()
    y*=np.sin(np.linspace(0,np.pi,n))**1.6*gain
    s=int(t*SR); voice[s:s+n]+=y
for t,d,g,f in [(9.3,.7,.07,1100),(14.4,.6,.05,1200),(28.0,.8,.08,1000),(34.3,.9,.08,900),(39.4,.8,.1,1100),(50.9,1.2,.09,900),(54.6,.5,.12,1500)]:
    breath(t,d,g,f)
# room reverb
ir = rng.standard_normal(int(.9*SR))*np.exp(-np.linspace(0,7,int(.9*SR))); ir/=np.sqrt((ir**2).sum())
def conv(a,b):
    n=len(a)+len(b); return np.fft.irfft(np.fft.rfft(a,n)*np.fft.rfft(b,n),n)[:len(a)]
voice = voice + 0.12*conv(voice,ir)
# music: soft pad + piano arpeggio
T=np.arange(SR*DUR)/SR; mus=np.zeros(SR*DUR)
hz=lambda m:440*2**((m-69)/12)
def note(t,m,d,g,decay,attack=.008):
    s=int(t*SR); n=min(int(d*SR),SR*DUR-s)
    if n<=0: return
    x=np.arange(n)/SR; f=hz(m)
    y=sum(a*np.sin(2*np.pi*f*h*x) for h,a in ((1,1),(2,.35),(3,.12)))
    e=np.minimum(1,x/attack)*np.exp(-x*decay)*np.minimum(1,(n/SR-x)/.3)
    mus[s:s+n]+=g*y*e
chords=[[57,60,64,69],[53,57,60,65],[48,55,60,64],[55,59,62,67]]
bar=3.2; t=0; i=0
while t<53:
    c=chords[i%4]; big=1.5 if 40<=t<52 else 1
    for m in c[:3]: note(t,m,bar+.6,.035*big,.15,1.0)
    note(t,c[0]-12,bar,.07*big,.6,.05)
    for k,j in enumerate([0,1,2,3,2,1,2,3]): note(t+k*.4,c[j]+12,1.8,.045*big,2.2)
    if t>=25:
        for k,j in enumerate([3,2]): note(t+k*1.6,c[j]+24,2.2,.028*big,1.4,.05)
    t+=bar;i+=1
# cliffhanger
for m in (38,45,50): note(54.4,m,5.6,.08,.15,.4)
for tt in (54.45,54.62): note(tt,93,.5,.12,8)
for k,tt in enumerate(np.arange(55.2,59,.9)): note(tt,26,.5,.3,7)
note(57.8,69,2.2,.07,.8); note(58.5,70,1.5,.08,.8)
mus=mus+0.25*conv(mus,ir)
duck=conv((env['v']+env['m']>0.02).astype(float), np.ones(int(.4*SR))/int(.4*SR))
mus*=1-0.45*np.clip(duck,0,1)
mix=voice+mus*0.75
mix*=np.minimum(1,(60-T)/0.5)*np.minimum(1,T/0.3+0.3)
mix=np.tanh(mix*1.2); mix*=0.92/np.abs(mix).max()
sf.write('mix.wav',mix,SR)
FPS=24
def perframe(e):
    r=np.array([np.sqrt(np.mean(e[int(i*SR/FPS):int((i+1)*SR/FPS)]**2)) for i in range(DUR*FPS)])
    return [round(float(min(1,v/0.18)),2) for v in r]
open('data.js','w').write('const DATA='+json.dumps({'v':perframe(env['v']),'m':perframe(env['m']),'lines':times},ensure_ascii=False)+';')
for x in times: print(x[0],x[1],round(x[2],2))
