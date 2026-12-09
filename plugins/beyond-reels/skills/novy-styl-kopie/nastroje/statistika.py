# Statistika stylu po snímcích pro celé video: střihy, typ záběru (A-roll, karta/plocha, černobílý B-roll),
# titulek v pásu (bílý/limetkový, výška písma, šířka), výměny titulků, limetka nad titulkem (poznámky), HUD nahoře.
# výstup JSON se seznamem snímků a souhrnem. použití: statistika.py video.mp4 vystup.json
import cv2, numpy as np, sys, json
cap = cv2.VideoCapture(sys.argv[1]); fps = cap.get(5); W = int(cap.get(3)); H = int(cap.get(4))
rows = []; prev = None; f = 0
while True:
    ok, im = cap.read()
    if not ok: break
    sm = cv2.resize(im, (108, int(108 * H / W)), interpolation=cv2.INTER_AREA).astype(int)
    b, g, r = sm[..., 0], sm[..., 1], sm[..., 2]
    sat = (np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b))
    plocha = float(((np.abs(sm - sm.reshape(-1, 3).mean(0)).max(2) < 10) & (sm.mean(2) < 40)).mean())
    gray = cv2.cvtColor(sm.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(int)
    rez = float(np.abs(gray - prev).mean()) if prev is not None else 0.0; prev = gray
    I = im.astype(int); B_, G_, R_ = I[..., 0], I[..., 1], I[..., 2]
    mx = np.maximum(np.maximum(R_, G_), B_); mn = np.minimum(np.minimum(R_, G_), B_)
    white = (mn > 200) & (mx - mn < 30)
    lime = (G_ > 180) & (R_ > 140) & (B_ < 110) & (G_ - B_ > 100)
    th = cv2.morphologyEx(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_RECT, (45, 45))) > 60
    row = dict(f=f, rez=round(rez, 2), plocha=round(plocha, 3), sat=round(float(sat.mean()), 1))
    for nm, m in (("w", white & th), ("l", lime)):
        m2 = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(m2)
        comps = [st[i] for i in range(1, n) if st[i, 4] > 30 and st[i, 3] < H * 0.2]
        if comps:
            # hlavní řádek = komponenty v pásu kolem mediánu y
            yb = max(comps, key=lambda c: c[4]); yb = yb[1] + yb[3]   # řádek podle největší komponenty
            line = [c for c in comps if abs(c[1] + c[3] - yb) < H * 0.03]
            x0 = min(c[0] for c in line); x1 = max(c[0] + c[2] for c in line); y0 = min(c[1] for c in line); y1 = max(c[1] + c[3] for c in line)
            row[nm] = dict(x0=int(x0), x1=int(x1), y0=int(y0), y1=int(y1), n=int(sum(c[4] for c in comps)), ncomp=len(comps))
    rows.append(row); f += 1
json.dump(dict(fps=fps, W=W, H=H, snimky=rows), open(sys.argv[2], "w"))
print(sys.argv[1], f, "snímků")
