import cv2, numpy as np
from scipy import ndimage as ndi
import glob, os

def key(path):
    img = cv2.imread(path)  # BGR
    f = img.astype(np.float32)
    # magenta distance
    d = np.sqrt((f[...,2]-255)**2 + (f[...,1]-0)**2 + (f[...,0]-255)**2)
    a = np.clip((d-115)/(205-115), 0, 1)
    a = cv2.GaussianBlur(a,(0,0),0.8)
    a = np.clip((a-0.1)/0.8,0,1)
    core = a > 0.98
    core = ndi.binary_erosion(core, iterations=3)
    # nearest core color for non-core pixels (despill)
    idx = ndi.distance_transform_edt(~core, return_distances=False, return_indices=True)
    col = img[idx[0], idx[1]]
    out = np.dstack([col, (a*255).astype(np.uint8)])
    return out

for p in sorted(glob.glob('assets/raw/obj*.jpg')):
    n = os.path.basename(p)[:-4]
    rgba = key(p)
    # remove tiny specks
    lab, k = ndi.label(rgba[...,3] > 20)
    sizes = ndi.sum(np.ones_like(lab), lab, range(1,k+1))
    for i,s in enumerate(sizes,1):
        if s < 400: rgba[lab==i,3]=0
    cv2.imwrite(f'assets/obj/{n}_full.png', rgba)
    lab, k = ndi.label(ndi.binary_dilation(rgba[...,3] > 20, iterations=6))
    objs = ndi.find_objects(lab)
    print(n, rgba.shape, k)
    comps=[]
    for i,sl in enumerate(objs,1):
        m = (lab[sl]==i)
        crop = rgba[sl].copy()
        crop[...,3] = np.where(m, crop[...,3], 0)
        h,w = crop.shape[:2]
        comps.append((sl[1].start, sl[0].start, crop))
    comps.sort(key=lambda c:(c[1]//250, c[0]))
    for j,(x,y,c) in enumerate(comps):
        cv2.imwrite(f'assets/obj/{n}_{j}.png', c)
        print('  ',j,c.shape[:2],(x,y))
for p in sorted(glob.glob('assets/raw/bg*.jpg')):
    n = os.path.basename(p)[:-4]
    im = cv2.imread(p)
    im = cv2.resize(im,(1080,1920),interpolation=cv2.INTER_LANCZOS4)
    cv2.imwrite(f'assets/bg/{n}.png', im)
    print(n, im.shape)
