"""壓低 H3 片段「局部抖動」：近景建築等物體逐格位置不一致（本機，不花 Colab 單元）。

用法：python src/temporal_smooth.py C   → 讀 shots/C/clip_smooth.mp4（若無則 clip.mp4），覆寫 shots/C/clip_smooth.mp4
參數（環境變數）：RADIUS=2（前後各取幾格）、FLOW_BLUR=31（光流平滑核，像素，越大越只跟隨大範圍運動）

城崎（C）實測：全畫面運鏡已平順，但兩側近景建築每格局部跳動 11–21 px（中央 3 px，穩定鏡頭約 0.2 px）。
做法：對每一格，把前後 RADIUS 格用「高度平滑過的光流」對齊到當格，再加權平均。
平滑光流只跟得上平順的運動、跟不上逐格亂跳，所以平均後高頻跳動被抵消；
快速移動的兩側會變成類似動態模糊，中央穩定區域幾乎不受影響。
"""
import os, sys, subprocess as sp
from pathlib import Path
import numpy as np, cv2 as cv

cv.setNumThreads(8)
RADIUS = int(os.environ.get('RADIUS', '2'))
FLOW_BLUR = int(os.environ.get('FLOW_BLUR', '31'))


def read(fn):
    cap = cv.VideoCapture(str(fn)); out = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        out.append(f)
    return out


def smooth_flow(a, b, sc=0.5):
    """a 的每個像素在 b 中的位置（全解析度），已做大範圍平滑。"""
    ga = cv.cvtColor(cv.resize(a, None, fx=sc, fy=sc, interpolation=cv.INTER_AREA), cv.COLOR_BGR2GRAY)
    gb = cv.cvtColor(cv.resize(b, None, fx=sc, fy=sc, interpolation=cv.INTER_AREA), cv.COLOR_BGR2GRAY)
    f = cv.calcOpticalFlowFarneback(ga, gb, None, .5, 5, 31, 4, 7, 1.5, 0)
    k = FLOW_BLUR | 1
    f = cv.GaussianBlur(f, (k, k), 0)
    h, w = a.shape[:2]
    return cv.resize(f, (w, h), interpolation=cv.INTER_LINEAR) / sc


def process(k):
    s = Path('shots') / k / 'clip_smooth.mp4'
    src = s if s.exists() else Path('shots') / k / 'clip.mp4'
    fr = read(src); n = len(fr); h, w = fr[0].shape[:2]
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    wts = {d: np.exp(-d * d / (2 * (RADIUS / 1.5) ** 2)) for d in range(-RADIUS, RADIUS + 1)}
    out = []
    for t in range(n):
        acc = fr[t].astype(np.float32) * wts[0]; wsum = np.full((h, w, 1), wts[0], np.float32)
        for d in range(-RADIUS, RADIUS + 1):
            u = t + d
            if d == 0 or not 0 <= u < n:
                continue
            fl = smooth_flow(fr[t], fr[u])               # t 的像素在 u 中的位置
            warped = cv.remap(fr[u], gx + fl[..., 0], gy + fl[..., 1], cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT)
            # 對齊後差異太大（遮擋、重影）的地方降低權重
            diff = np.abs(warped.astype(np.float32) - fr[t].astype(np.float32)).mean(2, keepdims=True)
            m = wts[d] * np.exp(-(diff / 28.0) ** 2)
            acc += warped.astype(np.float32) * m; wsum += m
        out.append(np.clip(acc / wsum, 0, 255).astype(np.uint8))
        if t % 40 == 0:
            print(f'  {k} {t}/{n}', flush=True)
    tmp = Path('shots') / k / '_ts.mp4'
    enc = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', '24', '-i', '-',
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', '12', '-pix_fmt', 'yuv420p', str(tmp)], stdin=sp.PIPE)
    for f in out:
        enc.stdin.write(f.tobytes())
    enc.stdin.close(); assert enc.wait() == 0
    assert int(cv.VideoCapture(str(tmp)).get(cv.CAP_PROP_FRAME_COUNT)) == n
    tmp.replace(s)
    print(f'{k}: {n} 格｜來源 {src.name}｜前後各 {RADIUS} 格｜光流平滑 {FLOW_BLUR}px → {s}', flush=True)


if __name__ == '__main__':
    for k in sys.argv[1:]:
        process(k)
