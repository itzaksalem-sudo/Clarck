# Transitions in the REAL game: a character that wears a full look turns through all 8 directions (three laps), sits down on every one of the 8 seat views, stands up again, changes looks.
# At every step the sprite of the game must show the DRESSED picture (never a bare frame), no page error, and the picture is the one that HAT.get returns for that direction.
#   python3 transitions.py PORT [shots_dir]
from playwright.sync_api import sync_playwright
import sys,json,time,os
PORT=sys.argv[1];SH=sys.argv[2] if len(sys.argv)>2 else None
if SH:os.makedirs(SH,exist_ok=True)
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-sandbox','--autoplay-policy=no-user-gesture-required']
CH=['wb','wg','fb','fg','ab','ag','eb','eg'];D=['d','dr','r','ur','u','ul','l','dl']
LOOKS={'sport':{'cap':'pz:cap_all','shirt':'pz:tshirt_star','pants':'pz:shorts_light','shoes':'pz:sneakers'},
       'winter':{'neck':'pz:scarf','shirt':'pz:tshirt_hammer','pants':'pz:cargo_navy','shoes':'pz:sneakers','back':'pz:cape'},
       'hero':{'cap':'HAT','shirt':'pz:tshirt_squirrel','pants':'pz:shorts_dark','shoes':'pz:sneakers','hand':'pz:hammer'},
       'rain':{'neck':'pz:scarf','shirt':'pz:tshirt_hammer','pants':'pz:shorts_light','shoes':'pz:sneakers','hand':'pz:umbrella'}}
res=[];fails=[]
def ok(name,cond,extra=''):
    res.append(bool(cond))
    if not cond:fails.append(name)
    print(('PASS ' if cond else 'FAIL ')+name+(' '+str(extra) if extra!='' else ''),flush=True)
SET="""async([c,look])=>{const L={};for(const s in look)L[s]=look[s]==='HAT'?HAT.id(c):look[s];WEAR[c]=L;wearSave();const sig=wearSig(c);
 await HAT.pre(c,sig);await HAT.P(c,'t',null,sig);return sig}"""
# one lap: the 8 directions standing; returns what the sprite showed
LAP="""([c,laps])=>{const el=document.querySelector('#fl .spr'),sig=wearSig(c),o=[];
 for(let n=0;n<laps;n++)for(const d of ['d','dr','r','ur','u','ul','l','dl']){P.sit=0;curDir=d;faceSet();const want=HAT.get(c,'a',d,sig);o.push({d,bg:el.style.backgroundImage.slice(0,14),same:!!want&&el.style.backgroundImage.indexOf(want)>=0,key:String(el._k).indexOf('|')>0,empty:!want})}
 return o}"""
SIT="""([c])=>{const el=document.querySelector('#fl .spr'),sig=wearSig(c),o=[];
 for(let k=0;k<8;k++){P.walk=0;P.path=[];P.zone=null;P.seat=0;P.sit=1;P.sv=k;animTick(0);const want=HAT.get(c,'t',null,sig);o.push({k,bg:el.style.backgroundImage.slice(0,14),same:!!want&&el.style.backgroundImage.indexOf(want)>=0,pos:el.style.backgroundPosition,size:el.style.backgroundSize,empty:!want})}
 P.sit=0;P.sv=null;animTick(0);return o}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=ARGS)
    pg=b.new_context(viewport={'width':1280,'height':720}).new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__noacct=1;window.__lvKeep=1;window.__fxd={nolimit:1};")
    pg.goto('http://127.0.0.1:%s/index.html'%PORT);pg.wait_for_timeout(4000)
    pg.get_by_text('כניסה למשחק').first.click(timeout=120000);pg.wait_for_timeout(1500)
    t0=time.time();nstates=0
    for ci,c in enumerate(CH):
        pg.evaluate("c=>__enter(c)",c);pg.wait_for_timeout(2500 if ci==0 else 1500)
        ok('%s: the character is in the game'%c,pg.evaluate("ch")==c)
        for ln,look in LOOKS.items():
            sig=pg.evaluate(SET,[c,look])
            lap=pg.evaluate(LAP,[c,3]);sit=pg.evaluate(SIT,[c]);nstates+=len(lap)+len(sit)
            ok('%s/%s: 3 laps of 8 directions - every frame the dressed picture of HAT.get (%d frames)'%(c,ln,len(lap)),all(x['bg'].startswith('url("blob:') and x['same'] and x['key'] and not x['empty'] for x in lap),[x for x in lap if not (x['same'] and x['key'])][:2])
            ok('%s/%s: the 8 seat views - the dressed seated strip, the right tile, 800%% wide'%(c,ln),all(x['bg'].startswith('url("blob:') and x['same'] and x['size']=='800% 100%' and not x['empty'] for x in sit),[x for x in sit if not x['same']][:2])
            ok('%s/%s: standing up again shows the standing picture'%(c,ln),pg.evaluate("document.querySelector('#fl .spr').style.backgroundSize")=='100% 100%')
            if SH and ln=='hero':
                el=pg.locator('#fl .spr')
                for d in ('d','u'):
                    pg.evaluate("d=>{P.sit=0;curDir=d;faceSet()}",d);pg.wait_for_timeout(120);bb=el.bounding_box()      # a page clip, not an element screenshot: the sprite is never "stable" while the game runs
                    if bb:x0=max(0,bb['x']-24);y0=max(0,bb['y']-24);pg.screenshot(path=os.path.join(SH,'game_%s_%s_%s.png'%(c,ln,d)),clip={'x':x0,'y':y0,'width':min(1280-x0,bb['width']+48),'height':min(720-y0,bb['height']+48)})
        # changing the look while turning: no empty frame once the new look is built
        pg.evaluate(SET,[c,LOOKS['sport']]);a=pg.evaluate(LAP,[c,1]);pg.evaluate(SET,[c,LOOKS['winter']]);b2=pg.evaluate(LAP,[c,1])
        ok('%s: changing the look (sport -> winter) and turning: the new look is shown at once'%c,all(x['same'] for x in a+b2))
        # taking everything off: the bare picture comes back
        pg.evaluate("c=>{delete WEAR[c];wearSave();P.sit=0;curDir='d';faceSet()}",c)
        ok('%s: everything taken off - the bare standing picture is shown again (the key of the sprite has no look in it)'%c,'|' not in pg.evaluate("String(document.querySelector('#fl .spr')._k)"))
        print('   %s done, %d states, %.0fs'%(c,nstates,time.time()-t0),flush=True)
    ok('no page errors',not errs,errs[:3])
    b.close()
print('%d/%d passed; %d frames checked'%(sum(res),len(res),nstates))
if fails:print('FAILED:',fails)
sys.exit(0 if all(res) else 1)
