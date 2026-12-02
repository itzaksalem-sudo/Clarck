# The seam of the seated shoes (a known limit of the original design, not a v211 change): the sneakers of the 8 characters at the four diagonal seated views (dr, ur, ul, dl), 1:1,
# and the source picture of the pair of shoes of each of those views with the seam (red) that splits it into one piece per foot.
#   python3 shoes_seam_sheet.py PORT OUT_DIR       (PORT serves a root that holds index.html and tools/)
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw,ImageFont
import io,base64,sys,os
PORT=sys.argv[1];OUT=sys.argv[2];os.makedirs(OUT,exist_ok=True)
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-sandbox']
CH=['wb','wg','fb','fg','ab','ag','eb','eg'];D=['d','dr','r','ur','u','ul','l','dl'];KS=(1,3,5,7)
BG=(200,202,223,255)
FONT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
def heb(d,x,y,text,fill,right=None):
    kw=dict(font=FONT,direction='rtl',language='he')
    if right is not None:x=right-d.textlength(text,**kw)
    d.text((x,y),text,fill=fill,**kw)
def img(u):return Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGBA')
GET="""async([c,m,k,items])=>{const F=await __lab.frame(c,m,k,items,'after');return {u:F.cv.toDataURL('image/png')}}"""
PAIRS="""async()=>{const G=__lab.G(),O=await G.HAT.oatlas(),sn=G.OUTD.src.sneakers,out=[];
 for(const k of [1,3,5,7]){const s=sn[k],cv=document.createElement('canvas');cv.width=s[2];cv.height=s[3];cv.getContext('2d').drawImage(O,s[0],s[1],s[2],s[3],0,0,s[2],s[3]);
  const bx=G.OUTD.pl.wb.sneakers.t[k];out.push({k,u:cv.toDataURL('image/png'),seams:Array.isArray(bx[0])?bx.slice(1).map(q=>q[4]):[]})}
 return out}"""
cells={}
with sync_playwright() as p:
    b=p.chromium.launch(args=ARGS);pg=b.new_context(viewport={'width':1500,'height':1000}).new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://127.0.0.1:%s/tools/outfit-lab.html'%PORT);pg.wait_for_function("window.__lab&&window.__lab.ready",timeout=120000)
    for c in CH:
        for k in KS:
            im=img(pg.evaluate(GET,[c,'t',k,['sneakers']])['u']);cr=im.crop((0,440,im.width,min(im.height,540)))
            bg=Image.new('RGBA',cr.size,BG);bg.alpha_composite(cr);cells[(c,k)]=bg
    pairs=pg.evaluate(PAIRS);print('errs',errs[:3]);b.close()
# sheet 1: the shoes of the 8 characters
cw=max(v.width for v in cells.values());ch=100;gap=8;left=40;top=40
sheet=Image.new('RGB',(left+len(KS)*(cw+gap),top+len(CH)*(ch+6)),(30,34,48));d=ImageDraw.Draw(sheet)
heb(d,0,4,'נעליים בישיבה, ארבע זוויות אלכסון (גודל 1:1, החלק התחתון של התמונה). ב־ur וב־ul הנעל האחורית נחתכת בקו ישר',(255,255,255),right=sheet.width-8)
for j,k in enumerate(KS):d.text((left+j*(cw+gap)+cw//2-8,22),D[k],fill=(255,255,255),font=FONT)
for i,c in enumerate(CH):
    d.text((6,top+i*(ch+6)+40),c,fill=(255,255,255),font=FONT)
    for j,k in enumerate(KS):
        im=cells[(c,k)];sheet.paste(im.convert('RGB'),(left+j*(cw+gap)+(cw-im.width)//2,top+i*(ch+6)))
sheet.save(os.path.join(OUT,'limit_seated_shoes_seam.png'));print('sheet',sheet.size)
# sheet 2: the source pictures of the pairs with their seams
S=2;rows=[]
for r in pairs:
    im=img(r['u']);bg=Image.new('RGBA',im.size,BG);bg.alpha_composite(im);big=bg.resize((im.width*S,im.height*S),Image.LANCZOS).convert('RGB');dd=ImageDraw.Draw(big)
    for f in r['seams']:x=int(f*big.width);dd.line((x,0,x,big.height),fill=(255,40,40),width=2)
    rows.append((r['k'],big))
W=max(b.width for _,b in rows)*2+30;H=(max(b.height for _,b in rows)+26)*2+34
sh2=Image.new('RGB',(W,H),(30,34,48));d2=ImageDraw.Draw(sh2)
heb(d2,0,4,'תמונת זוג הנעליים (אותה תמונה לכל הדמויות) והתפר (קו אדום) שמחלק אותה לשתי הרגליים: בזוויות האלכסון התפר עובר דרך נעל',(255,255,255),right=sh2.width-8)
for n,(k,big) in enumerate(rows):
    x=10+(n%2)*(big.width+10);y=34+(n//2)*(big.height+26)
    d2.text((x,y),D[k],fill=(255,255,255),font=FONT);sh2.paste(big,(x,y+20))
sh2.save(os.path.join(OUT,'limit_seated_shoes_pair.png'));print('pairs',sh2.size)
sys.exit(1 if errs else 0)
