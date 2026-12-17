"""依「近景前進量」重排時間，消除推鏡時兩側近景一衝一退的抽搐（本機，不花 Colab 單元）。

用法：python src/progress_retime.py C 來源.mp4   → 輸出 shots/C/clip_smooth.mp4（格數、fps 不變）
參數（環境變數）：SIGMA=8（目標進度曲線的平滑程度，格）、SHUTTER=0.5（模擬 180° 快門的動態模糊，預設 0 不加）、
      FRAC=0.62（只用原片前 62% 的路程攤滿整段，等於放慢到約 6 成速度；預設 1 不放慢）、
      LINEAR=1（目標進度改成直線＝全程等速前進；預設 0 只做平滑、保留原本的加減速）

城崎（C）實測：中央遠景幾乎不動，兩側近景卻在一格內往前衝 20–30 px、下一格退 10–15 px，
131 格裡有 39–52 格是往回退。全畫面防抖、局部平均都修不到。
做法：
1. 量兩側近景沿「離開畫面中心」方向的逐格速度，累積成近景進度 P。
2. 把 P 高度平滑並保持遞增，當作每個輸出格的目標進度 Q。
3. 每個輸出格在原片中找「進度跨過 Q、時間最接近」的相鄰兩格，用雙向光流插出那個小數位置。
   往回退的格子自然被跳過；大跳的地方會補出中間格。
"""
import os, sys, subprocess as sp
from pathlib import Path
import numpy as np, cv2 as cv

cv.setNumThreads(8)
SIGMA = float(os.environ.get('SIGMA', '8'))
SHUTTER = float(os.environ.get('SHUTTER', '0'))   # 快門角／360，例 0.5＝180°；0＝不加模糊
FRAC = float(os.environ.get('FRAC', '1'))         # 用掉原片多少比例的路程；<1 即放慢
LINEAR = os.environ.get('LINEAR', '0') == '1'     # 全程等速
SIDE = 0.18          # 左右各取畫面寬度的這個比例當「近景」
CENTER = (0.5, 0.44) # 推鏡的消失點（相對座標）


def read(fn):
    cap = cv.VideoCapture(str(fn)); out = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        out.append(f)
    return out


def flow(a, b, sc=0.5):
    ga = cv.cvtColor(cv.resize(a, None, fx=sc, fy=sc, interpolation=cv.INTER_AREA), cv.COLOR_BGR2GRAY)
    gb = cv.cvtColor(cv.resize(b, None, fx=sc, fy=sc, interpolation=cv.INTER_AREA), cv.COLOR_BGR2GRAY)
    f = cv.calcOpticalFlowFarneback(ga, gb, None, .5, 5, 21, 4, 7, 1.5, 0)
    h, w = a.shape[:2]
    return cv.resize(f, (w, h), interpolation=cv.INTER_LINEAR) / sc


def smooth1d(x, sigma):
    k = int(3 * sigma); t = np.arange(-k, k + 1); w = np.exp(-t ** 2 / (2 * sigma ** 2)); w /= w.sum()
    return np.convolve(np.pad(x, k, mode='edge'), w, mode='valid')


def process(k, src):
    fr = read(src); n = len(fr); h, w = fr[0].shape[:2]
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    rx, ry = gx - CENTER[0] * w, gy - CENTER[1] * h
    r = np.hypot(rx, ry) + 1e-3; ux, uy = rx / r, ry / r
    side = (gx < SIDE * w) | (gx > (1 - SIDE) * w)
    fw, bw, v = [], [], []
    for i in range(n - 1):
        f = flow(fr[i], fr[i + 1]); fw.append(f); bw.append(flow(fr[i + 1], fr[i]))
        v.append(float(np.median((f[..., 0] * ux + f[..., 1] * uy)[side])))
    v = np.array(v)
    P = np.concatenate([[0], np.cumsum(v)])
    Q = np.linspace(0, 1, n) if LINEAR else np.maximum.accumulate(smooth1d(P, SIGMA))
    Q = P[0] + (Q - Q[0]) * FRAC * (P[-1] - P[0]) / max(Q[-1] - Q[0], 1e-6)   # 起點對齊原片；終點＝原片進度的 FRAC
    Pm = np.maximum.accumulate(P)
    expect = lambda q: float(np.interp(q, Pm + np.arange(n) * 1e-6, np.arange(n)))   # 這個進度大約落在原片第幾格

    def frame_at(i, f):
        f = np.float32(f)
        if f < 1e-3:
            return fr[i].astype(np.float32)
        if f > 1 - 1e-3:
            return fr[i + 1].astype(np.float32)
        F, B = fw[i], bw[i]
        a = cv.remap(fr[i], gx - f * F[..., 0], gy - f * F[..., 1], cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT)
        b = cv.remap(fr[i + 1], gx - (1 - f) * B[..., 0], gy - (1 - f) * B[..., 1], cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT)
        return (1 - f) * a.astype(np.float32) + f * b.astype(np.float32)

    dst = Path('shots') / k / 'clip_smooth.mp4'; tmp = Path('shots') / k / '_pr.mp4'
    enc = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', '24', '-i', '-',
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', '12', '-pix_fmt', 'yuv420p', str(tmp)], stdin=sp.PIPE)
    def locate(q, j):
        best = None
        for i in range(n - 1):
            lo, hi = sorted((P[i], P[i + 1]))
            if lo - 1e-6 <= q <= hi + 1e-6 and P[i + 1] > P[i]:          # 只用往前的那一步來插
                cand = (abs(i + .5 - expect(q)), i, (q - P[i]) / max(P[i + 1] - P[i], 1e-6))
                best = cand if best is None or cand < best else best
        if best is None:                                                 # 找不到（首尾）就用最接近進度的格
            i = int(np.argmin(np.abs(P - q))); best = (0, min(i, n - 2), 0.0 if i < n - 1 else 1.0)
        return best[1], best[2]

    picks = []
    for j in range(n):
        i, f = locate(Q[j], j); picks.append(i + f)
        if SHUTTER > 0 and 0 < j < n - 1:
            # 模擬快門：在目標進度前後各半個快門角的範圍取 5 個子位置平均，柔化柱子等重複結構的頻閃
            dq = (Q[j + 1] - Q[j - 1]) / 2
            subs = [locate(Q[j] + o * SHUTTER * dq, j) for o in np.linspace(-.5, .5, 5)]
            im = sum(frame_at(a, b) for a, b in subs) / len(subs)
        else:
            im = frame_at(i, f)
        enc.stdin.write(np.clip(im, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); assert enc.wait() == 0
    assert int(cv.VideoCapture(str(tmp)).get(cv.CAP_PROP_FRAME_COUNT)) == n
    tmp.replace(dst)
    picks = np.array(picks)
    print(f'{k}: {n} 格｜近景速度高頻起伏 {np.std(v - smooth1d(v, 4)):.2f}px｜往回格 {(v < 0).sum()}｜'
          f'取格位置 {picks.min():.1f}～{picks.max():.1f}，最大時間偏移 {np.abs(picks - np.arange(n)).max():.1f} 格 → {dst}', flush=True)


if __name__ == '__main__':
    process(sys.argv[1], sys.argv[2])
