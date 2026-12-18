import sys, subprocess, numpy as np
import scenes
from common import *
part,nparts=int(sys.argv[1]),int(sys.argv[2])
a=NFRAMES*part//nparts; b=NFRAMES*(part+1)//nparts
out=f'{ROOT}/build/part{part}.mp4'
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
  '-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-g','30','-x264-params','keyint=30:min-keyint=30:scenecut=0','-an',out],stdin=subprocess.PIPE)
for n in range(a,b):
    p.stdin.write(scenes.frame(n).tobytes())
    if (n-a)%100==0: print(part,n-a,b-a,flush=True)
p.stdin.close(); p.wait(); print('done',part,a,b)
