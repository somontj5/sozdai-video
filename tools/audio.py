import numpy as np, subprocess, wave
from scipy import signal
from common import *
SR=44100
rng=np.random.default_rng(7)
N=int(TOTAL*SR)+SR
def load(p):
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'])
    return np.frombuffer(raw,np.float32).reshape(-1,2).copy()
voice=np.zeros((N,2),np.float32)
for k in range(6):
    v=load(f'{ROOT}/assets/audio/v{k+1}.mp3')
    n=len(v); fo=int(XF*SR)
    env=np.ones(n,np.float32); env[-fo:]=np.linspace(1,0,fo)**1.0
    env[:int(0.02*SR)]*=np.linspace(0,1,int(0.02*SR))
    i0=int(round(S[k]*SR)); voice[i0:i0+n]+=v*env[:,None]
fx=np.zeros((N,2),np.float32); 
def add(sig,t,gain=1.0,pan=0.0):
    i=int(round(t*SR)); 
    if i<0 or i>=N: return
    sig=sig[:N-i]; l=np.sqrt((1-pan)/2); r=np.sqrt((1+pan)/2)
    fx[i:i+len(sig),0]+=sig*gain*l; fx[i:i+len(sig),1]+=sig*gain*r
def tt(d): return np.arange(int(d*SR))/SR
def whoosh(d=0.5,f0=400,f1=2500,up=True):
    t=tt(d); n=rng.standard_normal(len(t))
    fc=np.geomspace(f0,f1,len(t)) if up else np.geomspace(f1,f0,len(t))
    out=np.zeros(len(t)); 
    # time-varying bandpass via blocks
    B=256; z=None
    for i in range(0,len(t),B):
        f=fc[i]; b,a=signal.butter(2,[f*0.7/(SR/2),min(f*1.4,SR/2*0.95)/(SR/2)],'band')
        seg=n[i:i+B]
        if z is None: z=signal.lfilter_zi(b,a)*0
        y,z=signal.lfilter(b,a,seg,zi=z) if False else (signal.lfilter(b,a,np.concatenate([n[max(0,i-64):i],seg]))[-len(seg):],None)
        out[i:i+B]=y
    env=np.sin(np.pi*np.clip(t/d,0,1))**1.6
    return (out*env*2.2).astype(np.float32)
def pop(f=520,d=0.16):
    t=tt(d); fr=f*(1+0.9*np.exp(-t*40)); ph=2*np.pi*np.cumsum(fr)/SR
    return (np.sin(ph)*np.exp(-t*24)).astype(np.float32)
def thud(d=0.3,f=90):
    t=tt(d); ph=2*np.pi*np.cumsum(f*(1+1.5*np.exp(-t*30)))/SR
    return (np.sin(ph)*np.exp(-t*14)).astype(np.float32)
def tick(f=1500,d=0.05):
    t=tt(d); return (np.sin(2*np.pi*f*t)*np.exp(-t*90)+0.4*rng.standard_normal(len(t))*np.exp(-t*140)).astype(np.float32)
def chime(f=1046,d=0.8):
    t=tt(d); return ((np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*2.01*t)+0.25*np.sin(2*np.pi*f*3*t))*np.exp(-t*5)*0.5).astype(np.float32)
def glass(d=0.5):
    t=tt(d); s=sum(np.sin(2*np.pi*f*t)*np.exp(-t*(8+i*2)) for i,f in enumerate([1760,2349,2960,3520]))
    return (s*0.3).astype(np.float32)
def rattle(d=0.12):
    t=tt(d); return (rng.standard_normal(len(t))*np.exp(-t*50)*0.8).astype(np.float32)
def noise_burst(d=0.35):
    t=tt(d); n=rng.standard_normal(len(t)); b,a=signal.butter(2,[300/(SR/2),6000/(SR/2)],'band')
    return (signal.lfilter(b,a,n)*np.exp(-t*9)*2).astype(np.float32)

G=lambda k,t:S[k]+t
# ---- scene 1
add(whoosh(0.7,300,2200,False),G(0,BIG_FALL-0.35),0.35)
add(thud(0.4,70),G(0,BIG_FALL+BIG_DUR),0.7); add(chime(880,1.0),G(0,BIG_FALL+BIG_DUR),0.15)
for i,t0 in enumerate(G_FALL):
    add(whoosh(0.4,500,2500,False),G(0,t0-0.1),0.16,pan=(-0.5 if i%2 else 0.5))
    add(glass(0.5),G(0,t0+G_DUR),0.22,pan=(-0.5 if i%2 else 0.5))
# ---- scene 2
add(pop(500),G(1,0.0)+0.05,0.4)
for i,t0 in enumerate(ITEM_T):
    side=[1,-1,-1,1,-1][i]
    add(whoosh(0.55,350,2600,True),G(1,t0),0.3,pan=-side*0.6)
    add(pop(480+i*70),G(1,t0+ITEM_DUR),0.5,pan=-side*0.4); add(thud(0.18,140),G(1,t0+ITEM_DUR),0.25)
add(whoosh(0.4,300,5000,True),G(1,FLASH_PEAK-0.4),0.4)
add(noise_burst(0.6),G(1,FLASH_PEAK-0.02),0.35); add(chime(1318,1.2),G(1,FLASH_PEAK),0.3); add(pop(700,0.2),G(1,FLASH_PEAK+0.05),0.5)
# ---- scene 3
add(pop(380),G(2,CHEST_IN),0.55); add(thud(0.4,70),G(2,CHEST_IN+0.05),0.6); add(whoosh(0.5,300,2000,True),G(2,CHEST_IN-0.1),0.3)
for p in shake_peaks(): add(rattle(),G(2,p),0.32,pan=(0.4 if int(p*100)%2 else -0.4))
add(thud(0.6,60),G(2,SHAKE1),0.7); add(whoosh(0.7,300,5000,True),G(2,SHAKE1-0.3),0.4); add(chime(1046,1.4),G(2,WHEEL_IN+0.3),0.3)
for p in wheel_ticks(): add(tick(1400+800*(p<WHEEL_IN+5)),G(2,p),0.3)
add(chime(1568,1.6),G(2,D[2]-3.0),0.0)
add(noise_burst(0.8),G(2,BURST),0.45); add(whoosh(1.0,300,3500,True),G(2,BURST-0.05),0.3)
for i in range(7): add(glass(0.6),G(2,BURST+0.05+0.07*i),0.2,pan=np.sin(i*1.3)*0.7)
# ---- scene 4
add(pop(440),G(3,0.0)+0.05,0.4); add(whoosh(0.5,300,2000,True),G(3,0.0),0.25)
for i,t0 in enumerate(BUB_T):
    add(pop([620,800,540][i],0.2),G(3,t0),0.55,pan=[-0.5,0.5,0.0][i]); add(whoosh(0.35,500,2500,True),G(3,t0-0.12),0.18)
# ---- scene 5
add(pop(300,0.25),G(4,0.1),0.3)
for k in range(0,16):
    t=1.0+k*0.6; 
    if t<D[4]-1: add(tick(300,0.06),G(4,t),0.035)
add(whoosh(2.5,200,900,True),G(4,3.5),0.08)
# ---- scene 6
add(pop(420),G(5,0.05),0.35); add(whoosh(0.5,300,1800,True),G(5,0.0),0.2)
add(whoosh(1.3,400,3000,True),G(5,CROSS_IN-0.1),0.3)
add(tick(900,0.09),G(5,LOCK),0.55); add(thud(0.35,110),G(5,HIT),0.7); add(noise_burst(0.3),G(5,HIT),0.3)
for i,t0 in enumerate(STAR_T): add(pop(700+i*180,0.2),G(5,t0),0.5,pan=[-0.5,0.5,0.4][i]); add(glass(0.5),G(5,t0),0.18)
add(whoosh(1.0,300,2500,False),G(5,D[5]-1.0),0.16)
# ---- ambient pad
t=np.arange(N)/SR; pad=np.zeros(N)
chords=[[220,277.2,329.6],[196,246.9,293.7],[174.6,220,261.6],[196,246.9,293.7]]
seg=12.0
for j,tn in enumerate(np.arange(0,TOTAL+seg,seg)):
    ch=chords[j%4]
    w=np.clip(1-np.abs(t-(tn+seg/2))/(seg*0.75),0,1)**1.2
    for f in ch:
        for det in (-0.4,0.4):
            pad+=w*np.sin(2*np.pi*(f+det)*t+f)*0.5
    pad+=w*np.sin(2*np.pi*(ch[0]/2)*t)*0.5
pad*=0.5*(0.85+0.15*np.sin(2*np.pi*t/9))
b,a=signal.butter(2,1400/(SR/2)); pad=signal.lfilter(b,a,pad)
pad*=np.clip(t/2,0,1)*np.clip((TOTAL-t)/3,0,1)
amb=np.stack([pad,np.roll(pad,int(0.012*SR))],1).astype(np.float32)
# music ducking under voice
vm=np.abs(voice).max(1); vm=signal.lfilter(*signal.butter(1,6/(SR/2)),vm)
duck=1-0.45*np.clip(vm*6,0,1)
# mix
mix=voice*1.0 + amb*0.07*duck[:,None]*1.0 + fx*0.55*(1-0.25*np.clip(vm*6,0,1))[:,None]
mix=mix[:int(TOTAL*SR)]
pk=np.abs(mix).max(); print('peak',pk)
# gentle limiter
mix=np.tanh(mix*0.95)/np.tanh(0.95)
mix=mix/np.abs(mix).max()*0.89
pcm=(mix*32767).astype(np.int16)
with wave.open(f'{ROOT}/build/mix.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('voice rms',np.sqrt((voice**2).mean()),'amb',np.sqrt((amb*0.07)**2).mean(),'fx',np.sqrt(((fx*0.55)**2).mean()))
