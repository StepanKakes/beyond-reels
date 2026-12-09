# CRT okno stylu noske4: B-roll promítnutý na zakřivenou obrazovku v perspektivě, na tmavé ploše.
# Model: plocha 16:9 ohnutá do válce (oblouk A rad, okraje blíž k divákovi), natočení yaw/pitch/roll,
# perspektiva p, střed (cx, cy), měřítko S px na šířku. Okraje měkké (pero), hloubka = rozostření, vinětace.
#
#   fit:    n4_okno.py fit plate.mp4 f0 f1 vystup.json        (obrys okna z maxima jasu přes snímky klipu)
#   rozbal: n4_okno.py rozbal orig.mp4 params.json f0 f1 media.mp4   (z originálu rovný klip, jen pro srovnání kopie)
#   render: n4_okno.py render klip.mp4 params.json vystup.mp4 [--sirka 1080 --vyska 1920 --fps 25 --push 0.0005 --od 0 --delka 4.6 --pozadi 0f120f]
import sys, json, subprocess, numpy as np, cv2
from scipy.optimize import least_squares
ASP = 9 / 16

def proj(p, u, v):
    cx, cy, S, A, yaw, pitch, roll, pp = p
    th = (u - 0.5) * A
    if abs(A) < 1e-4: X, Z = u - 0.5, 0 * u
    else: R = 1 / A; X, Z = R * np.sin(th), -R * (1 - np.cos(th))
    Y = (v - 0.5) * ASP
    cy_, sy = np.cos(yaw), np.sin(yaw); cp, sp = np.cos(pitch), np.sin(pitch); cr, sr = np.cos(roll), np.sin(roll)
    X1, Z1 = cy_ * X + sy * Z, -sy * X + cy_ * Z
    Y2, Z2 = cp * Y - sp * Z1, sp * Y + cp * Z1
    X3, Y3 = cr * X1 - sr * Y2, sr * X1 + cr * Y2
    d = 1 + pp * Z2
    return cx + S * X3 / d, cy + S * Y3 / d, Z2

def obrys(M, prah=30):
    pts = []
    H, W = M.shape
    ys, xs = np.nonzero(M > prah)
    sel = (ys > 450) & (ys < 1450); ys, xs = ys[sel], xs[sel]
    x0, x1 = xs.min(), xs.max(); y0, y1 = ys.min(), ys.max()
    for x in range(x0 + 15, x1 - 15, 20):
        c = np.nonzero(M[450:1450, x] > prah)[0] + 450
        if len(c) > 50: pts += [("t", x, c.min()), ("b", x, c.max())]
    for y in range(y0 + 30, y1 - 30, 20):
        r = np.nonzero(M[y] > prah)[0]
        if len(r) > 50: pts += [("l", r.min(), y), ("r", r.max(), y)]
    return pts

def okraje(p, n=200):
    u = np.linspace(0, 1, n)
    return {"t": proj(p, u, 0 * u)[:2], "b": proj(p, u, 0 * u + 1)[:2], "l": proj(p, 0 * u, u)[:2], "r": proj(p, 0 * u + 1, u)[:2]}

def fit(plate, f0, f1, out):
    cap = cv2.VideoCapture(plate); cap.set(1, f0); M = None
    for f in range(f0, f1 + 1):
        ok, im = cap.read()
        if not ok: break
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); M = g if M is None else np.maximum(M, g)
    pts = obrys(M)
    def res(p):
        e = okraje(p); r = []
        for k, x, y in pts:
            ex, ey = e[k]; r.append(np.min(np.hypot(ex - x, ey - y)))
        return r
    xs = [x for k, x, y in pts]; ys = [y for k, x, y in pts]
    p0 = [np.mean(xs), np.mean(ys), max(xs) - min(xs), 0.8, 0.2, 0.05, 0.0, 0.5]
    best = None
    for A0 in (-0.6, 0.05, 0.3, 0.9, 1.5):
      for yaw0 in (-0.5, -0.2, 0.2, 0.5):
        for pitch0 in (-0.15, 0.15):
            p0[3], p0[4], p0[5] = A0, yaw0, pitch0
            L = least_squares(res, p0, loss="soft_l1", f_scale=6, bounds=([0, 0, 200, -3.0, -1.2, -0.6, -0.5, 0], [1080, 1920, 3000, 3.0, 1.2, 0.6, 0.5, 3]))
            if best is None or L.cost < best.cost: best = L
    p = best.x; r = np.array(res(p))
    o = dict(cx=p[0], cy=p[1], S=p[2], A=p[3], yaw=p[4], pitch=p[5], roll=p[6], persp=p[7], rms_px=float(np.sqrt(np.mean(r ** 2))), med_px=float(np.median(r)), body=len(pts), f0=f0, f1=f1)
    json.dump(o, open(out, "w"), indent=1); print(json.dumps(o))
    cv2.imwrite(out.replace(".json", "_obrys.png"), M)

def pole(o, W, H, sw, sh, k=1.0):
    """inverzní mapa: pro každý pixel výstupu souřadnice ve zdrojovém klipu (sw x sh), a hloubka a maska"""
    p = [o["cx"], o["cy"], o["S"] * k, o["A"], o["yaw"], o["pitch"], o["roll"], o["persp"]]
    n = 160; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, int(n * ASP) + 1))
    X, Y, Z = proj(p, u, v)
    from scipy.interpolate import griddata
    x0, x1 = int(max(0, X.min() - 4)), int(min(W, X.max() + 5)); y0, y1 = int(max(0, Y.min() - 4)), int(min(H, Y.max() + 5))
    gx, gy = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
    pts = np.c_[X.ravel(), Y.ravel()]
    U = griddata(pts, u.ravel(), (gx, gy), method="linear"); V = griddata(pts, v.ravel(), (gx, gy), method="linear"); ZZ = griddata(pts, Z.ravel(), (gx, gy), method="linear")
    mx = np.full((H, W), -1, np.float32); my = np.full((H, W), -1, np.float32); zz = np.zeros((H, W), np.float32)
    mx[y0:y1, x0:x1] = np.nan_to_num(U * (sw - 1), nan=-1); my[y0:y1, x0:x1] = np.nan_to_num(V * (sh - 1), nan=-1); zz[y0:y1, x0:x1] = np.nan_to_num(ZZ, nan=0)
    return mx, my, zz

def rozbal(orig, params, f0, f1, out, sw=1280, sh=720):
    o = json.load(open(params)); cap = cv2.VideoCapture(orig); cap.set(1, f0); fps = cap.get(5)
    push = o.get("push", 0.0)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{sw}x{sh}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    u, v = np.meshgrid(np.linspace(0, 1, sw), np.linspace(0, 1, sh))
    for f in range(f0, f1 + 1):
        ok, im = cap.read()
        if not ok: break
        k = 1 + push * (f - o["f0"])
        p = [o["cx"], o["cy"], o["S"] * k, o["A"], o["yaw"], o["pitch"], o["roll"], o["persp"]]
        X, Y, _ = proj(p, u, v)
        enc.stdin.write(cv2.remap(im, X.astype(np.float32), Y.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).tobytes())
    enc.stdin.close(); enc.wait()

def render(klip, params, out, W=1080, H=1920, fps=25, od=0.0, delka=None, pozadi=(15, 18, 15)):
    o = json.load(open(params)); cap = cv2.VideoCapture(klip); cap.set(cv2.CAP_PROP_POS_MSEC, od * 1000)
    sw, sh = int(cap.get(3)), int(cap.get(4)); n = int(round((delka or 1e9) * fps)) if delka else int(cap.get(7))
    ef = dict(pero=6.0, blur=7.0, ostra_z=0.0, z_rozsah=0.25, vinet=0.45, kontrast=1.0, jas=1.0, bw=1)
    ef.update(o.get("efekty", {}))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    bg = np.zeros((H, W, 3), np.float32); bg[:] = pozadi[::-1]
    cache = {}
    for i in range(n):
        ok, im = cap.read()
        if not ok: break
        k = round(1 + o.get("push", 0.0) * i, 4)
        if k not in cache:
            cache.clear(); mx, my, zz = pole(o, W, H, sw, sh, k)
            m = ((mx >= 0) & (my >= 0)).astype(np.float32)
            # měkký okraj: vzdálenost od hrany okna
            dist = cv2.distanceTransform((m > 0).astype(np.uint8), cv2.DIST_L2, 5)
            alpha = np.clip(dist / max(ef["pero"], 0.1), 0, 1)
            # vinětace: podle normalizované vzdálenosti od středu klipu (u, v)
            uu = mx / (sw - 1) - 0.5; vv = my / (sh - 1) - 0.5
            vin = 1 - ef["vinet"] * np.clip((uu * 2) ** 4 + (vv * 2) ** 4, 0, 1)
            wbl = np.clip(np.abs(zz - ef["ostra_z"]) / ef["z_rozsah"], 0, 1)
            cache[k] = (mx, my, alpha[..., None], vin[..., None], wbl[..., None])
        mx, my, alpha, vin, wbl = cache[k]
        if ef["bw"]: im = cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        im = np.clip((im.astype(np.float32) - 128) * ef["kontrast"] + 128 * ef["jas"], 0, 255)
        w = cv2.remap(im, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if ef["blur"] > 0: w = w * (1 - wbl) + cv2.GaussianBlur(w, (0, 0), ef["blur"]) * wbl
        w = w * vin
        fr = bg * (1 - alpha) + w * alpha
        enc.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "fit": fit(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
    elif c == "rozbal": rozbal(sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6])
    elif c == "render":
        a = sys.argv; kw = {}
        for i, x in enumerate(a):
            if x == "--sirka": kw["W"] = int(a[i + 1])
            if x == "--vyska": kw["H"] = int(a[i + 1])
            if x == "--fps": kw["fps"] = float(a[i + 1])
            if x == "--od": kw["od"] = float(a[i + 1])
            if x == "--delka": kw["delka"] = float(a[i + 1])
            if x == "--pozadi": h = a[i + 1]; kw["pozadi"] = tuple(int(h[j:j + 2], 16) for j in (0, 2, 4))
        render(a[2], a[3], a[4], **kw)
