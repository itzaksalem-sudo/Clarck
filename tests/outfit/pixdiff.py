# Pixel difference of one state between two builds (v210 backup and the working copy): where exactly does the frame of the character differ?
#   python3 pixdiff.py PORT_OLD PORT_NEW LOOK CHAR POSE VIEW [OUT.png]      (LOOK = items joined by +; POSE a/t)
from playwright.sync_api import sync_playwright
from PIL import Image
import sys,io,base64,json
import numpy as np
PO,PN,LOOK,C,M,K=sys.argv[1:7];OUT=sys.argv[7] if len(sys.argv)>7 else None
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-sandbox']
INIT="window.__noacct=1;window.__lvKeep=1;window.__fxd={nolimit:1};window.requestAnimationFrame=function(){return 0};"
JS="""async([looks,c,m,k])=>{const items=looks.split('+');const u0=HAT.url;HAT.url=async cv=>cv;
 const sigOf=(c,items)=>items.map(it=>({s:it==='hat'?'cap':OSLOT[OUTD.slot[it]],id:it==='hat'?'hat_'+c[0]:'pz:'+it})).sort((a,b)=>OSL.indexOf(a.s)-OSL.indexOf(b.s)).map(p=>p.id).join('+');
 const sig=sigOf(c,items);const pd=HAT.padPx(c,m,sig);let cv,W,H,x0=0;
 if(m==='a'){cv=await HAT.build(c,'a',HATI[k],sig);const bare=await HAT.ld(rsv(AS.anim[c][HATI[k]]));W=bare.naturalWidth;H=bare.naturalHeight}
 else{cv=await HAT.build(c,'t',null,sig);const at=await HAT.ld(rsv(SITD.atl[c]));W=at.naturalWidth/8;H=at.naturalHeight;x0=k*(W+2*pd[0])}
 HAT.url=u0;return {u:cv.toDataURL('image/png'),px:pd[0],pt:pd[1],W,H,x0,cw:cv.width,ch:cv.height}}"""
def get(port):
    with sync_playwright() as p:
        b=p.chromium.launch(args=ARGS);pg=b.new_context(viewport={'width':1280,'height':720}).new_page();pg.add_init_script(INIT)
        pg.goto('http://127.0.0.1:%s/index.html'%port);pg.wait_for_timeout(4500)
        r=pg.evaluate(JS,[LOOK,C,M,int(K)]);b.close();return r
def arr(r):
    im=Image.open(io.BytesIO(base64.b64decode(r['u'].split(',')[1]))).convert('RGBA');return im,np.asarray(im).astype(int)
A=get(PO);B=get(PN);ia,aa=arr(A);ib,ab=arr(B)
print('old canvas',A['cw'],A['ch'],'pad',A['px'],A['pt'],'| new canvas',B['cw'],B['ch'],'pad',B['px'],B['pt'],'| frame',A['W'],A['H'])
fa=aa[A['pt']:A['pt']+A['H'],A['x0']+A['px']:A['x0']+A['px']+A['W']];fb=ab[B['pt']:B['pt']+B['H'],B['x0']+B['px']:B['x0']+B['px']+B['W']]
d=np.abs(fa-fb).sum(axis=2)>0
print('frame differs in',int(d.sum()),'pixels; bbox',(int(np.where(d.any(0))[0].min()),int(np.where(d.any(1))[0].min()),int(np.where(d.any(0))[0].max()),int(np.where(d.any(1))[0].max())) if d.any() else None)
if d.any():
    ys,xs=np.where(d);print('max channel diff',int(np.abs(fa-fb).max()),'| rows with diff',sorted(set(ys.tolist()))[:20],'...')
    # in the changed pixels: alpha of old / new
    print('alpha old/new at diff pixels (first 12):',[(int(fa[y,x,3]),int(fb[y,x,3])) for y,x in list(zip(ys,xs))[:12]])
if OUT:
    S=4;w=A['W'];h=A['H']
    def crop(im,r):return im.crop((r['x0'],0,r['x0']+r['cw'] if r['x0']==0 else r['x0']+w+2*r['px'],r['ch']))
    bg=Image.new('RGBA',(w*S*3+40,(max(A['ch'],B['ch']))*S),(205,207,226,255))
    for n,(im,r) in enumerate(((ia,A),(ib,B))):
        c=im.crop((r['x0'],0,r['x0']+w+2*r['px'],r['ch'])).resize(((w+2*r['px'])*S,r['ch']*S),Image.NEAREST);bg.alpha_composite(c,(n*(w*S+20),0))
    dm=Image.fromarray((np.stack([d*255,d*0,d*0,d*255],axis=2)).astype('uint8')).resize((w*S,h*S),Image.NEAREST);bg.alpha_composite(dm,(2*(w*S+20),B['pt']*S))
    bg.save(OUT);print('saved',OUT)
