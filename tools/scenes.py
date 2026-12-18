from engine import *
from engine import _c
import json
CREAM=(225,242,250)   # BGR
WH=json.load(open(f'{ROOT}/assets/obj/wheel.json'))
TICKS=wheel_ticks()

def put(cv,cam,sp,x,y,sc=1.0,**k):
    px,py=cam.p(x,y); draw(cv,sp,px,py,sc*cam.s,**k)

# ------------------------------------------------------------ scene 1
GEMS=[ # sprite, target x,y, scale, spin deg/s, phase
 ('obj2_0',170,560,0.85, 14,0.0),('obj2_1',905,520,0.85,-18,1.1),('obj2_2',540,330,0.8, 11,2.0),
 ('obj2_3',130,1010,0.85,-12,3.0),('obj2_4',955,1020,0.85,16,4.0),('obj2_5',280,1420,0.85,-15,5.0),
 ('obj2_6',810,1440,0.85, 13,0.7)]
def s1(t):
    cam=Cam(1+0.05*T(t,0,D[0]))
    cv=cam.bg('bgA')
    big=spr('obj1_0',w=600)
    y=drop_y(t,BIG_FALL,BIG_DUR,-480,930,bounce=46)
    fy=fl(t,16,3.4)*smooth(T(t,BIG_FALL+BIG_DUR,BIG_FALL+BIG_DUR+1.2))
    sq=squash(t,BIG_FALL+BIG_DUR,0.06)
    if t>BIG_FALL-0.1:
        rot=-8*np.exp(-max(0,t-BIG_FALL-BIG_DUR)*2.5)*np.sin(2*np.pi*max(0,t-BIG_FALL)/1.6)
        put(cv,cam,big,540,y+fy,sq,rot=rot,sx=1/np.sqrt(sq))
    for i,(n,gx,gy,gs,spin,ph) in enumerate(GEMS):
        t0=G_FALL[i]
        if t<t0-0.05: continue
        sp=spr(n)
        yy=drop_y(t,t0,G_DUR,-260,gy,bounce=18)
        fy=fl(t,9,3.0,ph)*smooth(T(t,t0+G_DUR,t0+G_DUR+1))
        fx=fl(t,5,4.1,ph)*smooth(T(t,t0+G_DUR,t0+G_DUR+1))
        rot=spin*(t-t0)+ph*20
        put(cv,cam,sp,gx+fx,yy+fy,gs*squash(t,t0+G_DUR,0.07,0.3,7),rot=rot)
    return cv

# ------------------------------------------------------------ scene 2
FIG_X,FIG_FEET=540,1790
ITEMS=[ # name, width, side(-1 left,+1 right), target x, bottom y
 ('obj5_3',320, 1, 730,1178),   # shoes   -> shelf 3
 ('obj5_1',290,-1, 380, 986),   # cap     -> shelf 2 left
 ('obj5_0',560,-1, 400, 790),   # rifle   -> shelf 1
 ('obj5_2',270, 1, 820, 986),   # pistol  -> shelf 2 right
 ('obj5_4',250,-1, 215,1640)]   # smiley  -> beside figure
def s2(t):
    u=T(t,0,D[1])
    cam=Cam(1.10,lerp(35,-35,u),lerp(10,-20,u))
    cv=cam.bg('bgB')
    swapped=t>=FLASH_PEAK
    h=560
    f3=spr('obj3_0',h=h); f4=spr('obj4_0',h=int(h*1064/1001))
    base=1.0+0.012*np.sin(2*np.pi*t/2.8)
    if t<0.6: base*=pop(t,0.0,0.6)
    if not swapped:
        put(cv,cam,f3,FIG_X,FIG_FEET,base,anchor=(0.5,1.0))
    else:
        s=settle_pop(t,FLASH_PEAK,0.16,0.5)
        put(cv,cam,f4,FIG_X,FIG_FEET,base*s,anchor=(0.5,1.0))
    for i,(n,w,side,tx,ty) in enumerate(ITEMS):
        t0=ITEM_T[i]
        if t<t0: continue
        sp=spr(n,w=w)
        e=ease_out(T(t,t0,t0+ITEM_DUR))
        sx=lerp(-360 if side<0 else 1440, tx, e)
        arc=-140*np.sin(np.pi*T(t,t0,t0+ITEM_DUR))
        yy=ty+arc
        arr=t0+ITEM_DUR
        s=settle_pop(t,arr,0.14,0.4)
        rot=(14*side)*(1-e)+ (fl(t,1.2,3.2,i) if t>arr else 0)
        if i==4: yy=ty-30+fl(t,10,2.6)*(1 if t>arr else 0); anch=(0.5,0.5)
        else: anch=(0.5,1.0)
        put(cv,cam,sp,sx,yy,s,rot=rot,anchor=anch)
    a=max(ease_in(T(t,FLASH_PEAK-0.16,FLASH_PEAK)) , 1-ease_out(T(t,FLASH_PEAK,FLASH_PEAK+0.5)) if t>=FLASH_PEAK else 0)
    if FLASH_PEAK-0.16<=t<=FLASH_PEAK+0.5: fade_to(cv,(255,255,255),0.97*a)
    return cv

# ------------------------------------------------------------ scene 3
def s3(t):
    u=T(t,0,D[2])
    cv=bg('bgC',1.15,0,0,lerp(0,4.2,u))
    cam=Cam()
    cx,cy=540,960
    # chest
    if t<WHEEL_IN+0.12:
        ch=spr('obj6_0',w=720)
        if t>=CHEST_IN:
            s=pop(t,CHEST_IN,0.55)
            ox=oy=rot=0.0
            if SHAKE0<=t<SHAKE1:
                ph,amp=shake_phase(t); ox=amp*np.sin(ph); rot=ox*0.18; oy=abs(np.sin(ph*0.5))*-6
            fade=1-T(t,WHEEL_IN,WHEEL_IN+0.12)
            sq=1-0.1*T(t,WHEEL_IN,WHEEL_IN+0.12)
            put(cv,cam,ch,cx+ox,cy+oy,s*sq,rot=rot,alpha=fade)
    # wheel
    if t>=WHEEL_IN:
        sc=0.35+0.65*float(back(T(t,WHEEL_IN,WHEEL_IN+0.7),1.7))
        disc=spr('obj7_disc',w=800); ptr=spr('obj7_ptr',w=105)
        ang=wheel_angle(t)
        put(cv,cam,disc,cx,cy,sc,rot=ang)
        k=np.searchsorted(TICKS,t)-1
        flick=0.0
        if k>=0:
            dt=t-TICKS[k]; flick=-11*np.exp(-dt*26)
        s=800/880
        put(cv,cam,ptr,cx+0.5*s*sc,cy-396*s*sc+8*sc,sc,rot=flick,anchor=(0.5,0.2))
    # gem burst
    if t>=BURST:
        tt=t-BURST
        for i,(n,_,_,_,spin,ph) in enumerate(GEMS):
            ang=i*2*np.pi/7+0.35
            dist=800*ease_out(T(tt,0,1.5))*(0.8+0.25*((i*37)%5)/4)
            x=cx+np.cos(ang)*dist; y=cy+np.sin(ang)*dist*1.15
            s=lerp(0.35,1.05,ease_out(T(tt,0,0.5)))
            al=1-smooth(T(tt,0.7,1.6))
            put(cv,cam,spr(n),x,y,s,rot=spin*3*tt+ph*30,alpha=al)
    return cv

# ------------------------------------------------------------ scene 4
def s4(t):
    cam=Cam(1.0+0.015*T(t,0,D[3]))
    cv=cam.bg('bgD')
    f=spr('obj4_0',h=760)
    bob=fl(t,13,2.6)
    s=pop(t,0.0,0.7) if t<0.7 else 1.0
    put(cv,cam,f,540,1462+bob,s,anchor=(0.5,1.0),rot=fl(t,0.8,3.1))
    B=[('obj8_0',340,265,600,-8),('obj8_1',300,820,520,7),('obj8_2',300,545,310,0)]
    for i,(n,w,bx,by,rot) in enumerate(B):
        t0=BUB_T[i]
        if t<t0: continue
        s=pop(t,t0,0.5)
        fy=fl(t,11,3.0,i*1.7)*smooth(T(t,t0+0.4,t0+1.2)); fx=fl(t,6,3.7,i)*smooth(T(t,t0+0.4,t0+1.2))
        put(cv,cam,spr(n,w=w),bx+fx,by+fy,s,rot=rot+fl(t,2.0,3.3,i)*smooth(T(t,t0+.4,t0+1.2)))
    return cv

# ------------------------------------------------------------ scene 5
def gray_cached(name,w,k):
    key=('g',name,w,k)
    if key not in _c: _c[key]=gray_sprite(spr(name,w=w),k/16)
    return _c[key]
def s5(t):
    u=T(t,0,D[4])
    cam=Cam(1.0+0.02*u)
    cv=cam.bg('bgE')
    k=int(round(smooth(T(t,0.3,D[4]-0.6))*16))
    sc=lerp(1.0,0.5,smooth(T(t,0.0,D[4]-0.4)))
    g=gray_cached('obj1_0',560,k)
    s=pop(t,0.0,0.8) if t<0.8 else 1.0
    put(cv,cam,g,540,lerp(790,880,u)+fl(t,7,4.5),sc*s)
    # figure walks in
    w=smooth(T(t,WALK0,WALK1))
    x=lerp(-130,540,w)
    amp=8*smooth(T(t,WALK0,WALK0+0.8))*(1-smooth(T(t,WALK1-1.0,WALK1)))
    ph=2*np.pi*1.5*t
    y=1590-abs(np.sin(ph))*amp
    rot=np.sin(ph)*1.6*(amp/8)
    put(cv,cam,spr('obj3_0',h=400),x,y,1.0,anchor=(0.5,1.0),rot=rot)
    return cv

# ------------------------------------------------------------ scene 6
STARS=[('obj9_1',300,300,1060,15),('obj9_2',230,800,990,-20),('obj9_3',200,780,1470,10)]
def s6(t):
    cam=Cam(1.0+0.03*T(t,0,D[5]))
    cv=cam.bg('bgF')
    f=spr('obj4_0',h=800)
    s=pop(t,0.0,0.7) if t<0.7 else 1.0
    dt=t-HIT
    ox=oy=rot=0.0
    if 0<=dt<0.7:
        ox=34*np.exp(-dt*6)*np.sin(dt*2*np.pi*8); rot=ox*0.12
    ox+= 0
    oy=fl(t,5,2.8)
    put(cv,cam,f,540+ox,1720+oy,s,anchor=(0.5,1.0),rot=rot)
    # stars
    for i,(n,w,sx,sy,sp_) in enumerate(STARS):
        t0=STAR_T[i]
        if t<t0: continue
        put(cv,cam,spr(n,w=w),sx,sy+fl(t,8,2.4,i),pop(t,t0,0.45),rot=sp_*(t-t0)*1.2)
    # crosshair
    if t>=CROSS_IN-0.05:
        ch=spr('obj9_0',w=560)
        e=ease_io(T(t,CROSS_IN,LOCK))
        x=lerp(1500,540,e); y=lerp(1180,1310,e)
        if t>LOCK: x=540; y=1310
        jit=(1-e)*0+ (np.sin(t*40)*3 if CROSS_IN<t<LOCK else 0)
        sc=1.0
        if t>=LOCK: sc=1-0.08*np.sin(np.pi*T(t,LOCK,LOCK+0.35))
        if t>=HIT: sc*=1+0.2*np.exp(-(t-HIT)*9)
        al=1-smooth(T(t,HIT+1.8,HIT+2.6))
        put(cv,cam,ch,x+jit,y,sc,rot=fl(t,0,1)+ (30*(1-e) if t<LOCK else 0),alpha=al)
    a=smooth(T(t,D[5]-1.0,D[5]))
    fade_to(cv,CREAM,a)
    return cv

SC=[s1,s2,s3,s4,s5,s6]
def frame(n):
    g=n/FPS
    act=[k for k in range(6) if S[k]<=g<S[k]+D[k]]
    if not act: act=[5]
    if len(act)==1:
        k=act[0]; out=SC[k](g-S[k])
    else:
        a,b=act[0],act[-1]
        A=SC[a](g-S[a]); B=SC[b](g-S[b])
        m=smooth((g-S[b])/XF)
        out=A*(1-m)+B*m
    return np.clip(out,0,255).astype(np.uint8)

if __name__=='__main__':
    import sys
    for a in sys.argv[1:]:
        g=float(a); n=int(round(g*FPS))
        cv2.imwrite(f'/tmp/f_{a}.png',frame(n))
