"""Match the unobscured right 35% of the L shot. Compare per-frame normalized luma to remove fade."""
import numpy as np, subprocess as sp
def read(fn,filters):
 raw=sp.check_output(['ffmpeg','-v','error','-i',fn,'-vf',filters+',crop=672:1080:1248:0,scale=224:360:flags=area','-an','-pix_fmt','gray','-f','rawvideo','-'])
 x=np.frombuffer(raw,np.uint8).reshape(-1,360,224).astype('float32')
 # reject low-frequency shading
 import cv2 as cv
 for frame in x:frame-=cv.GaussianBlur(frame,(31,31),6)
 return x/np.maximum(.001,np.std(x,axis=(1,2),keepdims=True))
x=read('../shots/L/clip.mp4','scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080')
y=read('film/第九件行李_迴廊版.mp4','trim=start_frame=1164,setpts=PTS-STARTPTS')
assert len(y)==144 and len(x)>=148
for a,b in [(0,20),(20,120),(120,140),(0,144)]:
 dist=[(round(float(((x[a+k:b+k]-y[a:b])**2).mean()),6),k) for k in range(15)]
 best=sorted(dist)
 print(f'L13 final {1164+a}..{1164+b-1} best starting offset {best[0][1]} expected 4, best three (error, offset)',best[:3])
 assert best[0][1]==4
