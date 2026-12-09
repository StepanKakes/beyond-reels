# porovná originál a kopii snímek po snímku: SSIM (šedá) celé snímku i oblasti textu, IoU masek textu (vůči podkladu),
# rozdíl jasu textu; vyrobí srovnávací video originál | kopie | rozdíl x4
# použití: porovnej.py orig.mp4 kopie.mp4 plate.mp4 vystup_prefix [y0 y1]
import cv2, numpy as np, sys, subprocess, json
o,c,p,pre=sys.argv[1:5]; y0=float(sys.argv[5]) if len(sys.argv)>5 else 0; y1=float(sys.argv[6]) if len(sys.argv)>6 else 1
O,C,P=[cv2.VideoCapture(x) for x in (o,c,p)]; fps=O.get(5); W=int(O.get(3)); H=int(O.get(4))
def ssim(a,b):
    a=a.astype(np.float64); b=b.astype(np.float64); C1=(0.01*255)**2; C2=(0.03*255)**2
    mu1=cv2.GaussianBlur(a,(11,11),1.5); mu2=cv2.GaussianBlur(b,(11,11),1.5)
    s1=cv2.GaussianBlur(a*a,(11,11),1.5)-mu1**2; s2=cv2.GaussianBlur(b*b,(11,11),1.5)-mu2**2; s12=cv2.GaussianBlur(a*b,(11,11),1.5)-mu1*mu2
    return ((2*mu1*mu2+C1)*(2*s12+C2))/((mu1**2+mu2**2+C1)*(s1+s2+C2))
w2=W//2; h2=H//2
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{w2*3}x{h2}","-r",str(fps),"-i","-","-c:v","libx264","-crf","16","-pix_fmt","yuv420p",pre+"_srovnani.mp4"],stdin=subprocess.PIPE)
rows=[]; f=0; Y0,Y1=int(y0*H),int(y1*H)
while True:
    a,A=O.read(); b,B=C.read(); c_,Pp=P.read()
    if not (a and b and c_): break
    if B.shape!=A.shape: B=cv2.resize(B,(W,H))
    ga,gb=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in (A,B)]
    S=ssim(ga[Y0:Y1],gb[Y0:Y1])
    ma=(cv2.absdiff(A,Pp).max(2)>45); mb=(cv2.absdiff(B,Pp).max(2)>45)
    ma[:Y0]=mb[:Y0]=False; ma[Y1:]=mb[Y1:]=False
    u=(ma|mb); iou=(ma&mb).sum()/u.sum() if u.sum()>200 else 1.0
    if u.sum()>200:
        ys,xs=np.nonzero(cv2.dilate(u.astype(np.uint8),np.ones((15,15),np.uint8)))
        St=float(ssim(ga[ys.min():ys.max()+1,xs.min():xs.max()+1],gb[ys.min():ys.max()+1,xs.min():xs.max()+1]).mean())
    else: St=1.0
    mae=float(np.abs(A.astype(int)-B.astype(int)).mean())
    rows.append(dict(f=f,ssim=float(S.mean()),ssim_text=St,iou=float(iou),mae=mae))
    d=cv2.applyColorMap(np.clip(np.abs(ga.astype(int)-gb.astype(int))*4,0,255).astype(np.uint8),cv2.COLORMAP_INFERNO)
    enc.stdin.write(np.hstack([cv2.resize(x,(w2,h2),interpolation=cv2.INTER_AREA) for x in (A,B,d)]).tobytes()); f+=1
enc.stdin.close(); enc.wait()
json.dump(rows,open(pre+"_metriky.json","w"))
s=np.array([r["ssim"] for r in rows]); st=np.array([r["ssim_text"] for r in rows]); io=np.array([r["iou"] for r in rows])
print(f"snímků {len(rows)}  SSIM průměr {s.mean():.4f} min {s.min():.4f}  SSIM textu průměr {st.mean():.4f} min {st.min():.4f}  IoU textu průměr {io.mean():.3f} min {io.min():.3f}")
worst=sorted(rows,key=lambda r:r["ssim_text"])[:8]
print("nejhorší snímky (textová oblast):", ", ".join(f"{r['f']}:{r['ssim_text']:.3f}/iou{r['iou']:.2f}" for r in worst))
