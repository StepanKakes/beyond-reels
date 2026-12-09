# měří bílý a limetkový text v pásu titulků po snímcích: bbox, plocha, max jas, ostrost hran
import cv2, numpy as np, sys, json
vid, y0, y1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
t0 = float(sys.argv[4]) if len(sys.argv)>4 else 0; t1 = float(sys.argv[5]) if len(sys.argv)>5 else 1e9
cap = cv2.VideoCapture(vid); fps = cap.get(5); W=int(cap.get(3)); H=int(cap.get(4))
cap.set(cv2.CAP_PROP_POS_FRAMES, int(t0*fps)); f=int(t0*fps)
while True:
    ok, im = cap.read()
    if not ok or f/fps>t1: break
    band = im[int(y0*H):int(y1*H)]
    b,g,r = [band[:,:,i].astype(int) for i in range(3)]
    mx = np.maximum(np.maximum(r,g),b); mn=np.minimum(np.minimum(r,g),b)
    white = (mn>170)&(mx-mn<40)
    lime = (g>170)&(r>130)&(b<120)&(g-b>90)
    out=[f"{f:5d} {f/fps:7.2f}"]
    for nm,m in (("W",white),("L",lime)):
        n=int(m.sum())
        if n>30:
            ys,xs=np.nonzero(m); out.append(f"{nm} n={n:6d} x={xs.min():4d}-{xs.max():4d} y={int(y0*H)+ys.min():4d}-{int(y0*H)+ys.max():4d} jas={int(mx[m].max())}")
    print(" ".join(out)); f+=1
