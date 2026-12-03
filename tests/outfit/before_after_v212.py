# Before / after pictures of the two fixes of v212 (the seated shoes, the collar and shoulders of the squirrel shirt), made with the lab (= the engine of the game).
# PORT_OLD serves a root with the v211 game (a checkout of the v211 commit), PORT_NEW the working copy; both are drawn with the lab in the same state (the v211 fixes on), so the only difference is v212.
#   python3 before_after_v212.py PORT_OLD PORT_NEW OUT_DIR
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw,ImageFont
import io,base64,sys,os
PO,PN,OUT=sys.argv[1:4];os.makedirs(OUT,exist_ok=True)
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-sandbox']
D=['d','dr','r','ur','u','ul','l','dl'];CH=['wb','wg','fb','fg','ab','ag','eb','eg'];BG=(200,202,223,255)
GET="""async([c,m,k,items])=>{const F=await __lab.frame(c,m,k,items,'after');const A=__lab.G().OUTFIT.anc(c,m,k);return {u:F.cv.toDataURL('image/png'),px:F.px,pt:F.pt,A:A?JSON.parse(JSON.stringify(A)):null}}"""
try:FONT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16);FS=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
except Exception:FONT=FS=ImageFont.load_default()
def heb(d,x,y,text,font,fill,right=None):
    kw=dict(font=font,direction='rtl',language='he')
    if right is not None:x=right-d.textlength(text,**kw)
    d.text((x,y),text,fill=fill,**kw)
def img(u):return Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGBA')
def cell(r,mode,S):
    im=img(r['u']);A=r['A'];px,pt=r['px'],r['pt']
    if A is None:return im
    cx=(A['x0']+A['x1'])/2+px
    if mode=='legs':y0=min(A['knL'][1],A['knR'][1])-30+pt;y1=A['bot']+14+pt;hw=150
    else:y0=A['neck'][1]-42+pt;y1=A['pelvis'][1]+56+pt;hw=128
    im=im.crop((int(cx-hw),int(max(0,y0)),int(cx+hw),int(min(im.height,y1))))
    bg=Image.new('RGBA',im.size,BG);bg.alpha_composite(im);return bg.resize((int(im.width*S),int(im.height*S)),Image.LANCZOS)
def grab(port,jobs,log):
    out={}
    with sync_playwright() as p:
        b=p.chromium.launch(args=ARGS);pg=b.new_context(viewport={'width':1500,'height':1000}).new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto('http://127.0.0.1:%s/tools/outfit-lab.html'%port);pg.wait_for_function("window.__lab&&window.__lab.ready",timeout=120000)
        for j in jobs:out[j]=pg.evaluate(GET,list(j[:3])+[list(j[3])])
        log.extend(errs);b.close()
    return out
def sheet(groups,items,mode,S,title_old,title_new,name,head,viewsel=None):
    # groups: [(char, pose)]: for each, a row of the old pictures above a row of the new ones
    views=viewsel or list(range(8));jobs=[(c,m,k,tuple(items)) for c,m in groups for k in views];errs=[]
    A=grab(PO,jobs,errs);B=grab(PN,jobs,errs)
    cells={(j,w):cell(r[j],mode,S) for w,r in (('o',A),('n',B)) for j in jobs}
    cw=max(v.width for v in cells.values());ch=max(v.height for v in cells.values());n=len(views)
    W=n*(cw+4)+6;Hh=40+len(groups)*(2*(ch+4)+22)
    sh=Image.new('RGB',(W,Hh),(30,34,48));d=ImageDraw.Draw(sh);heb(d,0,6,head,FONT,(255,255,255),right=W-8)
    y=40
    for gi,(c,m) in enumerate(groups):
        heb(d,0,y,'%s · %s'%(c,'ישיבה' if m=='t' else 'עמידה'),FS,(255,214,102),right=W-8)
        for wi,(w,ttl) in enumerate((('o',title_old),('n',title_new))):
            yy=y+22+wi*(ch+4)
            for vi,k in enumerate(views):
                xx=6+vi*(cw+4);sh.paste(cells[((c,m,k,tuple(items)),w)].convert('RGB'),(xx,yy));d.text((xx+4,yy+2),D[k],fill=(30,30,50),font=FS)
        y+=2*(ch+4)+22
    sh.save(os.path.join(OUT,name));print(name,sh.size,'errs',errs[:2]);return errs
errs=[]
# ---- the seated shoes: 7 characters x the 6 views that were cut (the earth girl and the front / back views are as they were)
errs+=sheet([(c,'t') for c in CH[:7]],['sneakers'],'legs',.9,'v211','v212','v212_shoes_seated.png','נעליים בישיבה: שורה עליונה = v211 (חיתוך ישר, נעל אחורית חתוכה), שורה תחתונה = v212 (שתי הנעליים שלמות)',viewsel=[1,2,3,5,6,7])
# ---- the squirrel shirt: standing (the water girl, the earth girl, the fire girl) and seated (the water girl, the earth girl)
errs+=sheet([('wg','a'),('eg','a'),('fg','a'),('wg','t'),('eg','t')],['tshirt_squirrel'],'torso',.8,'v211','v212','v212_squirrel_shirt.png','חולצת הסנאי: שורה עליונה = v211 (קו חיתוך ישר, בלי צווארון), שורה תחתונה = v212 (הצווארון והכתפיים כמו בתמונה המקורית)')
print('page errors',errs[:3]);sys.exit(1 if errs else 0)
