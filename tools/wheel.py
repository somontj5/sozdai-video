import cv2, numpy as np, json
full=cv2.imread('assets/obj/obj7_full.png',cv2.IMREAD_UNCHANGED)
bgr=full[...,:3].astype(int); a=full[...,3].copy()
R,G,B=bgr[...,2],bgr[...,1],bgr[...,0]
H,W=a.shape
poly=np.array([[464,64],[559,64],[513,176]],np.int32)
pm=np.zeros((H,W),np.uint8); cv2.fillConvexPoly(pm,poly,255)
gold=((R>170)&(G>140)&(B<170)&(R-B>50)&(a>100)&(pm>0)).astype(np.uint8)*255
gold=cv2.morphologyEx(gold,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
gold=cv2.bitwise_and(gold,pm)
# pointer sprite
x0,x1,y0,y1=455,570,58,182
pal=cv2.GaussianBlur(gold,(0,0),0.9)
ptr=full.copy(); ptr[...,3]=pal
ptr=ptr[y0:y1,x0:x1]
cv2.imwrite('assets/obj/obj7_ptr.png',ptr)
# disc: remove pointer
disc=full.copy()
m=cv2.dilate(gold,np.ones((7,7),np.uint8),iterations=1)
yy,xx=np.mgrid[0:H,0:W]
dist=np.hypot(xx-512,yy-516)
rgb=full[...,:3].copy()
# rim part: copy from the image rotated by 45 deg (dot pattern repeats every 45 deg)
Mr=cv2.getRotationMatrix2D((512,516),45,1.0)
rot=cv2.warpAffine(full,Mr,(W,H),flags=cv2.INTER_CUBIC)
rim=(m>0)&(dist>389)
rgb[rim]=rot[...,:3][rim]
# wedge part: copy from lower
wed=(m>0)&(dist<=389)
yl,xl=np.nonzero(wed)
rgb[yl,xl]=full[yl+55,xl,:3]
disc[...,:3]=rgb
# outside circle -> transparent
cx,cy,r=512,516,435
disc[...,3]=np.where(m>0,np.where(dist<r-2,255,0),disc[...,3]).astype(np.uint8)
d=disc[516-440:516+440,512-440:512+440]
cv2.imwrite('assets/obj/obj7_disc.png',d)
json.dump({'disc_size':880,'ptr_cx':(x0+x1)/2-512,'ptr_cy':(y0+y1)/2-516,'ptr_pivot_y':72-516,'ptr_w':x1-x0,'ptr_h':y1-y0},open('assets/obj/wheel.json','w'))
# preview
bg=np.full((880,880+130,3),(90,140,90),np.uint8)
def paste(im,ox,oy):
    h,w=im.shape[:2]; al=im[...,3:]/255.; roi=bg[oy:oy+h,ox:ox+w]; roi[:]=(im[...,:3]*al+roi*(1-al)).astype(np.uint8)
paste(d,0,0)
paste(cv2.resize(ptr,None,fx=1,fy=1),880,300)
cv2.imwrite('/tmp/wheel_prev.png',bg)
tp=ptr.copy()
