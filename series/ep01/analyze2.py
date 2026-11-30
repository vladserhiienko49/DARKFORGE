import numpy as np, soundfile as sf, scipy.signal as ss, subprocess, re, json, sys
SR=48000
def lufs(path):
    r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',path,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    return re.findall(r' I:\s+(-?[\d.]+) LUFS',r)[-1], re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r)[-1], re.findall(r'LRA:\s+([\d.]+) LU',r)[-1]
print('mix2 I/TP/LRA', lufs('mix2.wav'))
m,_=sf.read('mix2.wav'); print('clip frac', float((np.abs(m)>0.99).mean()), 'peak', round(float(np.abs(m).max()),3))
V,_=sf.read('stem2_vo.wav'); Mu,_=sf.read('stem2_music.wav'); Sx,_=sf.read('stem2_sfx.wav'); v=V.mean(1); mu=Mu.mean(1); sx=Sx.mean(1)
exec(open('audio2.py').read().split('VO_START = dict(')[1].split('LEVEL')[0].join(['VS = dict(','']) ) if False else None
import importlib.util
spec=importlib.util.spec_from_file_location('a2','audio2.py'); a2=importlib.util.module_from_spec(spec); spec.loader.exec_module(a2)
act=np.zeros(len(v),bool)
for k,s,du in a2.lines(): act[int(s*SR):int((s+du)*SR)]=True
rms=lambda x: 20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
print('in-speech: VO %.1f music %.1f sfx %.1f => VO-music %.1f, VO-sfx %.1f dB'%(rms(v[act]),rms(mu[act]),rms(sx[act]),rms(v[act])-rms(mu[act]),rms(v[act])-rms(sx[act])))
print('no-speech: music %.1f sfx %.1f'%(rms(mu[~act]),rms(sx[~act])))
edges=np.diff(np.r_[0,act.astype(int),0]); st=np.where(edges==1)[0]; en=np.where(edges==-1)[0]; prev=0; gaps=[]
for a,b in zip(st,en):
    if (a-prev)/SR>=2.0: gaps.append((round(prev/SR,1),round(a/SR,1)))
    prev=b
gaps.append((round(prev/SR,1),90.0)); print('voice-free gaps >=2s:',gaps,'speech share %.0f%%'%(100*act.mean()))
# per-line level (short-term) of VO vs music within line
for k,s,du in a2.lines():
    i,j=int(s*SR),int((s+du)*SR); print(k,'VO %.1f mus %.1f sfx %.1f'%(rms(v[i:j]),rms(mu[i:j]),rms(sx[i:j])),end=' | ')
print()
