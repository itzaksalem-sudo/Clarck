# Dumps a fingerprint of the dressed picture of every state of a list of looks: SHA-256 of the pixels of the frame of the character (the part of the picture that
# is the character's own box, without the room that is added around it) and the number of pixels that lie in the room around it.  Run on v210 and on v211 and compare with identity_compare.py:
# every state that the v211 did not mean to change must have exactly the same fingerprint.
#   python3 identity_dump.py PORT OUT.json
from playwright.sync_api import sync_playwright
import sys,json,time,itertools
PORT=sys.argv[1];OUT=sys.argv[2]
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-sandbox']
# the looks: every single item, the cap of the element, and the full outfits (one item of every category: 3 caps x 3 shirts x 3 shorts x 2 hand items, with scarf, shoes and cape)
S=['tshirt_hammer','tshirt_star','tshirt_squirrel'];P=['shorts_light','shorts_dark','cargo_navy'];C=['crown','cap_all','hat'];H=['hammer','umbrella']
looks=[[i] for i in ['tshirt_hammer','tshirt_star','tshirt_squirrel','shorts_light','shorts_dark','cargo_navy','sneakers','scarf','cape','crown','cap_all','hammer','umbrella','hat']]
for c,s,p,h in itertools.product(C,S,P,H):looks.append([c,s,'scarf',p,'sneakers','cape',h])
looks.append(['tshirt_star','shorts_light','sneakers','cap_all'])
looks.append(['tshirt_hammer','cargo_navy','sneakers','scarf','cape'])
looks.append(['tshirt_squirrel','shorts_dark','sneakers','crown'])
looks.append(['tshirt_star','cargo_navy','sneakers','cape','hammer'])
looks.append(['tshirt_hammer','shorts_light','sneakers','scarf','umbrella'])
looks.append(['tshirt_squirrel','shorts_dark','sneakers','hat','hammer'])
JS="""async(looks)=>{
 const out={};const u0=HAT.url;HAT.url=async cv=>cv;
 const hex=async b=>{const d=new Uint8Array(await crypto.subtle.digest('SHA-256',b));let s='';for(let i=0;i<8;i++)s+=d[i].toString(16).padStart(2,'0');return s};
 const sigOf=(c,items)=>items.map(it=>({s:it==='hat'?'cap':OSLOT[OUTD.slot[it]],id:it==='hat'?'hat_'+c[0]:'pz:'+it})).sort((a,b)=>OSL.indexOf(a.s)-OSL.indexOf(b.s)).map(p=>p.id).join('+');
 const region=(cv,x,y,w,h)=>cv.getContext('2d').getImageData(x,y,w,h).data;
 const outside=(cv,x,y,w,h)=>{const g=cv.getContext('2d'),all=g.getImageData(0,0,cv.width,cv.height).data;let n=0;for(let j=0;j<cv.height;j++)for(let i=0;i<cv.width;i++){if((i<x||i>=x+w||j<y||j>=y+h)&&all[(j*cv.width+i)*4+3]>0)n++}return n};
 try{
 for(const items of looks){const name=items.join('+');
  for(const c of CHS){const sig=sigOf(c,items);if(!HAT.ok(c,sig))continue;
   const pd=HAT.padPx(c,'a',sig);
   for(let k=0;k<8;k++){const d=HATI[k],cv=await HAT.build(c,'a',d,sig),bare=await HAT.ld(rsv(AS.anim[c][d])),W=bare.naturalWidth,H=bare.naturalHeight;
     out[name+'|'+c+'|a|'+k]={f:await hex(region(cv,pd[0],pd[1],W,H).buffer),px:pd[0],pt:pd[1],o:outside(cv,pd[0],pd[1],W,H)}}
   const pt2=HAT.padPx(c,'t',sig),cvt=await HAT.build(c,'t',null,sig),at=await HAT.ld(rsv(SITD.atl[c])),FW=at.naturalWidth/8,HH=at.naturalHeight;
   for(let k=0;k<8;k++){const x0=k*(FW+2*pt2[0]);out[name+'|'+c+'|t|'+k]={f:await hex(region(cvt,x0+pt2[0],pt2[1],FW,HH).buffer),px:pt2[0],pt:pt2[1],o:0}}
  }}
 }finally{HAT.url=u0}
 return out}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=ARGS)
    pg=b.new_context(viewport={'width':1280,'height':720}).new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__noacct=1;window.__lvKeep=1;window.__fxd={nolimit:1};window.requestAnimationFrame=function(){return 0};")      # the game's own animation loop is not needed here and makes every picture 16 times slower
    pg.goto('http://127.0.0.1:%s/index.html'%PORT);pg.wait_for_timeout(4500)
    res={};t0=time.time();CH=100
    for i in range(0,len(looks),6):
        res.update(pg.evaluate(JS,looks[i:i+6]));print('looks',min(i+6,len(looks)),'/',len(looks),'states',len(res),int(time.time()-t0),'s',flush=True)
    json.dump({'looks':['+'.join(l) for l in looks],'states':res},open(OUT,'w'))
    print('saved',OUT,len(res),'states; errs',errs[:5]);b.close()
