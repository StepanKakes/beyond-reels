# realistický strop: dokonalá kopie textu = pixely originálu tam, kde je text (|orig - plate| > 45, rozšířeno o 2 px), jinde podklad
import cv2, numpy as np, sys, subprocess
o=cv2.VideoCapture(sys.argv[1]); p=cv2.VideoCapture(sys.argv[2]); out=sys.argv[3]; fps=o.get(5); W=int(o.get(3)); H=int(o.get(4))
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(fps),"-i","-","-c:v","libx264","-crf","10","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-color_range","tv",out],stdin=subprocess.PIPE)
while True:
    a,A=o.read(); b,B=p.read()
    if not (a and b): break
    m=cv2.dilate((cv2.absdiff(A,B).max(2)>45).astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
    C=B.copy(); C[m]=A[m]; enc.stdin.write(C.tobytes())
enc.stdin.close(); enc.wait()
