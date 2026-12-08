"""Kontrola pohledu do kamery. Whisper ani natočení hlavy nepoznají, že mluvčí uhne jen očima (greg-auto 9. 12.: 0:29 a 0:38).

1. Natočení hlavy přes Apple Vision každých KROK s: hlava odvrácená nebo skloněná (|yaw| > 12° nebo pitch o 9° nad mediánem) = mimo kameru.
2. Mřížka výřezů očí v plném rozlišení s časy (oci_XX.jpg), kterou posoudí agent `overovac` (oči stranou, dolů, mrknutí ne).
Použití:
  python3 tools/kontrola_pohledu.py assets/media/aroll.mp4 [VYSTUPNI_SLOZKA] [KROK=0.5]
Vypíše úseky s hlavou mimo kameru a cesty k mřížkám. Úseky mimo kameru se v reelu kryjí B-rollem nebo grafikou, nebo se vyberou jiný pokus."""
import json, os, subprocess, sys, tempfile, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw

TU = Path(__file__).parent
BIN = Path.home() / ".cache/beyond-reels/bin/vision_snimky"

def main():
    src = sys.argv[1]
    out = Path(sys.argv[2] if len(sys.argv) > 2 else Path(src).with_name("_pohled"))
    krok = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
    out.mkdir(parents=True, exist_ok=True)
    if not BIN.exists() or BIN.stat().st_mtime < (TU / "vision_snimky.swift").stat().st_mtime:
        BIN.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["swiftc", "-O", str(TU / "vision_snimky.swift"), "-o", str(BIN)], check=True)
    tmp = Path(tempfile.mkdtemp(dir=out))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", f"fps=1/{krok}", "-q:v", "2", str(tmp / "s_%05d.jpg")], check=True)
    snimky = sorted(tmp.glob("s_*.jpg"))
    data = json.loads(subprocess.run([str(BIN), *map(str, snimky)], capture_output=True, check=True).stdout)
    radky = []
    for i, d in enumerate(data):
        h = max(d.get("hlavy") or [{}], key=lambda x: (x.get("box") or [0, 0, 0, 0])[2])
        radky.append((i * krok, h.get("yaw"), h.get("pitch"), h.get("box"), snimky[i]))
    pitche = [r[2] for r in radky if r[2] is not None]
    med = float(np.median(pitche)) if pitche else 0
    mimo = [r[0] for r in radky if r[1] is None or abs(r[1]) > 12 or r[2] - med > 9]
    useky = []
    for t in mimo:
        if useky and t - useky[-1][1] <= krok + 1e-6: useky[-1][1] = t
        else: useky.append([t, t])
    print(f"medián pitch {med:.1f}°")
    for a, b in useky: print(f"!!  hlava mimo kameru {a:.1f} až {b + krok:.1f} s")
    # mřížky očí: 6 sloupců x 8 řádků, výřez pásu očí z plného rozlišení
    vyrezy = []
    for t, yaw, pitch, bx, f in radky:
        if not bx: continue
        x, y, w, h = bx
        im = Image.open(f).crop((x - w * 0.1, y + h * 0.15, x + w * 1.1, y + h * 0.55)).resize((360, 144))
        ImageDraw.Draw(im).text((6, 4), f"{t:.1f}", fill=(255, 40, 40))
        vyrezy.append(im)
    mrizky = []
    for n in range(0, len(vyrezy), 48):
        dav = vyrezy[n:n + 48]; g = Image.new("RGB", (6 * 360, ((len(dav) + 5) // 6) * 144))
        for k, im in enumerate(dav): g.paste(im, ((k % 6) * 360, (k // 6) * 144))
        p = out / f"oci_{n // 48 + 1:02d}.jpg"; g.save(p, quality=85); mrizky.append(p)
    for f in snimky: f.unlink()
    tmp.rmdir()
    print("mřížky očí k posouzení agentem overovac:", *mrizky, sep="\n  ")
    print("úseků s hlavou mimo kameru:", len(useky))

if __name__ == "__main__":
    main()
