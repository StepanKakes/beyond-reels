# porovná fit originálu a kopie po slovech: střední rozdíl velikosti, x, y (účaří), krytí na snímek
import json, sys, numpy as np, glob
def nacti(pat):
    D=[]
    for f in sorted(glob.glob(pat)): D+=json.load(open(f))
    return {(r["t"],r["f0"]):r for r in D}
O=nacti(sys.argv[1]); K=nacti(sys.argv[2])
for key in sorted(O,key=lambda k:k[1]):
    if key not in K: continue
    a={s["f"]:s for s in O[key]["snimky"]}; b={s["f"]:s for s in K[key]["snimky"]}
    fs=[f for f in a if f in b]
    d=lambda k: np.array([b[f][k]-a[f][k] for f in fs])
    ra=np.array([b[f]["size"]/a[f]["size"] for f in fs])
    al=" ".join(f"{a[f]['alfa']:.2f}/{b[f]['alfa']:.2f}" for f in fs[:6])
    print(f"{key[0][:16]!r:20} f{key[1]:3d} měřítko {ra.mean():.3f}  dx {d('x').mean():+5.1f}  dy {d('y').mean():+5.1f} (max {np.abs(d('y')).max():.1f})  skóre {np.mean([a[f]['score'] for f in fs]):.2f}/{np.mean([b[f]['score'] for f in fs]):.2f}  krytí o/k: {al}")
