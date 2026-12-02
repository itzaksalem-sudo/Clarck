# Before / after pictures of the two fixes of v211 (the seated cape and the seated star shirt of the earth girl), made with the lab (= the engine of the game): the fixes are switched off for "before" and on for "after".  Plus the evidence sheet of a false alarm (the button of the cap of the element).
#   python3 before_after.py PORT OUT_DIR       (PORT serves a root that holds index.html and tools/)
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw,ImageFont
import io,base64,sys,json,os
PORT=sys.argv[1];OUT=sys.argv[2];os.makedirs(OUT,exist_ok=True)
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-sandbox']
D=['d','dr','r','ur','u','ul','l','dl']
GET="""async([c,m,k,items,tag])=>{const F=await __lab.frame(c,m,k,items,tag);return {u:F.cv.toDataURL('image/png'),px:F.px,pt:F.pt,W:F.W,H:F.H,DW:F.DW,DH:F.DH}}"""
def img(r):return Image.open(io.BytesIO(base64.b64decode(r['u'].split(',')[1]))).convert('RGBA')
BG=(200,202,223,255)
try:FONT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16);FS=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
except Exception:FONT=FS=ImageFont.load_default()
def heb(d,x,y,text,font,fill,right=None):
    # a Hebrew label (right-to-left; libraqm does the bidi, so v210 / d / ur stay left-to-right inside it); right = the x of the right edge to line it up with, else x is the left edge
    kw=dict(font=font,direction='rtl',language='he')
    if right is not None:x=right-d.textlength(text,**kw)
    d.text((x,y),text,fill=fill,**kw)
def tile(im,box,scale,bottom_align_h=None):
    # crop [x0,y0,x1,y1] of im, scaled; the picture sits on the background
    c=im.crop(box);c=c.resize((int(c.width*scale),int(c.height*scale)),Image.LANCZOS)
    bg=Image.new('RGBA',c.size,BG);bg.alpha_composite(c);return bg
with sync_playwright() as p:
    b=p.chromium.launch(args=ARGS)
    pg=b.new_context(viewport={'width':1500,'height':1000}).new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://127.0.0.1:%s/tools/outfit-lab.html'%PORT);pg.wait_for_function("window.__lab&&window.__lab.ready",timeout=120000)
    report={}
    # ---- fix 1: the seated cape of the earth girl (8 views)
    rows=[];
    for tag in ('before','after'):
        rows.append([pg.evaluate(GET,['eg','t',k,['cape'],tag]) for k in range(8)])
    S=.62;x0,y0,x1,y1=0,372,341,540
    cells=[[tile(img(r),(x0,y0,x1,min(y1,r['DH'])),S) for r in row] for row in rows]
    w,h=cells[0][0].size;sheet=Image.new('RGBA',(8*w+9*6,2*h+3*28),(30,34,48,255));d=ImageDraw.Draw(sheet)
    for ri,lab in enumerate(('לפני (v210): שולי הגלימה נחתכים בתחתית התמונה (הקו האדום)','אחרי (v211): כל שולי הגלימה נראים')):
        heb(d,0,4+ri*(h+28),lab,FONT,(255,255,255,255),right=sheet.width-8)
        for k in range(8):
            xx=6+k*(w+6);yy=28+ri*(h+28);sheet.alpha_composite(cells[ri][k],(xx,yy))
            d.line((xx,yy+h-1,xx+w,yy+h-1),fill=(255,60,60,255),width=1)
            d.text((xx+4,yy+4),D[k],fill=(40,40,60,255),font=FS)
    sheet.convert('RGB').save(os.path.join(OUT,'fix1_eg_cape_seated.png'))
    # a zoom on the hem of the view d
    zb,za=rows[0][0],rows[1][0]
    Z=3;box=(60,470,290,540)
    tb=tile(img(zb),(box[0],box[1],box[2],min(box[3],zb['DH'])),Z);ta=tile(img(za),(box[0],box[1],box[2],min(box[3],za['DH'])),Z)
    zz=Image.new('RGBA',(tb.width,tb.height*2+60),(30,34,48,255));dz=ImageDraw.Draw(zz)
    heb(dz,0,4,'לפני (v210): הגלימה חורגת מהתמונה ב־8–9 פיקסלים, אז השוליים נחתכים בקצה התחתון (קו אדום)',FS,(255,255,255,255),right=zz.width-6);zz.alpha_composite(tb,(0,24))
    dz.line((0,24+tb.height-1,tb.width,24+tb.height-1),fill=(255,60,60,255),width=1)
    heb(dz,0,32+tb.height,'אחרי (v211): השוליים שלמים, 2 פיקסלים מעל הקצה',FS,(255,255,255,255),right=zz.width-6);zz.alpha_composite(ta,(0,52+tb.height))
    dz.line((0,52+tb.height+ta.height-1,ta.width,52+tb.height+ta.height-1),fill=(255,60,60,255),width=1)
    zz.convert('RGB').save(os.path.join(OUT,'fix1_eg_cape_seated_zoom_d.png'))
    # ---- fix 2: the seated star shirt of the earth girl
    rows=[];
    for tag in ('before','after'):
        rows.append([pg.evaluate(GET,['eg','t',k,['tshirt_star'],tag]) for k in range(8)])
    S=.62;box=(0,300,341,540)
    cells=[[tile(img(r),(box[0],box[1],box[2],min(box[3],r['DH'])),S) for r in row] for row in rows]
    w,h=cells[0][0].size;sheet=Image.new('RGBA',(8*w+9*6,2*h+3*28),(30,34,48,255));d=ImageDraw.Draw(sheet)
    for ri,lab in enumerate(('לפני (v210): חולצת הכוכב תלויה מתחת לגוף (בזוויות d dr ur u ul dl); ב־ur u ul השוליים מגיעים לקצה התחתון של התמונה או עוברים אותו (קו אדום)','אחרי (v211): באורך של שאר החולצות של הדמות, השוליים מעל הקצה')):
        heb(d,0,4+ri*(h+28),lab,FONT,(255,255,255,255),right=sheet.width-8)
        for k in range(8):
            xx=6+k*(w+6);yy=28+ri*(h+28);sheet.alpha_composite(cells[ri][k],(xx,yy));heb(d,xx+4,yy+4,D[k]+(' — לא שונה' if k in (2,6) else ''),FS,(40,40,60,255))
            d.line((xx,yy+h-1,xx+w,yy+h-1),fill=(255,60,60,255),width=1)
    sheet.convert('RGB').save(os.path.join(OUT,'fix2_eg_star_seated.png'))
    # ---- NOT a fix: the cap of the element, standing.  The audit (old rule) flagged 13 views because the round top of the button touches the top row of the picture.
    #      Checked: the edge there is SOFT (anti-aliased, alpha < 225), the art is whole; v211 leaves these pictures as they were.  The sheet is the evidence.
    touch=[];pairs={}
    for c in ['wb','wg','fb','fg','ab','ag','eb','eg']:
        for k in range(8):
            r=pg.evaluate(GET,[c,'a',k,['cap_all'],'after']);ib=img(r);row0=[v for v in ib.crop((0,0,ib.width,1)).split()[3].tobytes() if v>20]
            if row0:touch.append((c,k,len(row0),max(row0)));pairs[(c,k)]=r
    print('cap_all: views whose top row holds pixels of the button:',len(touch),'| strongest alpha on that row:',max(t[3] for t in touch),'(a cut fabric has 250+)')
    report['cap_touch_views']=touch
    S=1.6;n=len(touch);cw=int(170*S);ch=int(46*S)
    sheet=Image.new('RGBA',(7*(cw+6)+6,((n+6)//7)*(ch+22)+34),(30,34,48,255));d=ImageDraw.Draw(sheet)
    heb(d,0,4,'כובע היסוד בעמידה: החלק העליון של התמונה ב־%d הזוויות שבהן הכפתור העגול נוגע בשורה העליונה (קו אדום). הקצה רך (שקיפות מתחת ל־225): שום דבר לא נחתך'%n,FS,(255,255,255,255),right=sheet.width-8)
    for i,(c,k,n0,mx) in enumerate(touch):
        r=pairs[(c,k)];gx=6+(i%7)*(cw+6);gy=34+(i//7)*(ch+22);im=img(r);cx=im.width//2;box=(max(0,cx-85),0,min(im.width,cx+85),46);t=tile(im,box,S)
        sheet.alpha_composite(t,(gx,gy+16));heb(d,gx+2,gy,'%s %s · שקיפות מרבית %d'%(c,D[k],mx),FS,(255,255,255,255));d.line((gx,gy+16,gx+cw,gy+16),fill=(255,60,60,255),width=1)
    sheet.convert('RGB').save(os.path.join(OUT,'check_cap_all_top_not_a_cut.png'))
    json.dump(report,open(os.path.join(OUT,'before_after.json'),'w'))
    print('errs',errs[:5]);b.close()
