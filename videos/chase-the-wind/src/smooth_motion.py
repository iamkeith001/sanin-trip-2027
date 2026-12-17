"""把 H3 片段的運動節奏調勻，減少頓挫（judder）和快速運鏡的頻閃（本機，不花 Colab 單元）。

用法：python src/smooth_motion.py A B C ...   → 輸出 shots/<鏡>/clip_smooth.mp4（格數、fps 不變）

問題：H3 生成的片段每格前進量忽大忽小（例 I 鏡垂直位移 −3.1、−1.3、−3.1、−1.7…，
部分鏡頭還有每 4 格一次的週期），看起來像在抖。穩定化（剛性補償）處理不了。
做法：
1. 相鄰兩格用光流算出每格的運動量，累積成「運動進度」曲線。
2. 把進度曲線平滑後，重新均分給每個輸出格；首尾格固定不動。
3. 每個輸出格落在兩個原始格之間的小數位置，用雙向光流插出畫面。
4. 另外用密集光流的中位數估計每格的整體平移，累積成軌跡後平滑，修掉高頻的來回晃動（防抖）。
5. 運動快的鏡頭（每格中位位移超過 BLUR_PX）再做約 110° 快門模擬：同一格取前後 ±0.15 格平均，柔化頻閃。
"""
import sys, subprocess as sp
from pathlib import Path
import numpy as np, cv2 as cv

cv.setNumThreads(8)
SIGMA = 3.0       # 進度曲線平滑程度（格）
SHAKE_SIGMA = 5.0 # 平移軌跡平滑程度（格）：去掉比這更快的來回晃動，保留運鏡
ZOOM = 1.02       # 最小放大倍率；實際依補償量自動加大，遮住邊緣
BLUR_PX = 6.0     # 每格中位位移（1344 寬像素）超過這個值才加快門模糊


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
    f = cv.calcOpticalFlowFarneback(ga, gb, None, .5, 5, 25, 4, 7, 1.5, 0)
    h, w = a.shape[:2]
    return cv.resize(f, (w, h), interpolation=cv.INTER_LINEAR) / sc


def smooth1d(x, sigma):
    k = int(3 * sigma); t = np.arange(-k, k + 1); w = np.exp(-t ** 2 / (2 * sigma ** 2)); w /= w.sum()
    return np.convolve(np.pad(x, k, mode='edge'), w, mode='valid')


def process(k):
    src = Path('shots') / k / 'clip.mp4'
    fr = read(src); n = len(fr); h, w = fr[0].shape[:2]
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    fw = [flow(fr[i], fr[i + 1]) for i in range(n - 1)]          # i → i+1
    bw = [flow(fr[i + 1], fr[i]) for i in range(n - 1)]          # i+1 → i
    step = np.array([float(np.median(np.hypot(f[..., 0], f[..., 1]))) for f in fw])
    step = np.maximum(step, 1e-3)
    tr = np.concatenate([[[0, 0]], np.cumsum([np.median(f.reshape(-1, 2), 0) for f in fw], 0)])
    corr = np.stack([smooth1d(tr[:, c], SHAKE_SIGMA) for c in range(2)], 1) - tr   # 每個原始格要補的平移
    prog = np.concatenate([[0], np.cumsum(step)])                # 原始各格的運動進度
    # 平滑後的進度：維持首尾，對每格進度做平滑，再保持單調
    target = smooth1d(prog, SIGMA)
    target = (target - target[0]) / (target[-1] - target[0]) * prog[-1]
    target = np.maximum.accumulate(target)

    def src_pos(p):  # 進度 → 原始小數格位置
        return float(np.interp(p, prog, np.arange(n)))

    def frame_at(s):
        i = min(int(np.floor(s)), n - 2); f = s - i
        if f < 1e-3:
            return fr[i].astype(np.float32)
        if f > 1 - 1e-3:
            return fr[i + 1].astype(np.float32)
        F, B = fw[i], bw[i]
        a = cv.remap(fr[i], gx - f * F[..., 0], gy - f * F[..., 1], cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT)
        b = cv.remap(fr[i + 1], gx - (1 - f) * B[..., 0], gy - (1 - f) * B[..., 1], cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT)
        return (1 - f) * a.astype(np.float32) + f * b.astype(np.float32)

    # 放大倍率依實際補償量決定，確保補償後邊緣不會露出反射填補（至少 ZOOM，最多 1.10）
    zoom = min(1.10, max(ZOOM, 1 + 2 * np.abs(corr[:, 0]).max() / w + .004, 1 + 2 * np.abs(corr[:, 1]).max() / h + .004))
    blur = float(np.median(step)) > BLUR_PX
    dst = Path('shots') / k / 'clip_smooth.mp4'
    enc = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', '24', '-i', '-',
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', '12', '-pix_fmt', 'yuv420p', str(dst)], stdin=sp.PIPE)
    shifts = []
    for j in range(n):
        s = src_pos(target[j]); shifts.append(s - j)
        if blur and 0 < j < n - 1:
            im = sum(frame_at(min(max(src_pos(target[j] + d * (target[min(j + 1, n - 1)] - target[max(j - 1, 0)]) / 2), 0), n - 1))
                     for d in (-.15, 0, .15)) / 3
        else:
            im = frame_at(s)
        cx_, cy_ = (np.interp(s, np.arange(n), corr[:, c]) for c in range(2))
        m = np.array([[zoom, 0, (1 - zoom) * w / 2 + cx_], [0, zoom, (1 - zoom) * h / 2 + cy_]], np.float32)
        im = cv.warpAffine(np.clip(im, 0, 255).astype(np.uint8), m, (w, h), flags=cv.INTER_CUBIC, borderMode=cv.BORDER_REFLECT)
        enc.stdin.write(im.tobytes())
    enc.stdin.close(); assert enc.wait() == 0
    assert int(cv.VideoCapture(str(dst)).get(cv.CAP_PROP_FRAME_COUNT)) == n
    hp = step - smooth1d(step, 4)
    shake = np.hypot(corr[:, 0], corr[:, 1])
    print(f'{k}: {n} 格｜中位步長 {np.median(step):.1f}px｜頓挫比 {hp.std() / step.mean():.2f}｜'
          f'時間位移 {min(shifts):+.2f}～{max(shifts):+.2f} 格｜快門模糊 {"有" if blur else "無"}｜防抖補償 RMS {np.sqrt((shake ** 2).mean()):.1f}px 最大 {shake.max():.1f}px｜放大 {zoom:.3f} → {dst}', flush=True)


if __name__ == '__main__':
    for k in sys.argv[1:]:
        process(k)
