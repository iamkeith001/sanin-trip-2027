"""修正 H3 片段「推鏡時縮放來回抽動」的顫動（本機，不花 Colab 單元）。

用法：python src/zoom_stabilize.py C [K ...]   → 輸出 shots/<鏡>/clip_smooth.mp4（取代 smooth_motion 的版本）
      環境變數 PASSES=2 會對結果再跑一輪（第二輪以第一輪輸出為輸入）。

城崎（C）實測：每格縮放 +2.3%、−1.3%、+1.9%、−1.4%… 交替，畫面一下往前一下往後。
smooth_motion.py 只修平移、而且用運動量大小調節奏，抓不到這種「往回縮」。
做法：
1. 相鄰兩格用密集光流取網格點，以 RANSAC 估計相似變換（縮放、旋轉、平移）。
2. 串接成每格相對第 0 格的累積變換，拆成 log 縮放、角度、平移四條軌跡。
3. 四條軌跡各自高斯平滑（保留往前推的整體趨勢，去掉逐格來回）。
4. 每格乘上「平滑軌跡 × 原軌跡的反矩陣」補回去，再依補償量自動放大，遮住邊緣。
"""
import sys, subprocess as sp
from pathlib import Path
import numpy as np, cv2 as cv

SIGMA = 6.0
cv.setNumThreads(8)


def read(fn):
    cap = cv.VideoCapture(str(fn)); out = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        out.append(f)
    return out


def smooth1d(x, sigma):
    k = int(3 * sigma); t = np.arange(-k, k + 1); w = np.exp(-t ** 2 / (2 * sigma ** 2)); w /= w.sum()
    return np.convolve(np.pad(x, k, mode='edge'), w, mode='valid')


def sim(s, a, tx, ty):
    c, d = s * np.cos(a), s * np.sin(a)
    return np.array([[c, -d, tx], [d, c, ty], [0, 0, 1]])


def pair_transforms(fr, sc=0.5):
    h, w = fr[0].shape[:2]
    gs = [cv.cvtColor(cv.resize(f, None, fx=sc, fy=sc, interpolation=cv.INTER_AREA), cv.COLOR_BGR2GRAY) for f in fr]
    hh, ww = gs[0].shape
    ys, xs = np.mgrid[6:hh:12, 6:ww:12]
    pts = np.stack([xs.ravel(), ys.ravel()], 1).astype(np.float32)
    out = []
    for a, b in zip(gs, gs[1:]):
        fl = cv.calcOpticalFlowFarneback(a, b, None, .5, 5, 21, 4, 7, 1.5, 0)
        d = fl[pts[:, 1].astype(int), pts[:, 0].astype(int)]
        m, _ = cv.estimateAffinePartial2D(pts, pts + d, method=cv.RANSAC, ransacReprojThreshold=1.0, maxIters=4000)
        m = np.vstack([m, [0, 0, 1]])
        S = np.diag([sc, sc, 1.]); out.append(np.linalg.inv(S) @ m @ S)   # 換回全解析度座標
    return out


def params(M):
    s = np.hypot(M[0, 0], M[1, 0]); a = np.arctan2(M[1, 0], M[0, 0])
    return np.log(s), a, M[0, 2], M[1, 2]


def process(k, src=None):
    fr = read(src or Path('shots') / k / 'clip.mp4'); n = len(fr); h, w = fr[0].shape[:2]
    pm = pair_transforms(fr)
    cum = [np.eye(3)]
    for m in pm:
        cum.append(m @ cum[-1])                       # 第 0 格座標 → 第 i 格座標
    P = np.array([params(c) for c in cum])            # log s, a, tx, ty
    Ps = np.stack([smooth1d(P[:, j], SIGMA) for j in range(4)], 1)
    corr = [sim(np.exp(ls), a, tx, ty) @ np.linalg.inv(c) for (ls, a, tx, ty), c in zip(Ps, cum)]
    # 算出能遮住所有邊緣的放大倍率：補償後四角都要落在畫面外
    corners = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], float).T
    need = 1.0
    for H in corr:
        inv = np.linalg.inv(H)
        for z in np.arange(1.0, 1.15, .002):
            Z = np.array([[z, 0, (1 - z) * w / 2], [0, z, (1 - z) * h / 2], [0, 0, 1]])
            q = inv @ np.linalg.inv(Z) @ corners           # 輸出四角回推到原片座標
            q = q[:2] / q[2]
            if (q[0] >= 0).all() and (q[0] <= w).all() and (q[1] >= 0).all() and (q[1] <= h).all():
                need = max(need, z); break
        else:
            need = 1.15
    zoom = min(need + .004, 1.15)
    Z = np.array([[zoom, 0, (1 - zoom) * w / 2], [0, zoom, (1 - zoom) * h / 2], [0, 0, 1]])
    dst = Path('shots') / k / 'clip_smooth.mp4'
    enc = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', '24', '-i', '-',
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', '12', '-pix_fmt', 'yuv420p', str(dst)], stdin=sp.PIPE)
    for f, H in zip(fr, corr):
        M = (Z @ H)[:2]
        enc.stdin.write(cv.warpAffine(f, M, (w, h), flags=cv.INTER_LANCZOS4, borderMode=cv.BORDER_REFLECT).tobytes())
    enc.stdin.close(); assert enc.wait() == 0
    assert int(cv.VideoCapture(str(dst)).get(cv.CAP_PROP_FRAME_COUNT)) == n
    dz = np.diff(P[:, 0]); dzs = np.diff(Ps[:, 0])
    print(f'{k}: {n} 格｜逐格縮放起伏 原 {np.std(dz - smooth1d(dz, 4)) * 100:.2f}% → 平滑軌跡 {np.std(dzs - smooth1d(dzs, 4)) * 100:.3f}%｜放大 {zoom:.3f} → {dst}', flush=True)


if __name__ == '__main__':
    import os, shutil
    for k in sys.argv[1:]:
        process(k)
        for _ in range(int(os.environ.get('PASSES', '1')) - 1):
            tmp = Path('shots') / k / '_pass.mp4'
            shutil.move(Path('shots') / k / 'clip_smooth.mp4', tmp)
            process(k, tmp); tmp.unlink()
