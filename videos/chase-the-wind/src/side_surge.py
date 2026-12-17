"""量測推鏡時兩側近景「一衝一退」的程度。用法：python src/side_surge.py 影片1 [影片2 ...] --range 4 136
輸出：兩側沿離心方向的逐格速度（1344 寬像素）的高頻起伏、往回退的格數、最大單格衝刺。"""
import sys
import numpy as np, cv2 as cv
from local_jitter import read


def surge(fn, lo, hi):
    fr = read(fn)[lo:hi]
    gs = [cv.cvtColor(cv.resize(f, (672, 384), interpolation=cv.INTER_AREA), cv.COLOR_BGR2GRAY) for f in fr]
    yy, xx = np.mgrid[0:384, 0:672].astype(np.float32); cx, cy = 336, 170
    rx, ry = xx - cx, yy - cy; r = np.hypot(rx, ry) + 1e-3; ux, uy = rx / r, ry / r
    side = (xx < 120) | (xx > 552); v = []
    for a, b in zip(gs, gs[1:]):
        fl = cv.calcOpticalFlowFarneback(a, b, None, .5, 5, 21, 4, 7, 1.5, 0) * 2
        v.append(float(np.median((fl[..., 0] * ux + fl[..., 1] * uy)[side])))
    v = np.array(v); sm = np.convolve(np.pad(v, 4, mode='edge'), np.ones(9) / 9, 'valid')
    return v, np.std(v - sm)


if __name__ == '__main__':
    args = sys.argv[1:]; lo, hi = 0, None
    if '--range' in args:
        i = args.index('--range'); lo, hi = int(args[i + 1]), int(args[i + 2]); args = args[:i] + args[i + 3:]
    for fn in args:
        v, s = surge(fn, lo, hi)
        print(f'{fn}: 高頻起伏 {s:.2f}px｜往回 {(v < -0.5).sum()}/{len(v)} 格｜最大單格 {v.max():.1f}px｜平均 {v.mean():.2f}px/格', flush=True)
