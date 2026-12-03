#!/usr/bin/env python3
"""v212: whole shoes for the seated characters.

The pictures of the sneakers are ONE picture per view that holds the pair (OUTD.src.sneakers, in the item atlas).  A seated character has the two feet apart, so
since v138 the pair was cut at a straight vertical seam into one strip per foot - but in the diagonal and side views one shoe stands in front of the other, so
the strip of a foot held a piece of the other shoe and lacked a piece of its own (the straight cut that showed on every character but the earth girl).

This script cuts the NEAR shoe out of the pair along its own outline (a curve per view, snapped to the light rim line of the picture), and makes the second shoe
from a copy of the near one with the star painted out (the star is on the OUTER face of a shoe; the far shoe shows the inner face): the two shoes of a pair are
mirror twins, seen from the same side they have the same outline.  Result: one small atlas (lossless webp) with, for the six overlapping views,
  N  = the near shoe (as in the pair picture)       Z = the same shoe without the star (for the far foot)
and a table  OUTD.sh[view] = [bx,by,w,h, axN,ayN, axZ,ayZ, dx,dy]:   (bx,by,w,h) = the cut-out inside the frame of the pair picture, (ax,ay) = where N / Z are in the
atlas, (dx,dy) = how far the copy Z is moved (in pixels of the pair picture) to stand where the far shoe stood (its outer edge and its sole line).

  python3 make_seated_shoes.py REPO_DIR [--preview PNG]    writes REPO_DIR/a/<hash>.webp and prints the table as JSON (also saved next to the script as seated_shoes.json; --preview also saves the atlas as a PNG)

The result is deterministic: on the item atlas of the game (a/c43249cde6e9.webp) it gives a/bfda6d9a86c2.webp and the table that is in index.html (OUTD.sat / OUTD.sh).
"""
import sys,os,json,hashlib
import numpy as np,cv2
from PIL import Image
REPO=sys.argv[1] if len(sys.argv)>1 and not sys.argv[1].startswith('--') else '.'
ATLAS='a/c43249cde6e9.webp'       # the item atlas of the game (OUTD.atl)
SRC=[[1330,3513,233,98],[1048,3369,235,114],[533,3513,231,104],[1092,3513,234,99],[1804,3513,230,79],[1567,3513,233,97],[295,3513,234,105],[1287,3369,233,113]]   # OUTD.src.sneakers (d dr r ur u ul l dl)
# the cut curve between the near and the far shoe, per view (x,y in pixels of the pair picture): it starts above the shoes, follows the outline of the near shoe and ends below them
CUTS={1:[[104,-1],[104,26],[105,30],[106,33],[109,36],[112,39],[116,42],[120,46],[124,49],[128,53],[132,57],[136,60],[140,64],[143,68],[146,72],[148,76],[149.5,80],[150.5,84],[151,90],[151,115]],
 2:[[99,-1],[99,24],[101,30],[105,36],[107,40],[112,44],[118,47],[123,50],[128,54],[132,58],[136,63],[139,67],[141,72],[144,75],[145.5,80],[145.5,90],[145.5,106]],
 3:[[116,-1],[116,12],[115.5,18],[113,23],[110,27],[107,31],[104,35],[101,39],[98,44],[96,48],[94.5,53],[93.5,58],[92.5,63],[91.5,68],[90.5,72],[89.5,76],[89.5,100]],
 5:[[118,-1],[118,14],[119,22],[121,25],[124,28],[128,32],[131,37],[133,42],[135,48],[137,54],[139,60],[140,66],[140.5,70],[141.5,76],[141.5,98]],
 6:[[133,-1],[133,26],[131,32],[127,38],[120,44],[113,47],[106,51],[100,56],[95,60],[92,65],[90,69],[89,76],[87.5,79],[86.5,80],[86.5,106]],
 7:[[133,-1],[133,22],[131,28],[129,33],[124,40],[118,44],[112,49],[106,54],[100,59],[96,64],[92,70],[90,75],[88.5,79],[86,82],[85.5,86],[85.5,114]]}
SNAP={1:(3,14),2:(3,12),6:(2,10),7:(3,11)}          # the vertices (from..to) that are snapped to the light rim line of the near shoe; the others (dark cap against the far shoe) are as drawn
NEAR_SIDE={1:'L',2:'L',3:'R',5:'L',6:'R',7:'R'}      # on which side of the curve the near shoe is
FAR_RIGHT={1:True,2:True,3:False,5:True,6:False,7:False}   # the far shoe is on the right of the pair picture (its outer edge = its right edge)
PAD=3
atlas=np.array(Image.open(os.path.join(REPO,ATLAS)).convert('RGBA'))
def pair(k):
    b=SRC[k];return atlas[b[1]:b[1]+b[3],b[0]:b[0]+b[2]].copy()
def densify(P,step=0.5):
    out=[]
    for (x0,y0),(x1,y1) in zip(P[:-1],P[1:]):
        n=max(1,int(np.hypot(x1-x0,y1-y0)/step))
        for i in range(n):t=i/n;out.append((x0+(x1-x0)*t,y0+(y1-y0)*t))
    out.append(tuple(P[-1]));return np.array(out,np.float32)
def ridge(k):
    im=pair(k).astype(np.float32);a=im[...,3:4]/255.;bg=np.array([200,202,223],np.float32);rgb=im[...,:3]*a+bg*(1-a)
    L=0.299*rgb[...,0]+0.587*rgb[...,1]+0.114*rgb[...,2];return L-cv2.GaussianBlur(L,(0,0),2.5)
def snap(k,P,lo,hi,search=4.0,delta=0.6,thr=5.0):
    R=ridge(k);Q=densify(P);n=len(Q);T=np.gradient(Q,axis=0);T/=np.maximum(1e-6,np.linalg.norm(T,axis=1,keepdims=True));N=np.stack([T[:,1],-T[:,0]],1)
    ts=np.arange(-search,search+.01,.25);off=np.zeros(n,np.float32);ok=np.zeros(n,bool);ylo,yhi=P[lo][1],P[hi][1]
    for i in range(n):
        if not(ylo<=Q[i][1]<=yhi):continue
        xs=(Q[i][0]+N[i][0]*ts).reshape(1,-1).astype(np.float32);ys=(Q[i][1]+N[i][1]*ts).reshape(1,-1).astype(np.float32)
        v=cv2.remap(R,xs,ys,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0];j=int(np.argmax(v))
        if v[j]>thr:off[i]=ts[j];ok[i]=True
    idx=np.where(ok)[0]
    if len(idx)>3:
        full=np.interp(np.arange(n),idx,off[idx]);m=np.zeros(n,bool);m[idx.min():idx.max()+1]=True
        sm=np.convolve(np.pad(full,10,mode='edge'),np.ones(21)/21,mode='valid');w=np.ones(n);a,b=idx.min(),idx.max();tp=12
        for q in range(tp):
            f=0.5-0.5*np.cos(np.pi*(q+1)/(tp+1))
            if a+q<n:w[a+q]=min(w[a+q],f)
            if b-q>=0:w[b-q]=min(w[b-q],f)
        off=np.where(m,sm*w,0)
    return Q+N*(off[:,None]+delta*(np.abs(off)>0.05)[:,None]*np.clip(np.abs(off)/0.5,0,1)[:,None])
def curve(k):
    P=[tuple(p) for p in CUTS[k]]
    return snap(k,P,*SNAP[k]) if k in SNAP else densify(P)
def near_mask(k,ss=4):
    H,W=pair(k).shape[:2];Q=curve(k)
    poly=[(-5,-5)]+[tuple(p) for p in Q]+[(Q[-1][0],H+5),(-5,H+5)] if NEAR_SIDE[k]=='L' else [tuple(p) for p in Q]+[(W+5,Q[-1][1]),(W+5,H+5),(W+5,-5),(Q[0][0],-5)]
    m=np.zeros((H*ss,W*ss),np.uint8);cv2.fillPoly(m,[np.round(np.array(poly,np.float32)*ss).astype(np.int32)],255)
    return cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255.
def star_mask(img):
    hsv=cv2.cvtColor(img[...,:3],cv2.COLOR_RGB2HSV);h,s,v=hsv[...,0].astype(int),hsv[...,1].astype(int),hsv[...,2].astype(int)
    m=((h>=12)&(h<=32)&(s>=110)&(v>=120)&(img[...,3]>128)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(m);out=np.zeros_like(m)
    for i in range(1,n):
        if st[i,cv2.CC_STAT_AREA]>=60:out[lab==i]=1
    return out
def remove_star(img):
    """the star is painted over with the surface of the shoe around it: a quadratic fit (per channel) of the lavender pixels in a ring around the star"""
    m=star_mask(img)
    if m.sum()==0:return img
    md=cv2.dilate(m,np.ones((5,5),np.uint8));rgb=img[...,:3].astype(np.float32);a=img[...,3]
    ring=cv2.dilate(md,np.ones((17,17),np.uint8))-cv2.dilate(md,np.ones((7,7),np.uint8));cand=(ring>0)&(a>250)
    med=np.median(rgb[cand],axis=0);use=cand&(np.linalg.norm(rgb-med,axis=2)<28)
    ys,xs=np.where(use);X=np.stack([np.ones_like(xs),xs,ys,xs*xs,xs*ys,ys*ys],1).astype(np.float64)
    ysm,xsm=np.where(md>0);Xm=np.stack([np.ones_like(xsm),xsm,ysm,xsm*xsm,xsm*ysm,ysm*ysm],1).astype(np.float64)
    fill=np.zeros((len(xsm),3));resid=[]
    for ch in range(3):
        coef,*_=np.linalg.lstsq(X,rgb[ys,xs,ch].astype(np.float64),rcond=None);fill[:,ch]=Xm@coef;resid.append(rgb[ys,xs,ch]-X@coef)
    resid=np.stack(resid,1);fill+=resid[np.random.default_rng(7).integers(0,len(resid),len(xsm))]*0.5
    res=img.copy().astype(np.float32);patch=res[...,:3].copy();patch[ysm,xsm]=np.clip(fill,0,255)
    b=cv2.GaussianBlur(md.astype(np.float32),(0,0),1.2);w=np.clip(b*1.6,0,1)*(md>0)+np.clip(b,0,1)*(md==0)
    res[...,:3]=res[...,:3]*(1-w[...,None])+patch*w[...,None];return np.clip(res,0,255).astype(np.uint8)
def extremes(a,right):
    ys,xs=np.where(a[...,3]>128);return int(xs.max() if right else xs.min()),int(ys.max())
views=[1,2,3,5,6,7];cells={};table={}
for k in views:
    im=pair(k).astype(np.float32);m=near_mask(k)
    N=im.copy();N[...,3]*=m;N=N.astype(np.uint8)
    F=im.copy();F[...,3]*=(1-m);F=F.astype(np.uint8)
    Z=remove_star(N)
    ys,xs=np.where(N[...,3]>8);H,W=N.shape[:2]
    bx,by=max(0,xs.min()-PAD),max(0,ys.min()-PAD);ex,ey=min(W,xs.max()+1+PAD),min(H,ys.max()+1+PAD)
    fx,fy=extremes(F,FAR_RIGHT[k]);nx,ny=extremes(N,FAR_RIGHT[k])
    cells[k]=(N[by:ey,bx:ex],Z[by:ey,bx:ex]);table[k]=[int(v) for v in (bx,by,ex-bx,ey-by,0,0,0,0,fx-nx,fy-ny)]
GAP=4;cw=max(c[0].shape[1] for c in cells.values());ch=[cells[k][0].shape[0] for k in views]
AW=2*cw+GAP*3;AH=sum(ch)+GAP*(len(views)+1);A=np.zeros((AH,AW,4),np.uint8);y=GAP
for k in views:
    n,z=cells[k];h,w=n.shape[:2]
    A[y:y+h,GAP:GAP+w]=n;A[y:y+h,2*GAP+cw:2*GAP+cw+w]=z
    table[k][4:8]=[int(v) for v in (GAP,y,2*GAP+cw,y)];y+=h+GAP
img=Image.fromarray(A);tmp=os.path.join(REPO,'a','_tmp_shoes.webp');img.save(tmp,'WEBP',lossless=True,quality=100,method=6)
hsh=hashlib.sha256(open(tmp,'rb').read()).hexdigest()[:12];name='a/%s.webp'%hsh;os.replace(tmp,os.path.join(REPO,name))
out={'file':name,'size':[AW,AH],'sh':{str(k):table[k] for k in views}}
json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'seated_shoes.json'),'w'));print(json.dumps(out))
if '--preview' in sys.argv:Image.fromarray(A).save(sys.argv[sys.argv.index('--preview')+1])
