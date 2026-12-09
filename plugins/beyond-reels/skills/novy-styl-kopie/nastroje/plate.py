# čistý podklad: z originálu vymaže text (bílý, šedý, limetkový) v pásu y0..y1 a doplní okolím (inpaint)
# použití: plate.py video t0 t1 y0 y1 vystup.mp4 [maska.mp4]
import cv2, numpy as np, sys, subprocess
vid,t0,t1,y0,y1,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]),sys.argv[6]
cap=cv2.VideoCapture(vid); fps=cap.get(5); W=int(cap.get(3)); H=int(cap.get(4))
f0=int(round(t0*fps)); f1=int(round(t1*fps)); cap.set(1,f0)
enc=lambda p: subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(fps),"-i","-","-c:v","libx264","-crf","10","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-color_range","tv",p],stdin=subprocess.PIPE)
po=enc(out); pm=enc(sys.argv[7]) if len(sys.argv)>7 else None
Y0,Y1=int(y0*H),int(y1*H); k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))
for f in range(f0,f1):
    ok,im=cap.read()
    if not ok: break
    band=im[Y0:Y1].astype(int); b,g,r=band[...,0],band[...,1],band[...,2]
    mx=np.maximum(np.maximum(r,g),b); mn=np.minimum(np.minimum(r,g),b); luma=(r*.3+g*.59+b*.11)
    # lokální pozadí: medián velkého okolí, text je o hodně světlejší
    gr=cv2.cvtColor(im[Y0:Y1],cv2.COLOR_BGR2GRAY)
    th=cv2.morphologyEx(gr,cv2.MORPH_TOPHAT,cv2.getStructuringElement(cv2.MORPH_RECT,(45,45))).astype(int)
    m=(((mx-mn)<45)&(th>35)) | ((g>150)&(g-b>70)&(r>110))
    m=cv2.morphologyEx(m.astype(np.uint8)*255,cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
    m=cv2.dilate(m,k,iterations=1)
    full=np.zeros((H,W),np.uint8); full[Y0:Y1]=m
    cl=cv2.inpaint(im,full,7,cv2.INPAINT_TELEA)
    po.stdin.write(cl.tobytes())
    if pm: pm.stdin.write(cv2.cvtColor(full,cv2.COLOR_GRAY2BGR).tobytes())
po.stdin.close(); po.wait()
if pm: pm.stdin.close(); pm.wait()
