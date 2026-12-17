"""量測片段在時間軸用到的那段的頓挫程度。用法：python src/judder.py A C I ...
頓挫比 = 每格運動量的高頻起伏 ÷ 平均運動量，越小越順；同時比較 clip.mp4 與 clip_smooth.mp4。"""
import sys, json
from pathlib import Path
import numpy as np, cv2 as cv

edl = json.load(open('src/timeline.json'))


def used(k):
    r = [(s, s + round((b - a) * 24)) for (kk, a, s), (_, b, _) in zip(edl, edl[1:]) if kk == k]
    return min(x for x, _ in r), max(y for _, y in r)


def steps(fn, lo, hi):
    cap = cv.VideoCapture(str(fn)); fr = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        fr.append(cv.cvtColor(cv.resize(f, (448, 256), interpolation=cv.INTER_AREA), cv.COLOR_BGR2GRAY))
    fr = fr[lo:hi]
    m, t = [], []
    for a, b in zip(fr, fr[1:]):
        fl = cv.calcOpticalFlowFarneback(a, b, None, .5, 4, 15, 3, 5, 1.1, 0) * 3
        m.append(float(np.median(np.hypot(fl[..., 0], fl[..., 1]))))
        t.append(np.median(fl.reshape(-1, 2), 0))
    return np.array(m), np.cumsum(np.array(t), 0)


def shake(tr):
    k = np.exp(-np.arange(-15, 16) ** 2 / 50.); k /= k.sum()
    sm = np.stack([np.convolve(np.pad(tr[:, c], 15, mode='edge'), k, 'valid') for c in range(2)], 1)
    r = np.hypot(*(tr - sm).T)
    return float(np.sqrt((r ** 2).mean()))


def ratio(m):
    k = np.ones(9) / 9
    sm = np.convolve(np.pad(m, 4, mode='edge'), k, 'valid')
    return (m - sm).std() / max(sm.mean(), 1e-3), sm.mean()


for k in sys.argv[1:]:
    lo, hi = used(k)
    out = [k]
    for name in ('clip.mp4', 'clip_smooth.mp4'):
        p = Path('shots') / k / name
        if p.exists():
            m, tr = steps(p, lo, hi)
            r, mu = ratio(m)
            out.append(f'{name}: 頓挫比 {r:.2f}、晃動 {shake(tr):.2f}px（平均 {mu:.1f}px/格）')
    print('｜'.join(out), flush=True)
