"""量測局部抖動：扣掉全畫面運動（單應矩陣）後，各區塊殘差位移的逐格變化。
用法：python src/local_jitter.py 影片1 [影片2 ...] --range 4 136
穩定的鏡頭約 0.2–0.5 px；數字越大越抖。輸出 4×6 區塊表（上到下、左到右）。"""
import sys
import numpy as np, cv2 as cv


def read(fn):
    cap = cv.VideoCapture(str(fn)); out = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        out.append(f)
    return out


def local(fn, lo, hi, grid=(4, 6)):
    fr = read(fn)[lo:hi]
    gs = [cv.cvtColor(cv.resize(f, (672, 384), interpolation=cv.INTER_AREA), cv.COLOR_BGR2GRAY) for f in fr]
    ys, xs = np.mgrid[4:384:8, 4:672:8]
    pts = np.stack([xs.ravel(), ys.ravel()], 1).astype(np.float32)
    jit = np.zeros(grid); prev = None; cnt = 0
    for a, b in zip(gs, gs[1:]):
        fl = cv.calcOpticalFlowFarneback(a, b, None, .5, 5, 21, 4, 7, 1.5, 0)
        d = fl[pts[:, 1].astype(int), pts[:, 0].astype(int)]
        H, _ = cv.findHomography(pts, pts + d, cv.RANSAC, 1.0)
        q = cv.perspectiveTransform(pts[None], H)[0] - pts
        res = (d - q).reshape(ys.shape + (2,)) * 2
        if prev is not None:
            dd = np.hypot(*(res - prev).transpose(2, 0, 1)); cnt += 1
            R, C = ys.shape
            for i in range(grid[0]):
                for j in range(grid[1]):
                    jit[i, j] += np.median(dd[i * R // grid[0]:(i + 1) * R // grid[0], j * C // grid[1]:(j + 1) * C // grid[1]])
        prev = res
    return jit / cnt


if __name__ == '__main__':
    args = sys.argv[1:]; lo, hi = 0, None
    if '--range' in args:
        i = args.index('--range'); lo, hi = int(args[i + 1]), int(args[i + 2]); args = args[:i] + args[i + 3:]
    for fn in args:
        j = local(fn, lo, hi)
        print(f'{fn}: 局部抖動 平均 {j.mean():.2f}px｜兩側欄 {np.r_[j[:, 0], j[:, -1]].mean():.2f}px｜中央 {j[:, 2:4].mean():.2f}px')
        print('   ', np.round(j, 1).tolist(), flush=True)
