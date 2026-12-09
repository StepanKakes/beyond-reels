# Pro každé slovo (událost) najde po snímcích: velikost písma, střed, krytí a rozostření, porovnáním s vrstvou textu |orig - plate|.
# vstup: udalosti.json  [{"t":"skill","f0":13,"f1":29,"font":"HN-Bold.ttf","barva":"w","kazdy":1}, ...]
# výstup: fit.json s hodnotami po snímcích (px v souřadnicích videa)
import cv2, numpy as np, sys, json
from PIL import Image, ImageDraw, ImageFont
orig, plate, udal, outp = sys.argv[1:5]; FONTDIR=sys.argv[5]
U=json.load(open(udal)); cast=sys.argv[6] if len(sys.argv)>6 else None
if cast: i,n=map(int,cast.split("/")); U=U[i::n]
o=cv2.VideoCapture(orig); p=cv2.VideoCapture(plate)
def frame(cap,f): cap.set(1,f); return cap.read()[1]
def vrstva(f, barva):
    A=frame(o,f).astype(np.float32); B=frame(p,f).astype(np.float32)
    d=np.clip(A-B,0,255)
    if barva=="l": g=d[...,1]*((A[...,1]-A[...,0])>40)
    else: g=d.mean(axis=2)*((A.max(2)-A.min(2))<60)
    return g
_cache={}; OFF={}; LH={}
def glyph(text,font,size,ls,rot=0):
    k=(text,font,round(size,1),ls,rot)
    if k in _cache: return _cache[k]
    fnt=ImageFont.truetype(f"{FONTDIR}/{font}", int(round(size*4)))
    lines=text.split("\n"); lh=int(size*4*LH.get(text,1.0)); asc=fnt.getmetrics()[0]
    W=int(sum(fnt.getlength(c) for c in max(lines,key=len))+size*8); H=int(lh*len(lines)+size*6)
    img=Image.new("L",(W,H),0); d=ImageDraw.Draw(img)
    for li,line in enumerate(lines):
        tw=sum(fnt.getlength(c) for c in line)+ls*size*4*(len(line)-1); x=(W-tw)/2
        for c in line: d.text((x,size*2+li*lh),c,font=fnt,fill=255); x+=fnt.getlength(c)+ls*size*4
    cx=W/2; by=size*2+asc   # střed šířky a účaří prvního řádku v px x4
    if rot: img=img.rotate(rot,resample=Image.BICUBIC,center=(cx,by))
    a=np.array(img.resize((W//4,H//4),Image.LANCZOS)).astype(np.float32)
    ys,xs=np.nonzero(a>8); a=a[ys.min():ys.max()+1, xs.min():xs.max()+1]
    OFF[k]=(cx/4-xs.min(), by/4-ys.min())
    _cache[k]=a; return a
def najdi(g, tpl, oblast=None):
    if oblast: x0,y0,x1,y1=oblast; g=g[y0:y1,x0:x1]
    else: x0=y0=0
    if tpl.shape[0]>=g.shape[0] or tpl.shape[1]>=g.shape[1]: return -1,(0,0)
    r=cv2.matchTemplate(g,tpl,cv2.TM_CCORR_NORMED); _,mx,_,ml=cv2.minMaxLoc(r); return mx,(ml[0]+x0,ml[1]+y0)
out=[]
for u in U:
    t=u["t"]; font=u.get("font","HN-Bold.ttf"); LH[t]=u.get("lh",1.0); barva=u.get("barva","w"); rot=u.get("rot",0)
    OB=tuple(u.get("oblast",[0,750,1080,1550]))
    fm=u.get("fm",(u["f0"]+u["f1"])//2); g=vrstva(fm,barva)
    best=(-1,)
    for ls in u.get("ls",[-0.08,-0.07,-0.06,-0.05,-0.04]):
        for s in np.arange(u.get("smin",20),u.get("smax",260),5):
            sc,pos=najdi(g,glyph(t,font,s,ls,rot),OB)
            if sc>best[0]: best=(sc,s,ls,pos)
    sc,s,ls,pos=best
    for s2 in np.arange(s-4,s+4,0.5):
        sc2,pos2=najdi(g,glyph(t,font,s2,ls,rot),OB)
        if sc2>sc: sc,s,pos=sc2,s2,pos2
    rec={"t":t,"font":font,"barva":barva,"ls":ls,"rot":rot,"f0":u["f0"],"f1":u["f1"],"size_mid":float(s),"score_mid":float(sc),"snimky":[]}
    prev=pos; tp=glyph(t,font,s,ls,rot); prev=(pos[0]+tp.shape[1]/2,pos[1]+tp.shape[0]/2)
    for f in range(u["f0"],u["f1"]+1,u.get("kazdy",1)):
        g=vrstva(f,barva); b=(-1,)
        def zkus(k):
            tpl=glyph(t,font,s*k,ls,rot); h,w=tpl.shape; R=u.get("okoli",90)
            x0=int(max(0,prev[0]-w/2-R)); y0=int(max(0,prev[1]-h/2-R)); x1=int(min(g.shape[1],prev[0]+w/2+R)); y1=int(min(g.shape[0],prev[1]+h/2+R))
            sc2,pos2=najdi(g,tpl,(x0,y0,x1,y1)); return sc2,k,pos2,tpl
        for k in np.arange(u.get("kmin",0.8),u.get("kmax",1.35),0.02):
            r=zkus(k); b=r if r[0]>b[0] else b
        k0=b[1]
        for k in np.arange(k0-0.02,k0+0.02,0.004):
            r=zkus(k); b=r if r[0]>b[0] else b
        sc2,k,pos2,tpl=b; prev=(pos2[0]+tpl.shape[1]/2,pos2[1]+tpl.shape[0]/2)
        # rozostření a krytí na nalezeném místě
        h,w=tpl.shape; reg=g[pos2[1]:pos2[1]+h,pos2[0]:pos2[0]+w]; bb=(-1,)
        for sig in (0,0.7,1.5,2.5,4,6,9):
            tt=cv2.GaussianBlur(tpl,(0,0),sig) if sig else tpl
            c=cv2.matchTemplate(cv2.copyMakeBorder(g,20,20,20,20,cv2.BORDER_CONSTANT)[pos2[1]:pos2[1]+h+40,pos2[0]:pos2[0]+w+40],tt,cv2.TM_CCORR_NORMED).max()
            if c>bb[0]: bb=(c,sig,tt)
        alfa=float((reg*bb[2]).sum()/max(1,(bb[2]*bb[2]).sum()))
        ox,oy=OFF[(t,font,round(s*k,1),ls,rot)]
        rec["snimky"].append(dict(f=f,x=round(pos2[0]+ox,1),y=round(pos2[1]+oy,1),size=float(s*k),cx=pos2[0]+w/2,cy=pos2[1]+h/2,w=w,h=h,score=float(sc2),blur=bb[1],alfa=round(alfa,3)))
    out.append(rec); json.dump(out,open(outp,"w"))
    m=rec["snimky"][len(rec["snimky"])//2]
    print(f"{t!r:22} f{u['f0']}-{u['f1']} size={s:.1f} ls={ls} score={sc:.3f}  mid: cx={m['cx']:.0f} cy={m['cy']:.0f} alfa={m['alfa']:.2f}", flush=True)
json.dump(out,open(outp,"w"),indent=0)
