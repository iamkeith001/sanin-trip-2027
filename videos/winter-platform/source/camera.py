cam=obj('Film Camera',data.cameras.new('35 mm'),(0,0,0));s.camera=cam;cam.data.lens=43;cam.data.clip_end=1000
shots=json.load(open('source/story.json'))
# train center at start/end, camera position relative to lead, focus relative to lead
rail={0:(-8,7,(9,-17,4),(7,-21,4),(-.1,0,2.96),(-2,0,3.85)),
2:(-6,6,(6.9,-5.5,1.5),(3.7,-6.5,2.5),(1.7,0,1.1),(.4,0,1.03)),
6:(-8,6,(7,-9,7),(12,-12,8),(-1,0,.83),(-2.6,0,.75)),
8:(-6,7,(-3,-5,1.1),(-7,-6,1.82),(0,0,1.1),(-6,0,1.07)),
10:(-11,8,(12,-8.2,2.7),(6,-7,1.1),(1.5,0,1.3),(1.68,0,1.08)),
14:(-6,24,(6,-14,3.8),(-22,-27,4),(-3,0,2.1),(-23,0,5.2))}
for i,(a,b,k,title,en,t,vo) in enumerate(shots):
 f=a*24+1;end=b*24
 s.timeline_markers.new(title or 'In transit',frame=f)
 if k==0:
  x,y,C,D,A,H=rail[i]
  for frame,X,c,h in [(f,x,C,A),(end,y,D,H)]:
   key(train,frame,(X,0,0));key(cam,frame,(c[0]+X,c[1],c[2]),(Vector(h)-Vector(c)).to_track_quat('-Z','Y').to_euler())
 else:
  if not 'cards' in globals():continue
  card=cards[k]
  for r in range(end-f+1):
   u=r/(end-f);place(cam,card,k,u,f+r)
   if r==0 or r==end:key(train,f+r,(0,0,0))
s.frame_set(1)
if 'cards' in globals():
 B.context.preferences.filepaths.save_version=0
 if (root/'audio/master.wav').exists():exec((root/'source/tracks.py').read_text())
 B.ops.file.pack_all()
 B.ops.wm.save_as_mainfile(filepath=str(root/'冬日候車室.blend'))
def renderframes(frames,w,folder):
 path=tmp/folder;path.mkdir(exist_ok=True)
 s.render.resolution_percentage=w
 for f in frames:
  s.frame_set(f);s.render.filepath=str(path/f'{f:04d}.jpg');B.ops.render.render(write_still=True)
  print('FRAME',f,flush=True)
renderframes([65,429,908,1150,1390,1990] if 'cards' not in globals() else [65,429,865,958,1150,1345,1390,2000],40,'test')
