import subprocess, json, numpy as np, os
ROOT='/home/user/webapp'
FPS=30; W=1080; H=1920; XF=0.3
def _dur(p):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]).decode().strip())
D=[_dur(f'{ROOT}/assets/audio/v{i}.mp3') for i in range(1,7)]
S=[sum(D[:i])-XF*i for i in range(6)]          # global start of each scene
TOTAL=S[5]+D[5]
NFRAMES=int(round(TOTAL*FPS))

# ---- shared event times (local scene seconds) used by both video and audio ----
# scene 1
G_FALL=[4.4,5.0,5.6,6.2,6.8,7.4,8.0]; G_DUR=0.8; BIG_FALL=2.3; BIG_DUR=0.9
# scene 2 (shoes, cap, rifle, pistol, smiley)
ITEM_T=[2.0,2.7,3.7,4.15,5.0]; ITEM_DUR=0.7
FLASH_PEAK=8.5
# scene 3
CHEST_IN=0.45; SHAKE0=1.2; SHAKE1=3.0; WHEEL_IN=3.05; BURST=8.7
# scene 4  (?, !, ...)
BUB_T=[3.7,4.5,6.1]
# scene 5
WALK0=0.4; WALK1=9.4
# scene 6
CROSS_IN=3.6; LOCK=4.9; HIT=5.3; STAR_T=[5.3,5.42,5.56]

def shake_phase(t):
    T=SHAKE1-SHAKE0; u=np.clip((t-SHAKE0)/T,0,1)
    return 2*np.pi*T*(2.5*u+10*u**3/3), 4+34*u**1.5
def shake_peaks():
    ts=np.arange(SHAKE0,SHAKE1,0.001); ph,_=shake_phase(ts)
    k=np.floor((ph-np.pi/2)/np.pi).astype(int)
    idx=np.nonzero(np.diff(k)>0)[0]
    return ts[idx+1]

def wheel_angle(t):
    u=np.clip((t-WHEEL_IN)/(D[2]-WHEEL_IN),0,1)
    return 360*5.5*(1-(1-u)**3)
def wheel_ticks():
    ts=np.arange(WHEEL_IN,D[2],0.002); a=wheel_angle(ts)
    k=np.floor(a/45).astype(int)
    idx=np.nonzero(np.diff(k)>0)[0]
    return ts[idx+1]

def ease_out(u): u=np.clip(u,0,1); return 1-(1-u)**3
def ease_in(u): u=np.clip(u,0,1); return u*u
def ease_io(u): u=np.clip(u,0,1); return u*u*(3-2*u)
def back(u,c1=2.2):
    u=np.clip(u,0,1); c3=c1+1
    return 1+c3*(u-1)**3+c1*(u-1)**2
def pop(t,t0,dur=0.45):
    """scale 0->1 with overshoot, 0 before t0"""
    if t<t0: return 0.0
    return float(back((t-t0)/dur))
def fl(t,amp,per,ph=0): return amp*np.sin(2*np.pi*t/per+ph)

if __name__=='__main__':
    print(D,S,TOTAL,NFRAMES)
