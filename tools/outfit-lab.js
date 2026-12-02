/* מעבדת לבוש (v211) – כלי פנימי של קלארק.
   הדף טוען את המשחק עצמו בתוך iframe מוסתר (אותו מנוע, אותם איורים – אין עותק של הקוד) ומשתמש ב-HAT / OUTD / OUTFIT שלו,
   ועל זה מציג: נקודות עיגון, תיבות פריטים, סדר שכבות, לפני/אחרי, מטריצת 16 מצבים, גיליון כל הדמויות, בדיקה גאומטרית ובדיקת פיקסלים לכל המצבים, שילובי לבוש, עורך תיבות ורישום פריט חדש. */
'use strict';
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const CH=['wb','wg','fb','fg','ab','ag','eb','eg'],ANG=['d','dr','r','ur','u','ul','l','dl'];
const CHN={wb:'ילד מים',wg:'ילדת מים',fb:'ילד אש',fg:'ילדת אש',ab:'ילד אוויר',ag:'ילדת אוויר',eb:'ילד אדמה',eg:'ילדת אדמה'};
const RULEN={'cut-top':'נחתך בקצה העליון של התמונה','cut-bottom':'נחתך בקצה התחתון של התמונה','cut-left':'נחתך בקצה השמאלי של התמונה','cut-right':'נחתך בקצה הימני של התמונה','stretch':'האיור מתוח / דחוס ביחס לפרופורציות שלו','soft':'האיור מוגדל יותר מדי (נראה רך)','hangs':'הבגד תלוי מתחת לגוף','grip':'האחיזה רחוקה מהיד','mirror':'לזווית ההפוכה תיבה בגודל אחר','jump':'שפת הבגד קופצת בין זוויות סמוכות','qjump':'חדות האיור קופצת בין זוויות סמוכות (הגדלה שונה)','no-anchors':'חסרים עוגנים','anchor-frame':'עוגן מחוץ למסגרת','anchor-order':'העוגנים לא בסדר הגוף','band:tn':'הקצה העליון רחוק מהצוואר מהרגיל','band:bw':'הקצה התחתון רחוק מהמותן מהרגיל','band:bb':'הקצה התחתון רחוק מתחתית הגוף מהרגיל','band:cx':'מרכז הפריט רחוק ממרכז הראש','band:wr':'רוחב הפריט ביחס לגוף חריג','band:ls':'הקצה השמאלי רחוק מהכתף','band:rs':'הקצה הימני רחוק מהכתף'};
const ruleN=r=>RULEN[r]||r;
const CATN={cap:'כובעים',scarf:'צעיפים',shirt:'חולצות',short:'מכנסיים',shoes:'נעליים',cape:'גב / גלימה',hand:'ביד'};
const CATORD=['cap','scarf','shirt','short','shoes','cape','hand'];
const ITN={tshirt_hammer:'חולצת הפטיש',tshirt_star:'חולצת כוכב',tshirt_squirrel:'חולצת הסנאי',shorts_light:'מכנסי ג׳ינס בהירים',shorts_dark:'מכנסי ג׳ינס כהים',cargo_navy:'מכנסי דגמ״ח',sneakers:'נעלי כוכבים',scarf:'צעיף היסודות',cape:'גלימת היסודות',crown:'כתר היסודות',cap_all:'כובע היסודות',hammer:'הפטיש',umbrella:'מטרייה',hat:'כובע המצחייה (לפי יסוד)',demo_shirt:'חולצה ארוכה (דמו)',demo_pack:'תיק גב (דמו)'};
const COL={cap:'#ff7ad9',scarf:'#ffd166',shirt:'#6ea8ff',short:'#4cd08c',shoes:'#ff9f6e',cape:'#b693ff',hand:'#ff6b6b'};
const ANCN=['head','neck','shL','shR','elL','elR','hdL','hdR','chest','waist','pelvis','knL','knR','anL','anR','ftL','ftR','back'];
const ANC2CONF={head:'head',neck:'neck',shL:'arms',shR:'arms',elL:'arms',elR:'arms',hdL:'arms',hdR:'arms',chest:'chest',waist:'waist',pelvis:'pelvis',knL:'knee',knR:'knee',anL:'ankle',anR:'ankle',ftL:'feet',ftR:'feet',back:'back'};
const CONFK=['head','neck','arms','waist','chest','pelvis','knee','ankle','feet','back'];
const CONFC={m:'#4cd08c',r:'#58a6ff',e:'#ffb347','-':'#888'};
const PRESETS=[
 {n:'סט ספורט',it:['tshirt_star','shorts_light','sneakers','cap_all']},
 {n:'סט חורף',it:['tshirt_hammer','cargo_navy','sneakers','scarf','cape']},
 {n:'סנאי',it:['tshirt_squirrel','shorts_dark','sneakers','crown']},
 {n:'גיבור עם פטיש',it:['tshirt_star','cargo_navy','sneakers','cape','hammer']},
 {n:'יום גשום',it:['tshirt_hammer','shorts_light','sneakers','scarf','umbrella']},
 {n:'כובע האלמנט',it:['tshirt_squirrel','shorts_dark','sneakers','hat','hammer']}];
let W=null,G={};
const S={c:'wb',m:'a',k:0,items:[],zoom:1.3,view:'after',scan:null,fixOn:[]};
let EPOCH=0,lock=Promise.resolve();
const RC=new Map();
function bump(){EPOCH++;RC.clear();try{G.AU&&G.AU.reset&&G.AU.reset()}catch(e){}}      // forget every picture that was made (a fix was switched, a box was edited, an item was registered)
const inState=(tag,fn)=>exclusive(async()=>{applyFixState(tag);return fn()});      // run fn with the exceptions of v211 on ('after') or all off ('before'): the boxes the engine reads are the ones of that state
const auArg=(c,items)=>items.length===1?items[0]:sigOf(c,items);      // what __AU.state wants: the name of one item ('hat' for the cap of the element) or a whole look
const st=(t,e)=>{const el=$('#st');el.textContent=t;el.classList.toggle('err',!!e)};
const exclusive=fn=>{const r=lock.then(fn,fn);lock=r.catch(()=>{});return r};
const loadImg=u=>new Promise((ok,no)=>{const m=new Image();m.onload=()=>ok(m);m.onerror=()=>no(new Error('img'));m.src=u});
const cvs=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};

/* ---------- the game inside the lab ---------- */
async function boot(){
  st('טוען את המשחק…');
  const old=$('#gameFrame');if(old)old.remove();
  const html=await (await fetch('../index.html?'+Date.now())).text();
  const inj='<base href="'+new URL('../',location.href).href+'"><script>window.__noacct=1;window.__lvKeep=1;window.__fxd={nolimit:1};window.requestAnimationFrame=function(){return 0};</script>';
  const f=document.createElement('iframe');f.id='gameFrame';f.style.cssText='position:fixed;left:-9999px;top:0;width:900px;height:700px;border:0';
  f.srcdoc=html.replace(/<head[^>]*>/i,m=>m+inj);document.body.appendChild(f);
  await new Promise(r=>f.onload=r);W=f.contentWindow;
  for(let i=0;i<150;i++){let ok=false;try{ok=W.eval('typeof OUTFIT!=="undefined"&&typeof HAT!=="undefined"&&typeof AS!=="undefined"&&typeof SITD!=="undefined"&&typeof rsv!=="undefined"')}catch(e){}if(ok)break;await sleep(200)}
  const ev=n=>W.eval(n);
  G={HAT:ev('HAT'),OUTD:ev('OUTD'),OUTFIT:ev('OUTFIT'),AS:ev('AS'),SITD:ev('SITD'),OSL:ev('OSL'),OSLOT:ev('OSLOT')};
  W.eval(await (await fetch('outfit-audit.js?'+Date.now())).text());G.AU=W.__AU;
  S.fixOn=G.OUTFIT.log.map(l=>l.on!==false);
  bump();
  buildItems();buildFixTable();st('מוכן — '+Object.keys(G.OUTD.slot).length+' פריטים, '+G.OUTFIT.log.length+' תיקוני v211, 8 דמויות × 16 מצבים');
  render();
}
function slotOf(it){return it==='hat'?'cap':G.OSLOT[G.OUTD.slot[it]]}
function catOf(it){return it==='hat'?'cap':G.OUTD.slot[it]}
function sigOf(c,items){const a=items.map(it=>({s:slotOf(it),id:it==='hat'?'hat_'+c[0]:'pz:'+it}));a.sort((p,q)=>G.OSL.indexOf(p.s)-G.OSL.indexOf(q.s));return a.map(p=>p.id).join('+')}
function applyFixState(tag){const L=G.OUTFIT.log;for(let i=0;i<L.length;i++){const want=tag==='before'?false:S.fixOn[i]!==false;if(L[i].on!==want)G.OUTFIT.set(i,want)}}

/* ---------- one picture of the character (cached) ---------- */
function frame(c,m,k,items,tag){
  const sig=sigOf(c,items),key=[tag,EPOCH,c,m,k,sig].join('|');
  if(RC.has(key))return RC.get(key);
  const p=exclusive(async()=>{
    applyFixState(tag);
    const HAT=G.HAT,d=ANG[k];let base,sx=0,w0,h0;
    if(m==='a'){base=await HAT.ld(W.rsv(G.AS.anim[c][d]));w0=base.naturalWidth;h0=base.naturalHeight}
    else{base=await HAT.ld(W.rsv(G.SITD.atl[c]));w0=base.naturalWidth/8;h0=base.naturalHeight;sx=k*w0}
    if(!sig){const cv=cvs(w0,h0);cv.getContext('2d').drawImage(base,sx,0,w0,h0,0,0,w0,h0);return{cv,bare:cv,px:0,pt:0,W:w0,H:h0,DW:w0,DH:h0,sig}}
    const u=await HAT.P(c,m,m==='a'?d:null,sig);if(!u)throw new Error('אין תמונה מולבשת ('+sig+')');
    const im=await loadImg(u),pd=HAT.padPx(c,m,sig),px=pd[0],pt=pd[1],DW=w0+2*px,DH=h0+pt,cv=cvs(DW,DH);
    cv.getContext('2d').drawImage(im,m==='a'?0:k*DW,0,DW,DH,0,0,DW,DH);
    const bare=cvs(DW,DH);bare.getContext('2d').drawImage(base,sx,0,w0,h0,px,pt,w0,h0);
    return{cv,bare,px,pt,W:w0,H:h0,DW,DH,sig}});
  RC.set(key,p);return p}

/* ---------- drawing of a state with its overlays ---------- */
function layers(c,m,k,sig){
  const HAT=G.HAT,O=G.OUTD,pr=HAT.parts(c,sig)||[],has=s=>pr.find(p=>p.s===s),cape=has('back'),cap=has('cap'),hand=has('hand'),sho=has('shoes'),sh=has('shirt'),pn=has('pants'),sc=has('neck');
  const d=ANG[k],P=m==='a'&&O.prt&&O.prt[c]?O.prt[c][d]:null,hf=hand&&m==='a'?O.pl[c][hand.it].a[k][4]:1,hb=!!hand&&hf!==1,sp=hf===2,hr=!!hand&&hand.it==='hammer'&&hf!==2&&m==='a'&&!!O.hfront&&O.hfront.indexOf(c)>=0;
  const bk=!!cape&&G.OUTFIT.lay(cape.it,m,k)==='b',nm=p=>ITN[p.it||'hat']||p.id,L=[];
  if(cap&&!cap.it)L.push('שיער: עותק של הדמות, חתוך סביב כובע האלמנט');
  if(bk)L.push('מאחורי הגוף: '+nm(cape));
  if(hb&&!hr)L.push('פריט ביד – מאחורי הגוף: '+nm(hand));
  L.push('הגוף והשיער (תמונת הדמות)'+(sho&&m==='a'?' – הכפות נחתכות בשורה '+O.pl[c][sho.it].a[k][4]+' (הנעליים הן הכפות)':''));
  for(const s of['pants','shoes','shirt']){const p=has(s);if(p)L.push({pants:'מכנסיים',shoes:'נעליים',shirt:'חולצה'}[s]+': '+nm(p))}
  if(P&&(sh||pn))L.push('הזרועות מצוירות שוב מעל, מתחת לקצה השרוול');
  if(cape&&!bk)L.push('מלפני הגוף: '+nm(cape));
  if(sc)L.push('צעיף: '+nm(sc));
  if(hand&&(!hb||sp)&&!hr)L.push('פריט ביד – '+(sp?'הקרס מלפנים: ':'מלפני הגוף: ')+nm(hand));
  if(P){if(sh||sc||cape||(hand&&hf===1&&!hr))L.push('שכבת הראש (השיער הקדמי) מעל הבגדים');if(hr)L.push('פטיש מעל השיער');if(hand&&hf!==0)L.push('היד הקדמית מעל הפריט')}
  else if(O.neck&&O.neck[c]){const sn=O.sneck&&O.sneck[c]?O.sneck[c][ANG[k]]:null;if(sc||cape||(sh&&sn!=null))L.push('שכבת הראש (קו הסנטר) מעל הבגדים')}
  if(cap)L.push('כובע – השכבה האחרונה: '+nm(cap));
  return L}
function drawOverlay(g,c,m,k,items,z,ox,oy,F,ov){
  const A=G.OUTFIT.anc(c,m,k),Wd=F.W;
  g.save();g.lineWidth=1;g.strokeStyle='#ffffff55';g.setLineDash([4,3]);g.strokeRect(ox+.5,oy+.5,Wd*z,F.H*z);g.setLineDash([]);   // the frame of the picture
  if(A&&ov.body){g.strokeStyle='#ffffff99';g.setLineDash([6,4]);g.strokeRect(ox+A.x0*z,oy+A.top*z,(A.x1-A.x0)*z,(A.bot-A.top)*z);g.setLineDash([])}
  if(A&&ov.lines){const ln=(y,t,col)=>{g.strokeStyle=col;g.beginPath();g.moveTo(ox,oy+y*z);g.lineTo(ox+Wd*z,oy+y*z);g.stroke();g.fillStyle=col;g.font='10px sans-serif';g.fillText(t,ox+3,oy+y*z-2)};
    ln(A.neck[1],'neck','#7fd');ln(A.chest[1],'chest','#9bf');ln(A.waist[1],'waist','#fd7');ln(A.pelvis[1],'pelvis','#f9a');if(A.knL)ln(A.knL[1],'knee','#c9f');if(A.anL)ln(A.anL[1],'ankle','#9fc');ln(A.bot,'bottom','#fff')}
  if(ov.box)for(const it of items){if(it==='hat')continue;const raw=G.OUTFIT.raw(c,it,m,k);if(!raw)continue;const col=COL[catOf(it)]||'#fff';g.strokeStyle=col;g.fillStyle=col;g.lineWidth=1.6;g.font='11px sans-serif';
    if(Array.isArray(raw[0])){raw.forEach(q=>g.strokeRect(ox+q[0]*z,oy+q[1]*z,q[2]*z,q[3]*z))}
    else if(raw.length>7&&!Array.isArray(raw[4])){const gx=raw[6],gy=raw[7];g.save();g.translate(ox+gx*z,oy+gy*z);g.rotate(raw[5]*Math.PI/180);g.strokeRect((raw[0]-gx)*z,(raw[1]-gy)*z,raw[2]*z,raw[3]*z);g.restore();g.beginPath();g.arc(ox+gx*z,oy+gy*z,5,0,7);g.stroke();g.fillText('grip',ox+gx*z+7,oy+gy*z)}
    else{g.strokeRect(ox+raw[0]*z,oy+raw[1]*z,raw[2]*z,raw[3]*z);
     if(raw[4]==='s'&&raw[5]){g.setLineDash([3,3]);g.beginPath();g.moveTo(ox+raw[5][0]*z,oy+raw[5][1]*z);for(let q=2;q<raw[5].length;q+=2)g.lineTo(ox+raw[5][q]*z,oy+raw[5][q+1]*z);g.closePath();g.stroke();g.setLineDash([])}
     if(Array.isArray(raw[4])){const e=raw[4];g.setLineDash([3,3]);g.beginPath();g.moveTo(ox+e[0]*z,oy+raw[1]*z);g.lineTo(ox+e[1]*z,oy+raw[1]*z);g.lineTo(ox+e[3]*z,oy+(raw[1]+raw[3])*z);g.lineTo(ox+e[2]*z,oy+(raw[1]+raw[3])*z);g.closePath();g.stroke();g.setLineDash([])}}
    const bb=G.OUTFIT.box(c,it,m,k);if(bb){g.fillStyle=col;g.fillText((ITN[it]||it),ox+bb[0]*z+3,oy+bb[1]*z+12)}}
  if(A&&ov.anc){const conf=A.conf||'';g.font='10px sans-serif';
    for(const n of ANCN){const p=A[n];if(!p)continue;const ck=conf[CONFK.indexOf(ANC2CONF[n])]||'-',col=CONFC[ck]||'#888',x=ox+p[0]*z,y=oy+p[1]*z;
      g.strokeStyle=col;g.fillStyle=col;if((n==='hdL'||n==='hdR')&&p[2]){g.beginPath();g.arc(x,y,p[2]*z,0,7);g.globalAlpha=.5;g.stroke();g.globalAlpha=1}
      g.beginPath();g.arc(x,y,3.4,0,7);g.fill();g.fillStyle='#fff';g.fillText(n,x+5,y-3)}
    if(A.head){g.strokeStyle='#7fd';g.setLineDash([2,3]);g.strokeRect(ox+(A.head[0]-A.head[2]/2)*z,oy+(A.head[1]-A.head[3]/2)*z,A.head[2]*z,A.head[3]*z);g.setLineDash([])}}
  g.restore()}
function paint(F,F0,c,m,k,items,z,mode){      // mode: 'pic' | 'before' | 'diff'
  const M=16,cw=Math.round(F.DW*z)+2*M,ch=Math.round(F.DH*z)+2*M,cv=cvs(cw,ch),g=cv.getContext('2d');
  g.fillStyle='#131723';g.fillRect(0,0,cw,ch);g.imageSmoothingQuality='high';
  const ox=M+F.px*z,oy=M+F.pt*z;
  if($('#oGhost').checked){g.drawImage(F.bare,M,M,F.DW*z,F.DH*z);g.globalAlpha=.6}
  if(mode==='diff'&&F0){const a=cvs(F.DW,F.DH),ga=a.getContext('2d');ga.drawImage(F.cv,0,0);const A=ga.getImageData(0,0,F.DW,F.DH),B=cvs(F.DW,F.DH);B.getContext('2d').drawImage(F0.cv,0,0,Math.min(F.DW,F0.DW),Math.min(F.DH,F0.DH));const Bd=B.getContext('2d').getImageData(0,0,F.DW,F.DH).data;
    let n=0;for(let i=0;i<A.data.length;i+=4){const d=Math.abs(A.data[i]-Bd[i])+Math.abs(A.data[i+1]-Bd[i+1])+Math.abs(A.data[i+2]-Bd[i+2])+Math.abs(A.data[i+3]-Bd[i+3]);if(d>24){A.data[i]=255;A.data[i+1]=60;A.data[i+2]=120;A.data[i+3]=255;n++}else{A.data[i+3]>>=2}}
    ga.putImageData(A,0,0);g.drawImage(a,M,M,F.DW*z,F.DH*z);g.globalAlpha=1;g.fillStyle='#ffb3b8';g.font='12px sans-serif';g.fillText(n?('הפרש: '+n+' פיקסלים'):'ללא הפרש',M,12)}
  else g.drawImage(F.cv,M,M,F.DW*z,F.DH*z);
  g.globalAlpha=1;
  drawOverlay(g,c,m,k,items,z,ox,oy,F,{anc:$('#oAnc').checked,box:$('#oBox').checked,body:$('#oBody').checked,lines:$('#oLines').checked});
  return cv}

/* ---------- the stage ---------- */
async function render(){
  if(!G.HAT)return;const my=++render.n;
  const {c,m,k,items}=S,z=S.zoom,box=$('#stageBox');
  try{
    const need=S.view==='both'?['after','before','diff']:[S.view];
    const Fa=await frame(c,m,k,items,'after'),Fb=need.some(v=>v==='before'||v==='diff')?await frame(c,m,k,items,'before'):null;
    if(my!==render.n)return;
    const out=[];
    for(const v of need){const lab={after:'אחרי (עם תיקוני v211)',before:'לפני (בלי תיקוני v211)',diff:'הפרש לפני/אחרי'}[v];
      const cv=await inState(v==='before'?'before':'after',()=>v==='before'?paint(Fb,null,c,m,k,items,z,'pic'):v==='diff'?paint(Fa,Fb,c,m,k,items,z,'diff'):paint(Fa,null,c,m,k,items,z,'pic'));      // the overlay shows the boxes of the state it is drawn on
      const w=document.createElement('div');w.innerHTML='<div class="muted" style="margin:2px 0 4px">'+lab+' — '+CHN[c]+' · '+(m==='a'?'עמידה':'ישיבה')+' · '+ANG[k]+'</div>';w.appendChild(cv);out.push(w)}
    if(my!==render.n)return;
    box.replaceChildren(...out);
    G.lastFrame=Fa;
    await inState('after',()=>info(Fa))}
  catch(e){box.textContent='שגיאה: '+e.message;st('שגיאה: '+e.message,1)}}
render.n=0;
function geoIssues(c,m,k,items){const o=[];for(const it of items)if(it!=='hat')o.push(...G.OUTFIT.check(c,it,m,k));return o}
function sevTag(s){return '<span class="tag s'+s+'">'+(s===2?'פגם':s===1?'לבדוק':'תקין')+'</span>'}
function info(F){
  const {c,m,k,items}=S,A=G.OUTFIT.anc(c,m,k),sig=F.sig;
  const geo=geoIssues(c,m,k,items);let h='';
  if(!items.length)h='<span class="muted">אין פריטים נבחרים</span>';
  else if(!geo.length&&!S.scan)h=sevTag(0)+' אין ממצאים גאומטריים (לחצו "סריקת פיקסלים" לבדיקה מלאה)';
  h+=geo.map(q=>'<div>'+sevTag(q.sev)+' <b>'+(ITN[q.it]||q.it)+'</b> · '+ruleN(q.rule)+' <span class="muted" dir="ltr">('+q.msg+')</span></div>').join('');
  if(S.scan&&S.scan.key===[c,m,k,sig].join('|'))h+=scanHtml(S.scan.r);
  $('#issues').innerHTML=h;
  $('#layers').innerHTML=sig?layers(c,m,k,sig).map(x=>'<li>'+x+'</li>').join(''):'<li>הגוף והשיער (תמונת הדמות)</li>';
  let t='<table><tr><th>נקודה</th><th>ערך</th><th>איך נמצאה</th></tr>';
  if(A){const conf=A.conf||'';for(const n of['top','bot','x0','x1',...ANCN]){const v=A[n];t+='<tr><td>'+n+'</td><td dir="ltr">'+(v==null?'<span class="muted">מוסתר</span>':JSON.stringify(v))+'</td><td>'+(ANC2CONF[n]?({m:'נמדד',r:'מההתאמה',e:'מוערך','-':'—'}[conf[CONFK.indexOf(ANC2CONF[n])]||'-']):'גוף')+'</td></tr>'}}
  $('#ancTbl').innerHTML=t+'</table>';
  $('#boxes').textContent=items.filter(i=>i!=='hat').map(it=>it+' = '+JSON.stringify(G.OUTFIT.raw(c,it,m,k))).join('\n')||'—';
  edInfo()}
function scanHtml(r){
  if(!r||!r.nM)return '<div>'+sevTag(0)+' סריקת פיקסלים: אין שינוי (הפריט לא מצויר במצב זה)</div>';
  const fl=[];if(r.edge>0)fl.push([2,'הבגד נחתך בקצה התמונה ('+r.edge+' פיקסלים על הגבול)']);if(r.float>0)fl.push([2,'חלקים צפים ('+r.float+')']);
  if(r.armArea&&r.armHit/r.armArea>.12)fl.push([1,'זרוע מכוסה ('+Math.round(100*r.armHit/r.armArea)+'%)']);if(r.skin>.15)fl.push([1,'עור חשוף בתוך הבגד ('+Math.round(100*r.skin)+'%)']);
  return '<div class="muted" style="margin-top:4px">סריקת פיקסלים: נוסף '+r.nM+' פיקסלים · bbox '+JSON.stringify(r.bbox)+' · מחוץ לגוף '+Math.round(100*r.outFrac)+'%</div>'+(fl.length?fl.map(f=>'<div>'+sevTag(f[0])+' '+f[1]+'</div>').join(''):'<div>'+sevTag(0)+' הסריקה לא מצאה חיתוך/חלקים צפים</div>')}
function flagsOf(r){const fl=[];if(!r||!r.nM)return fl;if(r.edge>0)fl.push({sev:2,msg:'edge '+r.edge});if(r.float>0)fl.push({sev:2,msg:'float '+r.float});if(r.armArea&&r.armHit/r.armArea>.12)fl.push({sev:1,msg:'arm '+Math.round(100*r.armHit/r.armArea)+'%'});if(r.skin>.15)fl.push({sev:1,msg:'skin '+Math.round(100*r.skin)+'%'});return fl}

/* ---------- controls ---------- */
function buildChars(){$('#chars').innerHTML=CH.map(c=>'<button data-c="'+c+'" title="'+CHN[c]+'">'+c+'</button>').join('');
  $('#angs').innerHTML=ANG.map((a,i)=>'<button data-k="'+i+'">'+a+'</button>').join('')}
function buildItems(){
  const by={};for(const it of Object.keys(G.OUTD.slot).concat(['hat'])){const cat=catOf(it);(by[cat]=by[cat]||[]).push(it)}
  $('#items').innerHTML=CATORD.filter(x=>by[x]).map(cat=>'<div class="muted" style="margin-top:6px">'+CATN[cat]+'</div>'+by[cat].map(it=>'<button data-it="'+it+'">'+(ITN[it]||it)+'<small>'+it+'</small></button>').join('')).join('');
  $('#preset').innerHTML='<option value="">שילובים מוכנים…</option>'+PRESETS.map((p,i)=>'<option value="'+i+'">'+p.n+'</option>').join('');
  $('#pxItems').innerHTML=Object.keys(G.OUTD.slot).concat(['hat']).map(it=>'<option value="'+it+'" selected>'+(ITN[it]||it)+'</option>').join('');
  $('#cbSel').innerHTML=PRESETS.map((p,i)=>'<option value="'+i+'">'+p.n+' ('+p.it.map(x=>ITN[x]||x).join(' + ')+')</option>').join('');
  sync()}
function sync(){
  $$('#chars button').forEach(b=>b.classList.toggle('on',b.dataset.c===S.c));
  $$('#poses button').forEach(b=>b.classList.toggle('on',b.dataset.m===S.m));
  $$('#angs button').forEach(b=>b.classList.toggle('on',+b.dataset.k===S.k));
  $$('#items button').forEach(b=>b.classList.toggle('on',S.items.includes(b.dataset.it)));
  $$('#modes button').forEach(b=>b.classList.toggle('on',b.dataset.v===S.view))}
function toggleItem(it){
  if(S.items.includes(it))S.items=S.items.filter(x=>x!==it);
  else{S.items=S.items.filter(x=>slotOf(x)!==slotOf(it));S.items.push(it)}
  sync();render()}
function selectState(c,m,k,items){if(c)S.c=c;if(m)S.m=m;if(k!=null)S.k=k;if(items)S.items=items.slice();sync();return render()}
function showTab(t){$$('#tabs button').forEach(b=>b.classList.toggle('on',b.dataset.t===t));$$('.tab').forEach(x=>x.classList.toggle('on',x.id==='t-'+t))}
function initUI(){
  buildChars();sync();
  $('#chars').onclick=e=>{const b=e.target.closest('button');if(b){S.c=b.dataset.c;sync();render()}};
  $('#poses').onclick=e=>{const b=e.target.closest('button');if(b){S.m=b.dataset.m;sync();render()}};
  $('#angs').onclick=e=>{const b=e.target.closest('button');if(b){S.k=+b.dataset.k;sync();render()}};
  $('#items').onclick=e=>{const b=e.target.closest('button');if(b)toggleItem(b.dataset.it)};
  $('#bClear').onclick=()=>{S.items=[];sync();render()};
  $('#preset').onchange=e=>{const p=PRESETS[+e.target.value];if(p){S.items=p.it.slice();sync();render()}};
  $('#modes').onclick=e=>{const b=e.target.closest('button');if(b){S.view=b.dataset.v;sync();render()}};
  $('#zoom').oninput=e=>{S.zoom=+e.target.value;render()};
  for(const id of['oAnc','oBox','oBody','oLines','oGhost'])$('#'+id).onchange=render;
  $('#tabs').onclick=e=>{const b=e.target.closest('button');if(b)showTab(b.dataset.t)};
  $('#bReload').onclick=()=>boot().catch(e=>st('שגיאה: '+e.message,1));
  $('#bScan').onclick=scanOne;
  $('#bMat').onclick=buildMatrix;$('#bAll').onclick=buildAll;$('#bGeo').onclick=runGeo;$('#bPx').onclick=runPixels;$('#bPxStop').onclick=()=>{STOP=true};
  $('#bCb').onclick=()=>runCombos([+$('#cbSel').value]);$('#bCbAll').onclick=()=>runCombos(PRESETS.map((_,i)=>i));$('#bCbStop').onclick=()=>{STOP=true};
  $('#bFixImg').onclick=fixImages;$('#bEd').onclick=edApply;$('#bEdCopy').onclick=edCopy;
  $('#bDemoShirt').onclick=demoShirt;$('#bDemoPack').onclick=demoPack;
  $('#matCells').onclick=e=>{const c=e.target.closest('.cell');if(c){selectState(null,c.dataset.m,+c.dataset.k);showTab('one')}}}

/* ---------- pixel scan of the current state ---------- */
async function scanOne(){
  if(!S.items.length)return;const {c,m,k,items}=S,sig=sigOf(c,items);$('#bScan').disabled=true;
  try{const r=await exclusive(async()=>{applyFixState('after');return G.AU.state(c,auArg(c,items),m,k)});S.scan={key:[c,m,k,sig].join('|'),r};await render()}catch(e){st('שגיאה: '+e.message,1)}
  $('#bScan').disabled=false}

/* ---------- the matrix: 2 poses x 8 views ---------- */
async function buildMatrix(){
  const {c,items}=S,box=$('#matCells');box.innerHTML='';$('#bMat').disabled=true;const px=$('#matPix').checked,z=.5;
  for(const m of['a','t'])for(let k=0;k<8;k++){
    const cell=document.createElement('div');cell.className='cell';cell.dataset.m=m;cell.dataset.k=k;cell.textContent='…';box.appendChild(cell);
    try{const F=await frame(c,m,k,items,'after'),geo=await inState('after',()=>geoIssues(c,m,k,items));let fl=geo.map(q=>({sev:q.sev,msg:ruleN(q.rule)}));
      if(px&&items.length){const r=await exclusive(async()=>{applyFixState('after');return G.AU.state(c,auArg(c,items),m,k)});fl=fl.concat(flagsOf(r))}
      const sev=fl.reduce((a,q)=>Math.max(a,q.sev),0),cv=cvs(Math.round(F.DW*z),Math.round(F.DH*z)),g=cv.getContext('2d');g.imageSmoothingQuality='high';g.drawImage(F.cv,0,0,cv.width,cv.height);
      cell.className='cell b'+sev;cell.replaceChildren(cv,document.createTextNode((m==='a'?'עמידה ':'ישיבה ')+ANG[k]+(fl.length?' · '+fl.map(q=>q.msg).join(', '):'')))}
    catch(e){cell.textContent='שגיאה '+e.message;cell.className='cell b2'}
    $('#matSt').textContent=((m==='a'?0:8)+k+1)+'/16'}
  $('#bMat').disabled=false}

/* ---------- the contact sheet: 8 characters x 8 views ---------- */
async function sheetCanvas(items,m,tag,s,progress){
  const tw=Math.round(460*s),th=Math.round(530*s+8*s),cv=cvs(40+8*tw,16+8*th+10),g=cv.getContext('2d');      /* + 10 px at the bottom: the last row is not flush with the border (the seated cape of the earth girl ends 2 px above the bottom of its picture) */
  g.fillStyle='#c8cadf';g.fillRect(0,0,cv.width,cv.height);g.fillStyle='#223';g.font='11px sans-serif';g.imageSmoothingQuality='high';
  for(let k=0;k<8;k++)g.fillText(ANG[k],40+k*tw+tw/2-6,11);
  for(let r=0;r<8;r++){const c=CH[r];g.fillText(c,6,16+r*th+th/2);
    for(let k=0;k<8;k++){const F=await frame(c,m,k,items,tag),w=F.DW*s,h=F.DH*s;g.drawImage(F.cv,40+k*tw+(tw-w)/2,16+r*th+(th-h),w,h);if(progress)progress(r*8+k+1)}}
  return cv}
async function buildAll(){
  $('#bAll').disabled=true;$('#bAllDl').disabled=true;
  try{const cv=await sheetCanvas(S.items,S.m,'after',.34,n=>$('#allSt').textContent=n+'/64');G.sheet=cv;const im=new Image();im.className='thumb';im.src=cv.toDataURL('image/png');$('#allBox').replaceChildren(im);$('#bAllDl').disabled=false;$('#allSt').textContent='מוכן'}
  catch(e){$('#allSt').textContent='שגיאה: '+e.message}
  $('#bAll').disabled=false}
$('#bAllDl')&&($('#bAllDl').onclick=()=>{if(!G.sheet)return;G.sheet.toBlob(b=>{const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='outfit-sheet-'+S.m+'-'+(S.items.join('+')||'bare')+'.png';a.click()})});

/* ---------- the geometric test ---------- */
function summarize(list,keyf){const o={};for(const q of list){const k=keyf(q);o[k]=(o[k]||0)+1}return o}
async function runGeo(){
  const t0=performance.now(),[au,an]=await inState('after',()=>[G.OUTFIT.audit(),G.OUTFIT.checkAnchors()]),n=Object.keys(G.OUTD.slot).length*8*16;
  const all=au.concat(an);G.geo={au,an};
  let h='<div style="margin-top:6px">נבדקו '+n+' מיקומים (פריט × דמות × תנוחה × זווית) + '+(8*16)+' מצבי עוגנים ב-'+Math.round(performance.now()-t0)+' ms: '+(all.length?'<b>'+all.length+' ממצאים</b>':'<b style="color:var(--ok)">אין ממצאים</b>')+'</div>';
  if(all.length){h+='<table><tr><th>פריט</th><th>דמות</th><th>תנוחה</th><th>זווית</th><th>כלל</th><th>חומרה</th><th>פירוט</th></tr>'+all.slice(0,300).map(q=>'<tr><td>'+(ITN[q.it]||q.it||'עוגנים')+'</td><td>'+q.c+'</td><td>'+(q.m==='a'?'עמידה':'ישיבה')+'</td><td>'+ANG[q.k]+'</td><td>'+ruleN(q.rule)+'</td><td>'+sevTag(q.sev)+'</td><td dir="ltr">'+q.msg+'</td></tr>').join('')+'</table>'}
  $('#geoOut').innerHTML=h;$('#geoSt').textContent='';return all}

/* ---------- the pixel test (slow) ---------- */
let STOP=false;
async function runPixels(){
  const its=[...$('#pxItems').selectedOptions].map(o=>o.value),modes=[$('#pxA').checked&&'a',$('#pxT').checked&&'t'].filter(Boolean);STOP=false;
  $('#bPx').disabled=true;$('#bPxStop').disabled=false;const total=its.length*8*modes.length*8,res=[];let n=0;
  for(const it of its){if(STOP)break;for(const c of CH){if(STOP)break;for(const m of modes){for(let k=0;k<8;k++){if(STOP)break;
    try{const r=await exclusive(async()=>{applyFixState('after');return G.AU.state(c,it==='hat'?'hat':it,m,k)});const fl=flagsOf(r);for(const f of fl)res.push({it,c,m,k,...f});if(r.nM)res.push({it,c,m,k,sev:0,msg:'ok',r:1})}
    catch(e){res.push({it,c,m,k,sev:2,msg:'שגיאה '+e.message})}
    n++;$('#pxBar').style.width=(100*n/total)+'%';$('#pxSt').textContent=n+'/'+total+' · '+(ITN[it]||it)+' '+c}}}}
  const bad=res.filter(q=>q.sev>0),ok=res.filter(q=>q.r).length;G.px=res;
  $('#pxOut').innerHTML='<div style="margin-top:6px">נסרקו '+n+' מצבים ('+ok+' עם שינוי): <b>'+(bad.length?bad.length+' ממצאים':'<span style="color:var(--ok)">אין ממצאים</span>')+'</b></div>'+(bad.length?'<table><tr><th>פריט</th><th>דמות</th><th>תנוחה</th><th>זווית</th><th>חומרה</th><th>ממצא</th></tr>'+bad.map(q=>'<tr><td>'+(ITN[q.it]||q.it)+'</td><td>'+q.c+'</td><td>'+(q.m==='a'?'עמידה':'ישיבה')+'</td><td>'+ANG[q.k]+'</td><td>'+sevTag(q.sev)+'</td><td>'+q.msg+'</td></tr>').join('')+'</table>':'');
  $('#bPx').disabled=false;$('#bPxStop').disabled=true;return res}

/* ---------- looks (several items together) ---------- */
async function runCombos(idx){
  STOP=false;$('#bCb').disabled=$('#bCbAll').disabled=true;$('#bCbStop').disabled=false;const out=[];let n=0;const total=idx.length*128;G.combos={};
  for(const i of idx){if(STOP)break;const p=PRESETS[i],bad=[];let made=0;
    for(const c of CH){if(STOP)break;const sig=sigOf(c,p.it);for(const m of['a','t']){for(let k=0;k<8;k++){if(STOP)break;
      try{const r=await exclusive(async()=>{applyFixState('after');return G.AU.state(c,sig,m,k)});if(r.nM)made++;for(const f of flagsOf(r))bad.push({c,m,k,...f})}
      catch(e){bad.push({c,m,k,sev:2,msg:'שגיאה '+e.message})}
      n++;$('#cbBar').style.width=(100*n/total)+'%';$('#cbSt').textContent=n+'/'+total+' · '+p.n+' '+c}}}
    let sheetA='',sheetT='';try{sheetA=(await sheetCanvas(p.it,'a','after',.3)).toDataURL('image/png');sheetT=(await sheetCanvas(p.it,'t','after',.3)).toDataURL('image/png')}catch(e){}
    G.combos[i]={name:p.n,items:p.it,states:128,drawn:made,bad,sheetA,sheetT};
    out.push('<div class="panel" style="margin-top:8px"><b>'+p.n+'</b> <span class="muted">'+p.it.join(' + ')+'</span><div>128 מצבים · עם שינוי: '+made+' · '+(bad.length?'<b style="color:var(--wr)">'+bad.length+' ממצאים</b>':'<b style="color:var(--ok)">אין ממצאים</b>')+'</div>'+
      (bad.length?'<table><tr><th>דמות</th><th>תנוחה</th><th>זווית</th><th>ממצא</th></tr>'+bad.map(q=>'<tr><td>'+q.c+'</td><td>'+q.m+'</td><td>'+ANG[q.k]+'</td><td>'+sevTag(q.sev)+' '+q.msg+'</td></tr>').join('')+'</table>':'')+
      (sheetA?'<div class="row"><img class="thumb" style="max-width:48%" src="'+sheetA+'"><img class="thumb" style="max-width:48%" src="'+sheetT+'"></div>':'')+'</div>')}
  $('#cbOut').innerHTML=out.join('');$('#bCb').disabled=$('#bCbAll').disabled=false;$('#bCbStop').disabled=true;return G.combos}

/* ---------- the fixes of v211, before / after, and the box editor ---------- */
function buildFixTable(){
  const L=G.OUTFIT.log;
  $('#fixTbl').innerHTML='<tr><th>פעיל</th><th>פריט</th><th>דמות</th><th>תנוחה / זוויות</th><th>פעולה</th><th>קופסאות</th><th>למה</th></tr>'+L.map((l,i)=>'<tr><td><input type="checkbox" data-fix="'+i+'" '+(S.fixOn[i]!==false?'checked':'')+'></td><td>'+(ITN[l.it]||l.it)+'</td><td>'+(l.c==null?'כולן':[].concat(l.c).join(','))+'</td><td>'+(l.m||'a+t')+' / '+(l.k==null||l.k==='*'?'הכל':[].concat(l.k).map(x=>ANG[x]).join(','))+'</td><td dir="ltr">'+l.op+' '+JSON.stringify(l.v)+'</td><td>'+l.n+'</td><td>'+l.why+'</td></tr>').join('');
  $('#fixTbl').onchange=e=>{const i=e.target.dataset.fix;if(i!=null){S.fixOn[+i]=e.target.checked;bump();render()}}}
const FIXVIEWS=[['eg','t',0,['cape'],'גלימת eg בישיבה (d)'],['eg','t',4,['tshirt_star'],'חולצת כוכב eg בישיבה (u)']];
async function fixImages(){
  const box=$('#fixImgs');box.innerHTML='';
  for(const [c,m,k,items,t] of FIXVIEWS){
    const Fb=await frame(c,m,k,items,'before'),Fa=await frame(c,m,k,items,'after'),z=1,w=Fa.DW,h=Fa.DH,cv=cvs(w*2+10,h+18),g=cv.getContext('2d');
    g.fillStyle='#c8cadf';g.fillRect(0,0,cv.width,cv.height);g.fillStyle='#223';g.font='12px sans-serif';g.fillText('לפני',4,12);g.fillText('אחרי',w+14,12);
    g.drawImage(Fb.cv,0,18);g.drawImage(Fa.cv,w+10,18);
    const d=document.createElement('div');d.innerHTML='<div class="muted">'+t+'</div>';const im=new Image();im.className='thumb';im.style.maxWidth='440px';im.src=cv.toDataURL('image/png');d.appendChild(im);box.appendChild(d)}}
function edInfo(){
  const it=S.items.find(x=>x!=='hat'),b=it&&G.OUTFIT.raw(S.c,it,S.m,S.k);
  $('#edWho').textContent=it?(ITN[it]||it)+' · '+S.c+' · '+(S.m==='a'?'עמידה':'ישיבה')+' · '+ANG[S.k]+(b&&!G.OUTFIT.plain(b)?' (צורה מיוחדת – עורכים רק 4 המספרים הראשונים)':''):'בחרו פריט';
  if(b&&!Array.isArray(b[0])){['ex','ey','ew','eh'].forEach((id,i)=>$('#'+id).value=b[i])}}
function edApply(){return inState('after',()=>{
  const it=S.items.find(x=>x!=='hat'),b=it&&G.OUTFIT.raw(S.c,it,S.m,S.k);if(!b||Array.isArray(b[0]))return;
  ['ex','ey','ew','eh'].forEach((id,i)=>b[i]=+$('#'+id).value);G.OUTFIT.refresh();bump()}).then(render)}
function edCopy(){return inState('after',()=>{
  const it=S.items.find(x=>x!=='hat'),b=it&&G.OUTFIT.raw(S.c,it,S.m,S.k);if(!b)return;
  $('#edOut').textContent="{c:'"+S.c+"',it:'"+it+"',m:'"+S.m+"',k:["+S.k+"],op:'set',v:["+b.slice(0,4).join(',')+"],why:''}"})}

/* ---------- a new item without hand-made boxes ---------- */
function newOut(){return inState('after',()=>{const a=G.OUTFIT.audit(['demo_shirt','demo_pack'].filter(x=>G.OUTD.slot[x]));$('#newOut').textContent='נרשמו: '+['demo_shirt','demo_pack'].filter(x=>G.OUTD.slot[x]).join(', ')+'\nממצאי OUTFIT.audit לפריטים החדשים: '+a.length+'\n'+a.slice(0,12).map(q=>q.it+' '+q.c+' '+q.m+' '+ANG[q.k]+' '+q.rule+' – '+q.msg).join('\n')})}
function demoShirt(){
  G.OUTFIT.reg('demo_shirt',{cat:'shirt',ref:'tshirt_hammer',adj:{sy:1.12}},G.OUTD.src.tshirt_hammer);G.OUTFIT.refresh();bump();buildItems();newOut();toggleItem('demo_shirt')}
async function demoPack(){
  const cv=cvs(8*256,256),g=cv.getContext('2d');
  for(let k=0;k<8;k++){g.save();g.translate(k*256,0);g.fillStyle='#1f6f78';g.strokeStyle='#0d3b40';g.lineWidth=6;
    g.beginPath();g.roundRect(34,24,188,208,36);g.fill();g.stroke();g.fillStyle='#2a9aa6';g.beginPath();g.roundRect(34,24,188,80,36);g.fill();g.stroke();
    g.fillStyle='#ffd166';g.fillRect(104,86,48,30);g.strokeRect(104,86,48,30);g.fillStyle='#17545b';g.beginPath();g.roundRect(60,150,136,60,16);g.fill();g.stroke();g.restore()}
  const url=cv.toDataURL('image/png'),old=W.sqPiece;W.sqPiece=n=>n==='lab:pack'?Promise.resolve(url):(old?old(n):Promise.reject(new Error('no pack')));
  G.OUTFIT.reg('demo_pack',{cat:'cape',ref:'cape',lay:'bbbfffbb',nb:1,e:{l:['shL',-42],r:['shR',42],t:['neck',-4],b:['pelvis',6]},atlas:'lab:pack'},[0,1,2,3,4,5,6,7].map(k=>[k*256,0,256,256]));
  G.OUTFIT.refresh();bump();buildItems();newOut();toggleItem('demo_pack')}

/* ---------- a small API for the tests of the lab itself ---------- */
window.__lab={S,G:()=>G,ready:false,select:selectState,frame,sheetCanvas,runGeo,runPixels,runCombos,buildMatrix,fixImages,demoShirt,demoPack,scanOne,layers:(c,m,k,items)=>layers(c,m,k,sigOf(c,items)),sigOf,showTab,boot};
initUI();
boot().then(()=>{window.__lab.ready=true}).catch(e=>{st('שגיאה בטעינה: '+e.message,1);console.error(e)});
