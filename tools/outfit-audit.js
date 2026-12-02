/* Outfit audit library (v211) - pixel metrics of a dressed picture against the picture of the bare character.  Runs inside the game page (uses HAT / OUTD / AS / SITD / HATI); loaded by the lab (tools/outfit-lab.html) and by tests/outfit/*.py.
   __AU.state(c, it, mode, k)  -> one record: it = the name of an item ('tshirt_star'), 'hat' (the cap of the element) or a whole look (the ids joined by '+', 'pz:tshirt_star+pz:shorts_light'); mode 'a' standing, 't' seated; k = 0..7 (d dr r ur u ul l dl)
   record: bbox = what the clothes added [x,y,w,h]; bodyBB; out = changed pixels farther than 2 px from the bare body; edge = changed pixels ON the border of the picture that are (almost) opaque (a cut garment: its cut edge is hard), touch = soft pixels on the border (not a cut); float = pieces that float free; holesD/holesB = enclosed see-through gaps; armHit/armArea = arm pixels covered below the sleeve; skin = bare skin in the middle of a shirt / shorts
   __AU.run(c,it,mode) -> the 8 records of the views; __AU.viz(c,it,mode,k,scale) -> a debug picture (data URL): bare | dressed | marks */
window.__AU=(()=>{
const CACHE={};
const build=async(c,kind,i,sig)=>{const u0=HAT.url;HAT.url=async function(cv){return cv};try{return await HAT.build(c,kind,i,sig)}finally{HAT.url=u0}};      // the audit reads the canvas itself (no webp round trip); the override lives only while the picture is made
const ld=u=>new Promise((ok,no)=>{const m=new Image();m.onload=()=>ok(m);m.onerror=no;m.src=u});
const sigOf=(c,it)=>/[:+]/.test(it)?it:it==='hat'?'hat_'+c[0]:'pz:'+it;      // a name, 'hat', or a whole look
const cvs=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
function pix(img,sx,sy,sw,sh,dx,dy,W,H){const c=cvs(W,H),g=c.getContext('2d',{willReadFrequently:true});g.drawImage(img,sx,sy,sw,sh,dx,dy,sw,sh);return g.getImageData(0,0,W,H).data}
function dil(mask,W,H,r){let cur=mask;for(let n=0;n<r;n++){const o=new Uint8Array(W*H);for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=y*W+x;if(cur[i]){o[i]=1;continue}if((x>0&&cur[i-1])||(x<W-1&&cur[i+1])||(y>0&&cur[i-W])||(y<H-1&&cur[i+W])||(x>0&&y>0&&cur[i-W-1])||(x<W-1&&y>0&&cur[i-W+1])||(x>0&&y<H-1&&cur[i+W-1])||(x<W-1&&y<H-1&&cur[i+W+1]))o[i]=1}cur=o}return cur}
function ero(mask,W,H,r){let cur=mask;for(let n=0;n<r;n++){const o=new Uint8Array(W*H);for(let y=1;y<H-1;y++)for(let x=1;x<W-1;x++){const i=y*W+x;if(cur[i]&&cur[i-1]&&cur[i+1]&&cur[i-W]&&cur[i+W]&&cur[i-W-1]&&cur[i-W+1]&&cur[i+W-1]&&cur[i+W+1])o[i]=1}cur=o}return cur}
function comps(mask,W,H,minA){const lab=new Int32Array(W*H),out=[];let id=0;const st=new Int32Array(W*H);
 for(let s=0;s<W*H;s++){if(!mask[s]||lab[s])continue;id++;let sp=0,n=0,x0=1e9,y0=1e9,x1=-1,y1=-1;st[sp++]=s;lab[s]=id;
  while(sp){const q=st[--sp],qx=q%W,qy=(q/W)|0;n++;if(qx<x0)x0=qx;if(qx>x1)x1=qx;if(qy<y0)y0=qy;if(qy>y1)y1=qy;
   for(let dy=-1;dy<=1;dy++){const yy=qy+dy;if(yy<0||yy>=H)continue;for(let dx=-1;dx<=1;dx++){const xx=qx+dx;if(xx<0||xx>=W)continue;const o=yy*W+xx;if(mask[o]&&!lab[o]){lab[o]=id;st[sp++]=o}}}}
  if(n>=minA)out.push({id,n,x0,y0,x1,y1})}
 return{lab,list:out}}
function polyMask(poly,W,H,ox,oy){const c=cvs(W,H),g=c.getContext('2d');g.fillStyle='#000';g.beginPath();g.moveTo(ox+poly[0],oy+poly[1]);for(let q=2;q<poly.length;q+=2)g.lineTo(ox+poly[q],oy+poly[q+1]);g.closePath();g.fill();const d=g.getImageData(0,0,W,H).data,m=new Uint8Array(W*H);for(let i=0;i<W*H;i++)m[i]=d[i*4+3]>128?1:0;return m}
function headLine(P,c,d,k){ // the row (per column) above which nothing but the head layer is allowed: a number, or a polyline [x,y,...]
  if(k==='a'&&P&&P.hc!=null)return P.hc;
  const sn=OUTD.sneck&&OUTD.sneck[c]?OUTD.sneck[c][d]:null;if(sn!=null)return sn;
  return OUTD.neck&&OUTD.neck[c]!=null?OUTD.neck[c]:null}
function rowAt(hc,x,ox){if(hc==null)return -1;if(typeof hc==='number')return hc;let best=hc[1];for(let q=0;q<hc.length;q+=2){if(hc[q]<=x-ox)best=hc[q+1];else break}return best}
async function state(c,it,mode,k){
  const sig=it?sigOf(c,it):'';const d=HATI[k];let Dimg,Bimg,px=0,pt=0,W,H,dsx=0,bsx=0,FW;
  if(mode==='a'){Dimg=await build(c,'a',d,sig);Bimg=await HAT.ld(rsv(AS.anim[c][d]));const pd=HAT.padPx(c,'a',sig);px=pd[0];pt=pd[1];W=Bimg.naturalWidth;H=Bimg.naturalHeight;FW=W}
  else{Bimg=await HAT.ld(rsv(SITD.atl[c]));FW=Bimg.naturalWidth/8;H=Bimg.naturalHeight;W=FW;const pd=HAT.padPx(c,'t',sig);px=pd[0];pt=pd[1];const ck=c+'|'+sig;if(!CACHE[ck])CACHE[ck]=await build(c,'t',null,sig);Dimg=CACHE[ck];dsx=k*(FW+2*px);bsx=k*FW}
  const DW=FW+2*px,DH=H+pt;
  const Dd=pix(Dimg,dsx,0,DW,DH,0,0,DW,DH),Bd=pix(Bimg,bsx,0,FW,H,px,pt,DW,DH);
  const n=DW*DH,M=new Uint8Array(n),Bm=new Uint8Array(n),Dm=new Uint8Array(n);let nM=0,x0=1e9,y0=1e9,x1=-1,y1=-1,nBody=0;
  for(let i=0;i<n;i++){const a=i*4;Bm[i]=Bd[a+3]>20?1:0;Dm[i]=Dd[a+3]>20?1:0;nBody+=Bm[i];
   // both pictures composited on mid gray, so that antialiased edge pixels (un-premultiply noise) do not count as changes
   const da=Dd[a+3]/255,ba=Bd[a+3]/255;
   const df=Math.abs(Dd[a]*da-Bd[a]*ba+128*(ba-da))+Math.abs(Dd[a+1]*da-Bd[a+1]*ba+128*(ba-da))+Math.abs(Dd[a+2]*da-Bd[a+2]*ba+128*(ba-da));
   if(df>45){M[i]=1;nM++;const x=i%DW,y=(i/DW)|0;if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y}}
  // opening: erode 2, dilate 2 -> thin antialiasing outlines disappear, garment blobs stay
  {const O=dil(ero(M,DW,DH,2),DW,DH,2);for(let i=0;i<n;i++)M[i]=M[i]&&O[i]?1:0;nM=0;x0=1e9;y0=1e9;x1=-1;y1=-1;for(let i=0;i<n;i++)if(M[i]){nM++;const x=i%DW,y=(i/DW)|0;if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y}}
  const r={c,it,mode,k,d,DW,DH,px,pt,nBody,nM,bbox:nM?[x0-px,y0-pt,x1-x0+1,y1-y0+1]:null};window.__AU_last={Dd,Bd,M,Bm,Dm,DW,DH,px,pt};
  if(!nM)return r;
  // body bbox (frame coordinates), pixels added outside / lost from the base body, new enclosed gaps (holes) that the clothes make
  {let bx0=1e9,by0=1e9,bx1=-1,by1=-1,added=0,lost=0;for(let i=0;i<n;i++){const x=i%DW,y=(i/DW)|0;if(Bm[i]){if(x<bx0)bx0=x;if(x>bx1)bx1=x;if(y<by0)by0=y;if(y>by1)by1=y}if(Dm[i]&&!Bm[i])added++;if(Bm[i]&&!Dm[i])lost++}
   r.bodyBB=[bx0-px,by0-pt,bx1-bx0+1,by1-by0+1];r.added=added;r.lost=lost;
   const enc=(m)=>{const o=new Uint8Array(n),st=new Int32Array(n);let sp=0;const pu=i=>{if(!m[i]&&!o[i]){o[i]=1;st[sp++]=i}};for(let x=0;x<DW;x++){pu(x);pu((DH-1)*DW+x)}for(let y=0;y<DH;y++){pu(y*DW);pu(y*DW+DW-1)}
    while(sp){const i=st[--sp],x=i%DW,y=(i/DW)|0;if(x>0)pu(i-1);if(x<DW-1)pu(i+1);if(y>0)pu(i-DW);if(y<DH-1)pu(i+DW)}let h=0;for(let i=0;i<n;i++)if(!m[i]&&!o[i])h++;return h};
   r.holesB=enc(Bm);r.holesD=enc(Dm)}
  const Bd2=dil(Bm,DW,DH,2);let out=0,edge=0,touch=0,above=0,armHit=0,armArea=0;
  // a garment that is cut by the border of the picture has a HARD edge there (opaque fabric, alpha >= 235: the cape and the star shirt of the earth girl in v210 had 30-125 such pixels); soft (anti-aliased) pixels that only touch the border are the round top of a button (the cap of the element: alpha < 225): they are counted apart (touch) and are not a cut
  for(let i=0;i<n;i++)if(M[i]){const x=i%DW,y=(i/DW)|0;if(!Bd2[i])out++;if(x===0||y===0||x===DW-1||y===DH-1){if(Dd[i*4+3]>=235)edge++;else touch++}}
  r.out=out;r.outFrac=out/nM;r.edge=edge;r.touch=touch;
  // floating pieces: components of the dressed picture that lie entirely in the changed area
  const cc=comps(dil(Dm,DW,DH,1),DW,DH,25);let fl=0,flA=0;
  for(const q of cc.list){let all=0,tot=0;for(let y=q.y0;y<=q.y1;y++)for(let x=q.x0;x<=q.x1;x++){const i=y*DW+x;if(cc.lab[i]===q.id&&Dm[i]){tot++;if(M[i])all++}}if(tot&&all/tot>.97){fl++;flA+=tot}}
  r.float=fl;r.floatA=flA;
  // head layer and arms (standing only: the polygons exist only there)
  const P=mode==='a'&&OUTD.prt&&OUTD.prt[c]?OUTD.prt[c][d]:null;
  const multi=/[:+]/.test(it),slot=multi?null:OUTD.slot[it]||(it==='hat'?'cap':null);
  if(!multi&&!(slot==='cap'||slot==='hand')){const hc=headLine(P,c,d,mode);if(hc!=null){for(let i=0;i<n;i++)if(M[i]){const x=i%DW,y=(i/DW)|0;if(y-pt<rowAt(hc,x,px)-1)above++}}}
  r.above=above;
  if(P&&(slot==='shirt'||slot==='short')){const b=OUTD.pl[c][it].a[k],PC=OUTD.pc&&OUTD.pc[it]&&OUTD.pc[it][c];
   const y0a=slot==='shirt'?b[1]+(PC?PC.e[k]:HAT.SE)*b[3]:b[1];
   for(const key of ['A','B']){if(!P[key])continue;const pm=polyMask(P[key],DW,DH,px,pt);for(let i=0;i<n;i++)if(pm[i]){const y=(i/DW)|0;if(y-pt>=y0a+4){armArea++;if(M[i])armHit++}}}
   r.armArea=armArea;r.armHit=armHit;r.y0=Math.round(y0a)}
  // skin showing through the middle of the garment (shirt / shorts): body pixels of the central strip of ITS OWN box that were not changed
  if((slot==='shirt'||slot==='short')){const bx=mode==='a'?OUTD.pl[c][it].a[k]:null;
   if(bx&&typeof bx[0]==='number'){const xs=Math.round(bx[0]+bx[2]*.3),xe=Math.round(bx[0]+bx[2]*.7),ys=Math.round(bx[1]+bx[3]*.35),ye=Math.round(bx[1]+bx[3]*.65);let tot=0,un=0;
    for(let y=ys;y<=ye;y++)for(let x=xs;x<=xe;x++){const i=(y+pt)*DW+(x+px);if(i>=0&&i<n&&Bm[i]){tot++;if(!M[i])un++}}
    r.skin=tot?un/tot:0}}
  return r}
async function run(c,it,mode){const out=[];for(let k=0;k<8;k++)out.push(await state(c,it,mode,k));return out}
/* data checks: the scale of every box of the item against its picture (an item with its own pictures per character: OUTD.pc) */
function data(c,it){const o=[];const b=OUTD.pl[c][it];
  for(const mode of['a','t']){const L=mode==='a'?b.a:b.t;if(!L)continue;
   for(let k=0;k<8;k++){const bx=L[k];if(!bx||!bx.length||Array.isArray(bx[0])){o.push({c,it,mode,k,box:bx&&bx.length?'multi':null});continue}
    const PC=OUTD.pc&&OUTD.pc[it]&&OUTD.pc[it][c];const s=PC?(mode==='t'?PC.t[k]:PC.a[k]):OUTD.src[it][k];
    if(!s){o.push({c,it,mode,k,box:bx.slice(0,4),src:null});continue}
    o.push({c,it,mode,k,box:bx.slice(0,4),src:s.slice(0,4),sx:bx[2]/s[2],sy:bx[3]/s[3]})}}
  return o}

/* debug picture: base | dressed | marks (red = changed, magenta = changed outside the body, yellow = changed above the head line) */
async function viz(c,it,mode,k,sc){const r=await state(c,it,mode,k);const L=window.__AU_last,{Dd,Bd,M,Bm,DW,DH,px,pt}=L;sc=sc||2;
 const out=cvs(DW*3*sc+8,DH*sc),g=out.getContext('2d');g.fillStyle='#c8cadf';g.fillRect(0,0,out.width,out.height);
 const put=(data,ox,fn)=>{const t=cvs(DW,DH),tg=t.getContext('2d'),im=tg.createImageData(DW,DH);for(let i=0;i<DW*DH;i++){const a=i*4;if(fn){const o=fn(i,a);im.data[a]=o[0];im.data[a+1]=o[1];im.data[a+2]=o[2];im.data[a+3]=o[3]}else{im.data[a]=data[a];im.data[a+1]=data[a+1];im.data[a+2]=data[a+2];im.data[a+3]=data[a+3]}}tg.putImageData(im,0,0);g.imageSmoothingEnabled=false;g.drawImage(t,0,0,DW,DH,ox,0,DW*sc,DH*sc)};
 put(Bd,0);put(Dd,DW*sc+4);
 const P=mode==='a'&&OUTD.prt&&OUTD.prt[c]?OUTD.prt[c][r.d]:null;const slot=OUTD.slot[it]||(it==='hat'?'cap':null);const hc=headLine(P,c,r.d,mode);
 const B2=dil(L.Bm,DW,DH,2);
 put(null,2*(DW*sc+4),(i,a)=>{const x=i%DW,y=(i/DW)|0;if(M[i]){if(hc!=null&&!(slot==='cap'||slot==='hand')&&y-pt<rowAt(hc,x,px)-1)return[255,230,0,255];if(!B2[i])return[255,0,200,255];return[255,60,60,255]}
   if(L.Bm[i])return[Bd[a],Bd[a+1],Bd[a+2],110];return[0,0,0,0]});
 return out.toDataURL('image/png')}
function reset(){for(const k in CACHE)delete CACHE[k]}      // forget the seated pictures that were made (after an exception was switched or a box was edited)
return{state,run,data,ld,viz,reset}})();
