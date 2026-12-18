import cv2, numpy as np, os
from common import *
cv2.setNumThreads(1)
_c={}
def smooth(u): u=float(np.clip(u,0,1)); return u*u*(3-2*u)
def T(t,a,b): return float(np.clip((t-a)/(b-a),0,1))
def lerp(a,b,u): return a+(b-a)*u

def spr(name,w=None,h=None,shadow=True,sharpen=False):
    key=(name,w,h,shadow)
    if key in _c: return _c[key]
    im=cv2.imread(f'{ROOT}/assets/obj/{name}.png',cv2.IMREAD_UNCHANGED)
    ih,iw=im.shape[:2]
    s=(w/iw) if w else ((h/ih) if h else 1.0)
    nw,nh=max(2,int(round(iw*s))),max(2,int(round(ih*s)))
    f=im.astype(np.float32); f[...,3]/=255.; f[...,:3]*=f[...,3:]
    f=cv2.resize(f,(nw,nh),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
    if s>1.2:
        bl=cv2.GaussianBlur(f,(0,0),1.2); f=f+0.6*(f-bl)
    f[...,3]=np.clip(f[...,3],0,1); f[...,:3]=np.clip(f[...,:3],0,255)
    f[...,:3]=np.minimum(f[...,:3],255*f[...,3:])
    if shadow:
        sig=max(4.0,0.016*max(nw,nh)); dy=1.5*sig; dx=0.5*sig
        pad=int(4*sig+dy)+2
        fp=cv2.copyMakeBorder(f,pad,pad,pad,pad,cv2.BORDER_CONSTANT,value=0)
        a=fp[...,3]
        M=np.float32([[1,0,dx],[0,1,dy]])
        sh=cv2.warpAffine(a,M,(fp.shape[1],fp.shape[0]))
        sh=cv2.GaussianBlur(sh,(0,0),sig)*0.30
        col=np.float32([55,30,22])  # dark navy (BGR)
        inv=1-fp[...,3:]
        fp[...,:3]=fp[...,:3]+col*(sh[...,None]*inv)
        fp[...,3]=fp[...,3]+sh*inv[...,0]
        f=fp
    else: pad=0
    d={'img':np.ascontiguousarray(f),'pad':pad,'w':nw,'h':nh}
    _c[key]=d; return d

def gray_sprite(sp,k):
    """desaturate premultiplied sprite by k (0..1) with slight darkening"""
    img=sp['img']; a=img[...,3:]
    rgb=img[...,:3]
    g=(0.114*rgb[...,0]+0.587*rgb[...,1]+0.299*rgb[...,2])[...,None]
    g=g*np.float32([1.0,1.0,1.0])*(1-0.18*k)
    out=img.copy(); out[...,:3]=rgb*(1-k)+g*k
    return {'img':out,'pad':sp['pad'],'w':sp['w'],'h':sp['h']}

def draw(cv,sp,x,y,sc=1.0,rot=0.0,alpha=1.0,anchor=(0.5,0.5),sx=None):
    if sc<=0.003 or alpha<=0.003: return
    img=sp['img']; ih,iw=img.shape[:2]
    ax=sp['pad']+anchor[0]*sp['w']; ay=sp['pad']+anchor[1]*sp['h']
    th=np.deg2rad(rot); c=np.cos(th)*sc; s=np.sin(th)*sc
    cx=c*(sx if sx else 1.0)
    M=np.array([[cx,-s,x-(cx*ax-s*ay)],[s*(sx if sx else 1.0),c,y-(s*(sx if sx else 1.0)*ax+c*ay)]],np.float32)
    cor=np.array([[0,0],[iw,0],[iw,ih],[0,ih]],np.float32)
    pts=cor@M[:,:2].T+M[:,2]
    x0=max(int(np.floor(pts[:,0].min())),0); x1=min(int(np.ceil(pts[:,0].max()))+1,W)
    y0=max(int(np.floor(pts[:,1].min())),0); y1=min(int(np.ceil(pts[:,1].max()))+1,H)
    if x1<=x0 or y1<=y0: return
    M2=M.copy(); M2[0,2]-=x0; M2[1,2]-=y0
    p=cv2.warpAffine(img,M2,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
    a=p[...,3:4]*alpha
    roi=cv[y0:y1,x0:x1]
    roi*=(1-a); roi+=p[...,:3]*alpha

_bg={}
def bg(name,scale=1.0,ox=0.0,oy=0.0,rot=0.0):
    if name not in _bg: _bg[name]=cv2.imread(f'{ROOT}/assets/bg/{name}.png')
    M=cv2.getRotationMatrix2D((W/2,H/2),-rot,scale); M[0,2]+=ox; M[1,2]+=oy
    out=cv2.warpAffine(_bg[name],M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    return out.astype(np.float32)

class Cam:
    def __init__(s,scale=1.0,ox=0.0,oy=0.0): s.s,s.ox,s.oy=scale,ox,oy
    def p(s,x,y): return (W/2+(x-W/2)*s.s+s.ox, H/2+(y-H/2)*s.s+s.oy)
    def bg(s,name): return bg(name,s.s,s.ox,s.oy)

def drop_y(t,t0,dur,y0,y1,bounce=22):
    if t<t0: return y0
    u=(t-t0)/dur
    if u<1: return y0+(y1-y0)*u*u
    dt=t-t0-dur
    return y1-bounce*np.exp(-dt*5.5)*abs(np.sin(dt*2*np.pi/0.55))
def squash(t,t0,amp=0.05,per=0.38,k=6.0):
    if t<t0: return 1.0
    dt=t-t0; return 1+amp*np.exp(-k*dt)*np.sin(2*np.pi*dt/per)
def settle_pop(t,t0,amp=0.16,dur=0.4):
    if t<t0: return 1.0
    u=np.clip((t-t0)/dur,0,1); return 1+amp*np.sin(np.pi*u)*(1-0.4*u)
def fade_to(cv,col,a):
    if a<=0.003: return
    cv*= (1-a); cv+= np.float32(col)*a
