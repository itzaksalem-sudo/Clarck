/* Anchor points of the 8 characters: every pose (a = standing, t = seated) and every view (8), measured on the pictures of the game itself.
   window.__ANC.all() -> { c: { a: [8 x state], t: [8 x state] } }   state = { W, H, top, bot, x0, x1, head, neck, shL, shR, elL, elR, hdL, hdR, chest, waist, pelvis, knL, knR, anL, anR, ftL, ftR, back, conf }
   Points are [x, y] in the frame of the character (341 x 530; the water girl 460 x 530), L / R = left / right in the PICTURE (not of the character).
   conf: 'm' = measured on the picture (silhouette / arm polygons / head line), 'r' = read from the reference fit of the items, 'e' = estimated (a proportion of measured points) */
window.__ANC=(()=>{
const cvs=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
const ri=v=>Math.round(v);
async function maskOf(img,sx,w,H){const c=cvs(w,H),g=c.getContext('2d',{willReadFrequently:true});g.drawImage(img,sx,0,w,H,0,0,w,H);const d=g.getImageData(0,0,w,H).data,m=new Uint8Array(w*H);for(let i=0;i<w*H;i++)m[i]=d[i*4+3]>40?1:0;return m}
function polyMask(poly,W,H){const c=cvs(W,H),g=c.getContext('2d');g.fillStyle='#000';g.beginPath();g.moveTo(poly[0],poly[1]);for(let q=2;q<poly.length;q+=2)g.lineTo(poly[q],poly[q+1]);g.closePath();g.fill();const d=g.getImageData(0,0,W,H).data,m=new Uint8Array(W*H);for(let i=0;i<W*H;i++)m[i]=d[i*4+3]>128?1:0;return m}
function grow(m,W,H,r){let cur=m;for(let n=0;n<r;n++){const o=new Uint8Array(W*H);for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=y*W+x;if(cur[i]||(x>0&&cur[i-1])||(x<W-1&&cur[i+1])||(y>0&&cur[i-W])||(y<H-1&&cur[i+W]))o[i]=1}cur=o}return cur}
function ext(m,W,y,x0,x1){x0=x0==null?0:x0;x1=x1==null?W-1:x1;let l=-1,r=-1;for(let x=Math.max(0,x0);x<=Math.min(W-1,x1);x++)if(m[y*W+x]){if(l<0)l=x;r=x}return l<0?null:[l,r]}
function runs(m,W,y,gap){const o=[];let l=-1,r=-1;for(let x=0;x<W;x++){if(m[y*W+x]){if(l<0){l=x;r=x}else if(x-r<=gap)r=x;else{o.push([l,r]);l=x;r=x}}}if(l>=0)o.push([l,r]);return o}
function midOf(m,W,ya,yb,x0,x1){let s=0,n=0;for(let y=ya;y<=yb;y++){const e=ext(m,W,y,x0,x1);if(e){s+=(e[0]+e[1])/2;n++}}return n?s/n:null}
function armInfo(poly,hand,W,H){ // shoulder (top of the polygon), elbow (half way down the centre line), hand (circle)
  let y0=1e9;for(let q=1;q<poly.length;q+=2)if(poly[q]<y0)y0=poly[q];
  let sx=0,sy=0,n=0;for(let q=0;q<poly.length;q+=2)if(poly[q+1]<=y0+10){sx+=poly[q];sy+=poly[q+1];n++}
  const sh=[sx/n,sy/n],pm=polyMask(poly,W,H),hd=hand?[hand[0],hand[1]]:null,ye=hd?sh[1]+(hd[1]-sh[1])*.5:sh[1]+60;
  let ex=midOf(pm,W,ri(ye)-2,ri(ye)+2);if(ex==null)ex=hd?(sh[0]+hd[0])/2:sh[0];
  return{sh,el:[ex,ye],hd:hd?[hd[0],hd[1],hand[2]]:null}}
function hcRow(hc){if(typeof hc==='number')return hc;if(!hc||!hc.length)return null;let m=1e9;for(let q=1;q<hc.length;q+=2)if(hc[q]<m)m=hc[q];return m}   // a head line that is a polyline (the water girl from behind): its highest row
function nb(a){return a?a.map(v=>typeof v==='number'?ri(v):v):a}
async function standing(c,k){
  const d=HATI[k],img=await HAT.ld(rsv(AS.anim[c][d])),W=img.naturalWidth,H=img.naturalHeight,S=await maskOf(img,0,W,H),P=OUTD.prt[c][d],o={W,H,conf:{}};
  let top=-1,bot=-1,x0=1e9,x1=-1;for(let y=0;y<H;y++){const e=ext(S,W,y);if(e){if(top<0)top=y;bot=y;if(e[0]<x0)x0=e[0];if(e[1]>x1)x1=e[1]}}
  o.top=top;o.bot=bot;o.x0=x0;o.x1=x1;
  const hc=hcRow(P.hc),AM=new Uint8Array(W*H);
  for(const key of['A','B'])if(P[key]){const pm=polyMask(P[key],W,H);for(let i=0;i<W*H;i++)if(pm[i])AM[i]=1}
  const AMg=grow(AM,W,H,2),T=new Uint8Array(W*H);for(let i=0;i<W*H;i++)T[i]=S[i]&&!AMg[i]?1:0;
  // head: the picture above the head line
  let hx0=1e9,hx1=-1;for(let y=top;y<hc;y++){const e=ext(S,W,y);if(e){if(e[0]<hx0)hx0=e[0];if(e[1]>hx1)hx1=e[1]}}
  o.head=[(hx0+hx1)/2,(top+hc)/2,hx1-hx0,hc-top];o.conf.head='m';
  const nx=midOf(T,W,hc,hc+8);o.neck=[nx==null?(hx0+hx1)/2:nx,hc];o.conf.neck='m';
  // arms
  const A=P.A?armInfo(P.A,P.HA,W,H):null,B=P.B?armInfo(P.B,P.HB,W,H):null;
  // left / right of the PICTURE
  let L=A,R=B;if(A&&B&&A.sh[0]>B.sh[0]){L=B;R=A}
  if(A&&!B){ if(A.sh[0]<o.neck[0]){L=A;R=null}else{L=null;R=A} } if(B&&!A){ if(B.sh[0]<o.neck[0]){L=B;R=null}else{L=null;R=B} }
  o.shL=L?L.sh:null;o.shR=R?R.sh:null;o.elL=L?L.el:null;o.elR=R?R.el:null;o.hdL=L?L.hd:null;o.hdR=R?R.hd:null;o.conf.arms='m';
  // waist (the top of the shorts of the reference fit) - 'r'
  const sb=OUTD.pl[c].shorts_light.a[k],e4=Array.isArray(sb[4])?sb[4]:null;
  const wy=sb[1];o.waist=e4?[(e4[0]+e4[1])/2,wy,e4[1]-e4[0]]:[sb[0]+sb[2]/2,wy,sb[2]];o.conf.waist='r';
  o.chest=[o.neck[0],hc+(wy-hc)*.38];o.conf.chest='e';
  {const e1=ext(T,W,ri(o.chest[1])),e2=ext(T,W,wy+2);o.chest[2]=e1?e1[1]-e1[0]+1:0;o.chest[3]=e1?(e1[0]+e1[1])/2:o.chest[0];o.waist[3]=e2?e2[1]-e2[0]+1:0;o.waist[4]=e2?(e2[0]+e2[1])/2:o.waist[0]}
  // the crotch: the first row under the waist where the legs of the picture part (front and back views); otherwise a proportion
  let cr=-1;for(let y=wy+8;y<bot-30;y++){const r=runs(T,W,y,2).filter(q=>q[1]-q[0]>=8);if(r.length>=2){cr=y;break}}
  o.conf.pelvis=cr>0?'m':'e';if(cr<0)cr=ri(wy+(bot-wy)*.3);
  o.pelvis=[o.waist[0],cr];
  // ankles: the row where the shoes of the reference fit cut the legs
  const ye=OUTD.pl[c].sneakers.a[k][4]||ri(bot-(bot-wy)*.2);o.conf.ankle='r';
  const legC=y=>{const r=runs(T,W,y,2).filter(q=>q[1]-q[0]>=6);if(r.length>=2)return[(r[0][0]+r[0][1])/2,(r[r.length-1][0]+r[r.length-1][1])/2];if(r.length===1){const m=(r[0][0]+r[0][1])/2,w=r[0][1]-r[0][0];return w>60?[r[0][0]+w*.25,r[0][0]+w*.75]:[m,m]}return[o.neck[0],o.neck[0]]};
  const ac=legC(ye-2);o.anL=[ac[0],ye];o.anR=[ac[1],ye];
  const ky=ri((cr+ye)/2),kc=legC(ky);o.knL=[kc[0],ky];o.knR=[kc[1],ky];o.conf.knee='e';
  // feet: the runs on the lowest rows of the picture
  const fr=runs(S,W,bot-10,3).filter(q=>q[1]-q[0]>=8);
  if(fr.length>=2){o.ftL=[(fr[0][0]+fr[0][1])/2,bot-8];o.ftR=[(fr[fr.length-1][0]+fr[fr.length-1][1])/2,bot-8]}
  else if(fr.length===1){const w=fr[0][1]-fr[0][0],m=(fr[0][0]+fr[0][1])/2;if(w>90){o.ftL=[fr[0][0]+w*.25,bot-8];o.ftR=[fr[0][0]+w*.75,bot-8]}else{o.ftL=[m,bot-8];o.ftR=[m,bot-8]}}
  else{o.ftL=o.ftR=[o.neck[0],bot-8]}
  o.conf.feet='m';
  // back: the line of the back at the height of the chest
  const cy=ri(o.chest[1]),e=ext(T,W,cy);
  if(d==='r')o.back=[e?e[0]:o.neck[0],cy,'L'];else if(d==='l')o.back=[e?e[1]:o.neck[0],cy,'R'];else if(d==='u'||d==='ur'||d==='ul')o.back=[o.neck[0],cy,'F'];else o.back=[o.neck[0],cy,'B'];
  o.conf.back='m';
  for(const key of['head','neck','shL','shR','elL','elR','hdL','hdR','chest','waist','pelvis','knL','knR','anL','anR','ftL','ftR'])o[key]=nb(o[key]);
  return o}
async function seated(c,k,img){
  const d=HATI[k],H=img.naturalHeight,FW=img.naturalWidth/8,S=await maskOf(img,k*FW,FW,H),o={W:FW,H,conf:{}};
  let top=-1,bot=-1,x0=1e9,x1=-1;for(let y=0;y<H;y++){const e=ext(S,FW,y);if(e){if(top<0)top=y;bot=y;if(e[0]<x0)x0=e[0];if(e[1]>x1)x1=e[1]}}
  const hc=(OUTD.sneck&&OUTD.sneck[c]&&OUTD.sneck[c][d]!=null)?hcRow(OUTD.sneck[c][d]):OUTD.neck[c],chin=null;   // the head line the engine really uses on the seated pictures (the collar of the water / earth girl hangs from the chin: OUTD.sneck)
  o.top=top;o.bot=bot;o.x0=x0;o.x1=x1;
  let hx0=1e9,hx1=-1;for(let y=top;y<hc;y++){const e=ext(S,FW,y);if(e){if(e[0]<hx0)hx0=e[0];if(e[1]>hx1)hx1=e[1]}}
  o.head=[(hx0+hx1)/2,(top+(chin||hc))/2,hx1-hx0,(chin||hc)-top];o.conf.head='m';o.chin=chin==null?null:[(hx0+hx1)/2,chin];
  const nx=midOf(S,FW,hc,hc+8);o.neck=[nx==null?(hx0+hx1)/2:nx,hc];o.conf.neck='m';
  // shoulders: the top corners of the shirt of the reference fit
  const sh=OUTD.pl[c].tshirt_star.t[k];
  if(sh[4]==='s'){const p=sh[5];o.shL=[p[0],p[1]];o.shR=[p[2],p[3]];if(d==='r'){o.shR=null}else if(d==='l'){o.shL=null}}
  else{o.shL=[sh[0]+sh[2]*.14,sh[1]+sh[3]*.1];o.shR=[sh[0]+sh[2]*.86,sh[1]+sh[3]*.1]}
  o.conf.arms='r';
  // hands: the grip of the hammer (seated) when it has one
  const hm=OUTD.pl[c].hammer&&OUTD.pl[c].hammer.t&&OUTD.pl[c].hammer.t[k];
  const hg=hm&&hm.length>7?[hm[6],hm[7],hm[8]||0]:null;
  o.hdL=null;o.hdR=null;if(hg){if(d==='l')o.hdL=hg;else o.hdR=hg}
  o.elL=o.shL&&o.hdL?[(o.shL[0]+o.hdL[0])/2,(o.shL[1]+o.hdL[1])/2]:null;o.elR=o.shR&&o.hdR?[(o.shR[0]+o.hdR[0])/2,(o.shR[1]+o.hdR[1])/2]:null;
  // lap: the shorts of the reference fit
  const sb=OUTD.pl[c].shorts_light.t[k];
  o.waist=[sb[0]+sb[2]/2,sb[1],sb[2]];o.conf.waist='r';
  o.chest=[o.neck[0],hc+(sb[1]-hc)*.35];o.conf.chest='e';
  {const e1=ext(S,FW,ri(o.chest[1]));o.chest[2]=e1?e1[1]-e1[0]+1:0;o.chest[3]=e1?(e1[0]+e1[1])/2:o.chest[0];const e2=ext(S,FW,ri(sb[1])+2);o.waist[3]=e2?e2[1]-e2[0]+1:0;o.waist[4]=e2?(e2[0]+e2[1])/2:o.waist[0]}
  o.pelvis=[sb[0]+sb[2]/2,sb[1]+sb[3]*.5];o.conf.pelvis='e';
  const rot=sb[6]||0;
  if(rot){const fwd=rot<0?sb[0]+sb[2]:sb[0];o.knL=[fwd,sb[1]+sb[3]*.5];o.knR=o.knL}else{o.knL=[sb[0]+sb[2]*.08,sb[1]+sb[3]*.8];o.knR=[sb[0]+sb[2]*.92,sb[1]+sb[3]*.8]}
  o.conf.knee='e';
  const sn=OUTD.pl[c].sneakers.t[k]; // [[x,y,w,h,f0,f1],...] one box per foot
  if(sn.length){const fc=sn.map(q=>[q[0]+q[2]/2,q[1]+q[3]/2]).sort((p,q)=>p[0]-q[0]);
   o.ftL=fc[0];o.ftR=fc[fc.length-1];o.anL=[o.ftL[0],o.ftL[1]-sn[0][3]*.35];o.anR=[o.ftR[0],o.ftR[1]-sn[sn.length-1][3]*.35];o.conf.ankle='r';o.conf.feet='r'}
  else{ // no shoes shown on this view (the feet are hidden): the lowest rows of the silhouette
   const e=ext(S,FW,bot-6)||[x0,x1],w=e[1]-e[0];o.ftL=[e[0]+w*.3,bot-10];o.ftR=[e[0]+w*.7,bot-10];o.anL=[o.ftL[0],o.ftL[1]-14];o.anR=[o.ftR[0],o.ftR[1]-14];o.conf.ankle='e';o.conf.feet='e'}
  const cy=ri(o.chest[1]),e=ext(S,FW,cy);
  if(d==='r')o.back=[e?e[0]:o.neck[0],cy,'L'];else if(d==='l')o.back=[e?e[1]:o.neck[0],cy,'R'];else if(d==='u'||d==='ur'||d==='ul')o.back=[o.neck[0],cy,'F'];else o.back=[o.neck[0],cy,'B'];
  o.conf.back='m';
  for(const key of['head','neck','chin','shL','shR','elL','elR','hdL','hdR','chest','waist','pelvis','knL','knR','anL','anR','ftL','ftR'])o[key]=nb(o[key]);
  return o}
async function all(){const out={};
  for(const c of CHS){out[c]={a:[],t:[]};const sa=await HAT.ld(rsv(SITD.atl[c]));
    for(let k=0;k<8;k++){out[c].a.push(await standing(c,k));out[c].t.push(await seated(c,k,sa))}}
  return out}
return{all,standing,seated}})();
