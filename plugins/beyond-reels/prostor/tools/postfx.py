"""Postprodukční efekty po renderu (jako adjustment vrstvy v AE): radiální blur, záře, fisheye, barva, blur, posun kanálů, vinětace

python nastroje/postfx.py render.mp4 fx/nazev.json vystup.mp4 [--od 10 --do 20] [--nahled 0.5]
Python z ~/Documents/GitHub/_tools/MatAnyone2/.venv (má cv2). Zvuk se kopíruje beze změny.

fx JSON: {"efekty": [ {"typ": "radial", "od": 0, "do": 0.8, "sila": 0.05, ...}, ... ]}
- časy v sekundách, efekt platí od <= t < do
- každý číselný parametr může být číslo nebo klíče [[t, hodnota], ...] (lineárně mezi nimi, mimo drží krajní)
  nebo {"k": [[t, v], ...], "ease": "out"} pro exponenciální dojezd mezi klíči
- "oblast": [x, y, w, h] omezí efekt na obdélník, "mekkost": px měkkého okraje oblasti (výchozí 40)
- efekty se aplikují v pořadí zápisu

Typy a parametry:
- radial    zoom blur ze středu: sila (rozdíl měřítka krajního vzorku, 0.04 = jemný, 0.15 = švih), cx, cy (0 až 1), vzorky (12),
            ostry (poloměr ostrého středu 0 až 1 poloviny úhlopříčky, 0 = celý obraz)
- zare      bloom: prah (0 až 255, nízký = vysedlá záře), polomer (px), sila (0 až 2), tep (barva záře jako [r,g,b] násobky)
- zvednuti  zvednuté černé a měkký kontrast: cerna (0 až 80), kontrast (1 = beze změny)
- fisheye   soudkové zkreslení: k (0.1 jemné, 0.35 silné), zoom (dorovnání okrajů, výchozí auto)
- barva     expozice (násobek), saturace (1 = beze změny), odstin (stupně), tint [r,g,b] (násobky), tintSila (0 až 1)
- blur      gauss: px
- kanaly    posun R doleva a B doprava: px (radiálně od středu, když radialne = 1)
- vinetace  sila (0 až 1), polomer (0 až 1.5)
- zablesk   barva [r,g,b], kryti (0 až 1), rezim "screen" nebo "normal"
- zrno      sila (0 až 30), seed
- pohyb     směrový motion blur: px (délka stopy), uhel (0 = vodorovně, 90 = svisle)
"""
import argparse, json, math, subprocess, sys
import numpy as np, cv2


def hodnota(p, t):
    if isinstance(p, (int, float)): return float(p)
    if isinstance(p, list) and p and isinstance(p[0], (int, float)) and len(p) == 3 and not isinstance(p[0], list): return p
    ease = None
    if isinstance(p, dict): ease = p.get("ease"); p = p["k"]
    if not isinstance(p, list) or not p or not isinstance(p[0], list): return p
    if t <= p[0][0]: return p[0][1]
    for (t0, v0), (t1, v1) in zip(p, p[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / max(1e-9, t1 - t0)
            if ease == "out": u = 1 - (1 - u) ** 3
            elif ease == "in": u = u ** 3
            elif ease == "inout": u = u * u * (3 - 2 * u)
            if isinstance(v0, list): return [a + (b - a) * u for a, b in zip(v0, v1)]
            return v0 + (v1 - v0) * u
    return p[-1][1]


def maska_oblasti(h, w, obl, mek):
    x, y, ww, hh = obl
    m = np.zeros((h, w), np.float32)
    cv2.rectangle(m, (int(x), int(y)), (int(x + ww), int(y + hh)), 1.0, -1)
    if mek > 0: m = cv2.GaussianBlur(m, (0, 0), mek / 2)
    return m[..., None]


_ms = {}
def _maska_stredu(w, h, px, py, ostry):
    key = (w, h, px, py, ostry)
    if key not in _ms:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.sqrt((xx - px) ** 2 + (yy - py) ** 2) / (0.5 * math.hypot(w, h))
        _ms[key] = np.clip((d - ostry) / max(0.05, 0.5 * ostry + 0.15), 0, 1)[..., None]
    return _ms[key]


def radial(img, sila, cx, cy, vzorky, ostry):
    if sila <= 0.0005: return img
    h, w = img.shape[:2]; px, py = cx * w, cy * h
    # rozmazání počítáme v polovičním rozlišení (je hladké), ostrý střed zůstává z plného
    mal = cv2.resize(img, (w // 2, h // 2), interpolation=cv2.INTER_AREA); mw, mh = w // 2, h // 2
    acc = mal.astype(np.float32); n = max(2, int(vzorky))
    for i in range(1, n):
        s = 1 + sila * i / (n - 1)
        M = np.float32([[s, 0, px / 2 - s * px / 2], [0, s, py / 2 - s * py / 2]])
        acc += cv2.warpAffine(mal, M, (mw, mh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    out = cv2.resize(acc / n, (w, h), interpolation=cv2.INTER_LINEAR)
    if ostry > 0:
        m = _maska_stredu(w, h, round(px), round(py), round(ostry, 3))
        out = img.astype(np.float32) * (1 - m) + out * m
    return out


def zare(img, prah, polomer, sila, tep):
    f = img.astype(np.float32)
    jas = f.max(axis=2, keepdims=True)
    k = np.clip((jas - prah) / max(1, 255 - prah), 0, 1)
    h, w = img.shape[:2]
    svetla = cv2.resize(f * k, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    b = cv2.GaussianBlur(svetla, (0, 0), max(0.5, polomer / 8)) + cv2.GaussianBlur(svetla, (0, 0), max(0.5, polomer / 4)) * 0.6
    b = cv2.resize(b, (w, h), interpolation=cv2.INTER_LINEAR)
    if tep is not None: b *= np.float32(tep)[::-1]  # BGR
    b *= sila
    return 255 - (255 - f) * (255 - np.clip(b, 0, 255)) / 255  # screen


_fish = {}
def fisheye(img, k, zoom):
    h, w = img.shape[:2]; kk = round(k, 3)
    if abs(kk) < 0.002: return img
    key = (w, h, kk, round(zoom or 0, 3))
    if key not in _fish:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        nx = (xx - w / 2) / (w / 2); ny = (yy - h / 2) / (w / 2)
        r2 = nx * nx + ny * ny
        z = zoom if zoom else 1 / (1 + kk * (1 + (h / w) ** 2))
        f = (1 + kk * r2) * z
        _fish[key] = ((nx * f) * (w / 2) + w / 2, (ny * f) * (w / 2) + h / 2)
    mx, my = _fish[key]
    return cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def barva(img, expozice, saturace, odstin, tint, tintSila):
    f = img.astype(np.float32) * expozice
    if saturace != 1 or odstin:
        hsv = cv2.cvtColor(np.clip(f, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[..., 0] = (hsv[..., 0] + odstin / 2) % 180
        hsv[..., 1] = np.clip(hsv[..., 1] * saturace, 0, 255)
        f = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    if tint is not None and tintSila > 0:
        f = f * (1 - tintSila) + f * np.float32(tint)[::-1] * tintSila
    return f


def kanaly(img, px, radialne):
    if px < 0.3: return img
    h, w = img.shape[:2]; b, g, r = cv2.split(img)
    if radialne:
        s = px / (w / 2)
        def sk(c, ss):
            M = np.float32([[1 + ss, 0, -ss * w / 2], [0, 1 + ss, -ss * h / 2]]); return cv2.warpAffine(c, M, (w, h), borderMode=cv2.BORDER_REFLECT)
        return cv2.merge([sk(b, -s), g, sk(r, s)])
    M1 = np.float32([[1, 0, -px], [0, 1, 0]]); M2 = np.float32([[1, 0, px], [0, 1, 0]])
    return cv2.merge([cv2.warpAffine(b, M2, (w, h), borderMode=cv2.BORDER_REFLECT), g, cv2.warpAffine(r, M1, (w, h), borderMode=cv2.BORDER_REFLECT)])


_vin = {}
def vinetace(img, sila, polomer):
    h, w = img.shape[:2]; key = (w, h, round(polomer, 2))
    if key not in _vin:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / polomer
        _vin[key] = np.clip(d, 0, 1.6)[..., None] ** 2
    return img.astype(np.float32) * (1 - sila * np.clip(_vin[key], 0, 1))


def aplikuj(img, e, t, fi):
    P = lambda k, d=None: hodnota(e.get(k, d), t) if e.get(k, d) is not None else None
    typ = e["typ"]
    if typ == "radial": return radial(img, P("sila", 0.05), P("cx", 0.5), P("cy", 0.5), P("vzorky", 12), P("ostry", 0))
    if typ == "zare": return zare(img, P("prah", 170), P("polomer", 24), P("sila", 0.8), e.get("tep"))
    if typ == "zvednuti":
        c, k = P("cerna", 20), P("kontrast", 1)
        f = (img.astype(np.float32) - 128) * k + 128
        return c + f * (255 - c) / 255
    if typ == "fisheye": return fisheye(img, P("k", 0.15), P("zoom", None))
    if typ == "barva": return barva(img, P("expozice", 1), P("saturace", 1), P("odstin", 0), hodnota(e.get("tint"), t), P("tintSila", 0))
    if typ == "blur":
        px = P("px", 4)
        return cv2.GaussianBlur(img, (0, 0), px / 2) if px > 0.2 else img
    if typ == "pohyb":
        px, uhel = P("px", 20), P("uhel", 0)
        if px < 1: return img
        n = int(px) | 1; k = np.zeros((n, n), np.float32); c = n // 2
        dx, dy = math.cos(math.radians(uhel)), math.sin(math.radians(uhel))
        for i in range(n):
            x, y = int(round(c + (i - c) * dx)), int(round(c + (i - c) * dy)); k[y, x] = 1
        k /= k.sum()
        mal = cv2.resize(img, (img.shape[1] // 2, img.shape[0] // 2), interpolation=cv2.INTER_AREA)
        if n > 3:
            n2 = max(3, (n // 2) | 1); k = cv2.resize(k, (n2, n2), interpolation=cv2.INTER_AREA); k /= k.sum()
        return cv2.resize(cv2.filter2D(mal, -1, k), (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR)
    if typ == "kanaly": return kanaly(np.clip(img, 0, 255).astype(np.uint8), P("px", 3), P("radialne", 1))
    if typ == "vinetace": return vinetace(img, P("sila", 0.4), P("polomer", 1.1))
    if typ == "zablesk":
        c = np.float32(hodnota(e.get("barva", [255, 255, 255]), t))[::-1]; o = P("kryti", 0.5)
        f = img.astype(np.float32)
        if e.get("rezim", "screen") == "screen": return f + (255 - f) * (c / 255) * o
        return f * (1 - o) + c * o
    if typ == "zrno":
        rng = np.random.default_rng(int(e.get("seed", 1)) * 100003 + fi)
        return img.astype(np.float32) + rng.normal(0, P("sila", 8), img.shape[:2])[..., None]
    raise ValueError("neznámý efekt " + typ)


def main():
    a = argparse.ArgumentParser(); a.add_argument("vstup"); a.add_argument("fx"); a.add_argument("vystup")
    a.add_argument("--od", type=float, default=0); a.add_argument("--do", type=float, default=1e9)
    a.add_argument("--crf", type=int, default=16)
    o = a.parse_args()
    fx = json.load(open(o.fx))["efekty"]
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate", "-of", "json", o.vstup], capture_output=True, text=True).stdout)["streams"][0]
    w, h = pr["width"], pr["height"]; n, d = map(int, pr["r_frame_rate"].split("/")); fps = n / d
    vyrez = ["-ss", str(o.od)] if o.od > 0 else []
    dek = subprocess.Popen(["ffmpeg", "-v", "error", *vyrez, "-i", o.vstup, *(["-t", str(o.do - o.od)] if o.do < 1e8 else []), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", pr["r_frame_rate"], "-i", "-",
                            *vyrez, "-i", o.vstup, *(["-t", str(o.do - o.od)] if o.do < 1e8 else []), "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", str(o.crf), "-preset", "medium",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest", o.vystup], stdin=subprocess.PIPE)
    fi = 0; vel = w * h * 3
    while True:
        buf = dek.stdout.read(vel)
        if len(buf) < vel: break
        t = o.od + fi / fps
        img = np.frombuffer(buf, np.uint8).reshape(h, w, 3)
        akt = [e for e in fx if e.get("od", 0) <= t + 1e-6 < e.get("do", 1e9)]
        if akt:
            f = img.astype(np.float32)
            for e in akt:
                src = np.clip(f, 0, 255).astype(np.uint8)
                r = np.asarray(aplikuj(src, e, t, fi), np.float32)
                if "oblast" in e:
                    m = maska_oblasti(h, w, hodnota(e["oblast"], t), e.get("mekkost", 40)); r = f * (1 - m) + r * m
                f = r
            img = np.clip(f, 0, 255).astype(np.uint8)
        enc.stdin.write(img.tobytes()); fi += 1
        if fi % 300 == 0: print(f"{t:.1f} s", file=sys.stderr)
    enc.stdin.close(); enc.wait(); print(o.vystup)


if __name__ == "__main__": main()
