"""Změří poskakování a blikání při zoomu 1 -> 1.15 (quad inOut, 3 s, 30 fps) kolem středu 540,540.
Každý prvek má známou očekávanou dráhu: x(t) = 540 + (x0 - 540) * s(t). Měří se odchylka skutečné polohy od ní.
Výstup na prvek: rms = průměrná odchylka (px), skok = největší změna odchylky mezi sousedními snímky (px) = viditelné cuknutí,
ink = blikání množství inkoustu proti očekávanému s^2 (% směrodatná odchylka)."""
import sys, glob, numpy as np
from PIL import Image
OUT = False
def s_at(i, n=90, Z=1.15):
    t = i / 30 / 3.0; t = min(max(t, 0), 1)
    p = 2*t*t if t < .5 else 1 - 2*(1-t)**2
    return Z - (Z - 1) * p if OUT else 1 + (Z - 1) * p
def frames(d):
    for f in sorted(glob.glob(d + "/frame_*.png")):
        im = Image.open(f).convert("RGBA"); bg = Image.new("RGBA", im.size, (244, 242, 238, 255))
        im = Image.alpha_composite(bg, im).convert("L")   # png-sequence má průhledné pozadí, složit na papír
        if im.size[0] != 1080: im = im.resize((1080, 1080), Image.BOX)
        yield np.asarray(im, dtype=np.float64)
M = lambda a, s: 540 + (a - 540) * s
def mer(d):
    R = {k: [] for k in ("slovo", "titulek", "cara", "foto_hrana")}
    for i, L in enumerate(frames(d)):
        s = s_at(i)   # snímek i ukazuje čas i/30
        yy, xx = np.mgrid[0:1080, 0:1080]
        # obří slovo: tmavé na papíře nad čárou
        top = int(M(320, s)) - 12; w = np.clip((242 - L[:top]) / 242, 0, 1); w[w < .03] = 0
        R["slovo"].append((w.sum(), (w * xx[:top]).sum() / w.sum(), (w * yy[:top]).sum() / w.sum()))
        # titulek: světlé na černém pásu
        x0, x1, y0, y1 = int(M(140, s)) + 8, int(M(940, s)) - 8, int(M(830, s)) + 8, int(M(970, s)) - 8
        w = np.clip((L[y0:y1, x0:x1] - 30) / 225, 0, 1); w[w < .05] = 0
        R["titulek"].append((w.sum(), (w * xx[y0:y1, x0:x1]).sum() / w.sum(), (w * yy[y0:y1, x0:x1]).sum() / w.sum()))
        # tenká čára 2 px: poloha y a tloušťka
        cy = M(321, s); a, b = int(cy) - 8, int(cy) + 9; xa, xb = int(M(200, s)), int(M(880, s))
        w = np.clip((242 - L[a:b, xa:xb]) / 242, 0, 1)
        R["cara"].append((w.sum() / (xb - xa), xb and (w.sum(axis=1) * np.arange(a, b)).sum() / w.sum(), (w.sum(axis=1) * np.arange(a, b)).sum() / w.sum()))
        # levá hrana fotky: sloupcový profil v řádcích uprostřed fotky, poloha přechodu na polovině
        r0, r1 = int(M(500, s)), int(M(700, s)); ex = M(140, s); c0, c1 = int(ex) - 10, int(ex) + 11
        prof = L[r0:r1, c0:c1].mean(0); pap, fot = prof[:4].mean(), prof[-4:].mean(); h = (pap + fot) / 2
        k = np.where(np.diff(np.sign(prof - h)) != 0)[0]; k = k[0] if len(k) else 0
        x = c0 + k + (h - prof[k]) / (prof[k + 1] - prof[k] + 1e-9) + 0.5
        R["foto_hrana"].append((1, x, 0))
    out = {}
    for k, v in R.items():
        v = np.array(v); n = len(v); S = np.array([s_at(i) for i in range(n)])
        if k == "foto_hrana":
            res = v[:, 1] - M(v[0, 1], S) if False else v[:, 1] - (540 + (v[0, 1] - 540) * S / S[0]); ink = None
        elif k == "cara":
            res = v[:, 2] - (540 + (v[0, 2] - 540) * S / S[0]); ink = v[:, 0] / (v[0, 0] * S / S[0])
        else:
            rx = v[:, 1] - (540 + (v[0, 1] - 540) * S / S[0]); ry = v[:, 2] - (540 + (v[0, 2] - 540) * S / S[0])
            res = np.hypot(rx, ry) * np.sign(rx + ry); ink = v[:, 0] / (v[0, 0] * (S / S[0])**2)
        out[k] = (np.sqrt((res**2).mean()), np.abs(np.diff(res)).max(), None if ink is None else 100 * ink.std() / ink.mean())
    return out
print(f"{'varianta':8} " + "  ".join(f"{k:>24}" for k in ("slovo rms/skok/ink%", "titulek rms/skok/ink%", "cara rms/skok/tl%", "foto rms/skok")))
for d in sys.argv[1:]:
    OUT = d.rstrip("/").endswith("out")
    o = mer(d); name = d.rstrip("/").split("/")[-1]
    cell = lambda t: f"{t[0]:6.3f} {t[1]:6.3f} " + (f"{t[2]:6.2f}" if t[2] is not None else "      ")
    print(f"{name:8} " + "  ".join(f"{cell(o[k]):>24}" for k in ("slovo", "titulek", "cara", "foto_hrana")))
