from finish import *
video=out/'冬日候車室.mp4'
cap=cv.VideoCapture(str(video));used={};vals=[];deltas=[]
keys=samples+[1,24,65,105,144,145,262,424,624,625,767,820,959,960,961,1104,1105,1199,1201,1344,1345,1441,1583,1585,1776,1777,1919,1921,2016,2076,2112]
for f in range(1,2113):
 ret,fr=cap.read()
 assert ret and fr.shape==(1080,1920,3),f
 if f in keys:used[f]=fr.copy()
 small=cv.resize(fr,(100,56),interpolation=cv.INTER_AREA)
 vals.append(small.mean())
 if f>1:deltas.append(cv.absdiff(small,prev).mean())
 prev=small
assert not cap.read()[0]
sheet(samples,out/'冬日候車室_分鏡.jpg',used.get);sheet(keys[len(samples):],tmp/'edges.jpg',used.get)
print('range',min(vals[:-22]),max(vals),'unchanged',sum(x<.04 for x in deltas),'dark frames',np.flatnonzero(np.array(vals)<5)+1)
info=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,pix_fmt,r_frame_rate,duration,channels,sample_rate,nb_frames:format=duration,size','-of','json',str(video)]))
print(info);(out/'check.json').write_text(json.dumps(dict(info=info,decoded=len(vals),cuts=15),indent=2))
