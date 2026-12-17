import cv2 as cv,numpy as np,glob
rows=[]
for k in 'ABCDEFGHIJKL':
 f=sorted(glob.glob(f'art/{k}_*.png'))[-1];im=cv.resize(cv.imread(f),(432,243),interpolation=cv.INTER_AREA)
 cv.putText(im,k,(15,35),cv.FONT_HERSHEY_DUPLEX,.83,(0,0,0),4,cv.LINE_AA)
 cv.putText(im,k,(15,35),cv.FONT_HERSHEY_DUPLEX,.83,(255,245,235),1,cv.LINE_AA);rows.append(im)
cv.imwrite('review/firsts.jpg',np.vstack([np.hstack(rows[j:j+3]) for j in range(0,12,3)]))
