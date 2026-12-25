import numpy as np, soundfile as sf
SR=44100; D=60; N=SR*D; T=np.arange(N)/SR; m=np.zeros(N); rng=np.random.default_rng(5)
hz=lambda n:440*2**((n-69)/12)
def note(t,n,d,g,dec,att=.006):
    s=int(t*SR); k=min(int(d*SR),N-s)
    if k<=0: return
    x=np.arange(k)/SR; y=sum(a*np.sin(2*np.pi*hz(n)*h*x) for h,a in ((1,1),(2,.3),(3,.1)))
    m[s:s+k]+=g*y*np.minimum(1,x/att)*np.exp(-x*dec)*np.minimum(1,(k/SR-x)/.2)
ch=[[60,64,67,71],[57,60,64,67],[53,57,60,64],[55,59,62,65]]; t=0; i=0
while t<58:
    c=ch[i%4]; big=1.4 if t>=38 else 1
    for n in c[:3]: note(t,n,3.6,.04*big,.2,.8)
    note(t,c[0]-12,3,.09,.7,.03)
    for k,j in enumerate([0,2,1,3,2,3,1,2]): note(t+k*.375,c[j]+12,1.4,.07,3)
    if t>=22:
        for k,j in enumerate([3,2,1]): note(t+k,c[j]+24,2,.04*big,1.6,.03)
    t+=3; i+=1
w=rng.standard_normal(N); F=np.fft.rfft(w); f=np.fft.rfftfreq(N,1/SR); F/=np.sqrt(1+(f/500)**2); w=np.fft.irfft(F,N); w/=np.abs(w).max()
m=m+w*(.05+.07*np.sin(np.pi*T/7)**4)
m*=np.minimum(1,T/1.0)*np.minimum(1,(D-T)/2.5); m*=.75/np.abs(m).max()
sf.write('mix.wav',m,SR)
