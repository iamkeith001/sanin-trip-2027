"""量測並減少 H3 片段的鏡頭抖動（本機，不花 Colab 單元）。

用法：
  python src/stabilize.py measure            # 量每鏡在時間軸用到的那段抖動
  python src/stabilize.py fix A G K ...      # 輸出 shots/<鏡>/clip_stab.mp4（格數、fps 與原片相同）

做法：逐格追蹤特徵點，估計相似變換（平移、旋轉、縮放），
累積成鏡頭軌跡，再用高斯平滑保留原本的運鏡、去掉高頻抖動；
補償後統一放大一點點，遮住邊緣。只處理全畫面的剛性抖動，畫面內部的局部變形救不了。
"""
import json, sys, subprocess as sp
from pathlib import Path
import numpy as np, cv2 as cv

F = 24
edl = json.load(open('src/timeline.json'))


def used_ranges():
    r = {}
    for (k, a, s), (_, b, _) in zip(edl, edl[1:]):
        n = round((b - a) * F)
        r.setdefault(k, []).append((s, s + n))
    return r


def read(fn):
    cap = cv.VideoCapture(str(fn)); out = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        out.append(f)
    return out


def trajectory(frames):
    """回傳每格相對前一格的 (dx, dy, da, ds) 與累積軌跡。"""
    sc = 640 / frames[0].shape[1]
    prev = cv.cvtColor(cv.resize(frames[0], None, fx=sc, fy=sc), cv.COLOR_BGR2GRAY)
    d = [(0., 0., 0., 0.)]
    for f in frames[1:]:
        g = cv.cvtColor(cv.resize(f, None, fx=sc, fy=sc), cv.COLOR_BGR2GRAY)
        p0 = cv.goodFeaturesToTrack(prev, 400, 0.01, 8, blockSize=7)
        m = None
        if p0 is not None and len(p0) >= 12:
            p1, st, _ = cv.calcOpticalFlowPyrLK(prev, g, p0, None, winSize=(21, 21), maxLevel=3)
            ok = st.ravel() == 1
            if ok.sum() >= 12:
                m, _ = cv.estimateAffinePartial2D(p0[ok], p1[ok], method=cv.RANSAC, ransacReprojThreshold=2.0)
        if m is None:
            d.append(d[-1]); prev = g; continue
        dx, dy = m[0, 2] / sc, m[1, 2] / sc
        da = np.arctan2(m[1, 0], m[0, 0]); ds = np.log(np.hypot(m[0, 0], m[1, 0]))
        d.append((dx, dy, da, ds)); prev = g
    d = np.array(d)
    return d, np.cumsum(d, axis=0)


def smooth(t, sigma):
    k = int(3 * sigma); x = np.arange(-k, k + 1); w = np.exp(-x ** 2 / (2 * sigma ** 2)); w /= w.sum()
    p = np.pad(t, ((k, k), (0, 0)), mode='edge')
    return np.stack([np.convolve(p[:, j], w, mode='valid') for j in range(t.shape[1])], 1)


def jitter(traj, sigma=6):
    r = traj - smooth(traj, sigma)
    px = np.hypot(r[:, 0], r[:, 1])
    rot = np.degrees(r[:, 2])
    return float(np.sqrt((px ** 2).mean())), float(np.abs(rot).max()), float(px.max())


def measure(name='clip.mp4'):
    print(name, '｜鏡  使用格        抖動RMS(px)  最大(px)  旋轉最大(度)')
    for k, rr in sorted(used_ranges().items()):
        fn = Path('shots') / k / name
        if not fn.exists():
            continue
        fr = read(fn)
        lo = min(a for a, _ in rr); hi = max(b for _, b in rr)
        _, tr = trajectory(fr[lo:hi])
        rms, rot, mx = jitter(tr)
        print(f'{k}   {lo:3d}–{hi:3d}      {rms:7.2f}     {mx:6.2f}    {rot:6.3f}')


def fix(k, sigma=8, margin=1.04):
    src = Path('shots') / k / 'clip.mp4'
    fr = read(src); h, w = fr[0].shape[:2]
    _, tr = trajectory(fr)
    corr = smooth(tr, sigma) - tr               # 讓軌跡貼回平滑曲線所需的修正
    dst = Path('shots') / k / 'clip_stab.mp4'
    enc = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', '24', '-i', '-',
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', '12', '-pix_fmt', 'yuv420p', str(dst)], stdin=sp.PIPE)
    cx, cy = w / 2, h / 2
    for f, (dx, dy, da, ds) in zip(fr, corr):
        s = margin * np.exp(ds)
        m = cv.getRotationMatrix2D((cx, cy), np.degrees(da), s)
        m[0, 2] += dx; m[1, 2] += dy
        enc.stdin.write(cv.warpAffine(f, m, (w, h), flags=cv.INTER_LANCZOS4, borderMode=cv.BORDER_REFLECT).tobytes())
    enc.stdin.close(); assert enc.wait() == 0
    assert int(cv.VideoCapture(str(dst)).get(cv.CAP_PROP_FRAME_COUNT)) == len(fr)
    print(k, '→', dst, len(fr), '格；放大', margin)


if __name__ == '__main__':
    if sys.argv[1] == 'measure':
        measure(*sys.argv[2:3])
    elif sys.argv[1] == 'fix':
        for k in sys.argv[2:]:
            fix(k)
