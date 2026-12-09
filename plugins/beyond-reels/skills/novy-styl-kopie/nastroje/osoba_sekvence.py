# Sekvence RGBA snímků osoby (záběr + alfa z Apple Vision po snímcích) pro vrstvu nad textem.
# použití: osoba_sekvence.py video.mp4 slozka f0 f1   (snímky f0..f1 včetně)
import sys, os, subprocess, tempfile, numpy as np
from PIL import Image, ImageFilter
v, out, f0, f1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
T = tempfile.mkdtemp(); os.makedirs(out, exist_ok=True)
subprocess.run(["ffmpeg","-v","error","-i",v,"-vf",f"select='between(n\\,{f0}\\,{f1})'","-vsync","0","-start_number","0",f"{T}/%04d.png"],check=True)
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "maska_osoby")   # zkompiluj: swiftc -O maska_osoby.swift -o maska_osoby
n = len(os.listdir(T))
for i in range(n):
    subprocess.run([B, f"{T}/{i:04d}.png", f"{T}/m{i:04d}.png"], check=True, capture_output=True)
    fr = Image.open(f"{T}/{i:04d}.png").convert("RGB"); m = Image.open(f"{T}/m{i:04d}.png").convert("L").resize(fr.size, Image.BILINEAR)
    # před text jdou jen ruce: maska osoby x kůže (oranžový odstín), zbytek osoby (tričko) zůstává pod textem
    a = np.asarray(fr).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    kuze = ((r - b) > 22) & (r > 55) & (r >= g)
    k = Image.fromarray((kuze * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(3))
    mm = (np.asarray(m).astype(np.float32) * (np.asarray(k).astype(np.float32) / 255)).astype(np.uint8)
    fr.putalpha(Image.fromarray(mm).filter(ImageFilter.GaussianBlur(1.2)))
    fr.save(f"{out}/{i:03d}.webp", "WEBP", quality=90)
print(out, n)
