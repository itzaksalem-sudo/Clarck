# The pixel audit of EVERY state (tools/outfit-audit.js): 14 items (13 + the cap of the element) x 8 characters x 2 poses x 8 views = 1,792 states.
# Findings: a garment cut by the border of the picture, floating pieces, a covered arm, skin showing through a garment, a change above the head line, ...
#   python3 pixel_audit.py PORT [out.json]          exit code 0 = no defect (sev 2) found
from playwright.sync_api import sync_playwright
import sys,json,time,collections,os
HERE=os.path.dirname(os.path.abspath(__file__))
PORT=sys.argv[1];OUT=sys.argv[2] if len(sys.argv)>2 else 'audit.json'
LIB=open(os.path.join(HERE,'..','..','tools','outfit-audit.js')).read()
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-sandbox']
# the rules that turn the metrics into findings (the same as the lab: tools/outfit-lab.js flagsOf)
def flags(r):
    f=[]
    if not r.get('nM'):return f
    if r.get('edge',0)>0:f.append((2,'edge',r['edge']))
    if r.get('float',0)>0:f.append((2,'float',r['float']))
    if r.get('armArea') and r['armHit']/r['armArea']>.12:f.append((1,'arm covered %d%%'%round(100*r['armHit']/r['armArea']),r['armHit']))
    if r.get('skin',0)>.15:f.append((1,'skin %d%%'%round(100*r['skin']),r['skin']))
    return f
with sync_playwright() as p:
    b=p.chromium.launch(args=ARGS)
    pg=b.new_context(viewport={'width':1280,'height':720}).new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__noacct=1;window.__lvKeep=1;window.__fxd={nolimit:1};window.requestAnimationFrame=function(){return 0};")
    pg.goto('http://127.0.0.1:%s/index.html'%PORT);pg.wait_for_timeout(4000)
    pg.evaluate(LIB)
    items=list(pg.evaluate("Object.keys(OUTD.slot)"))+['hat'];chs=pg.evaluate("CHS")
    res=[];t0=time.time()
    for it in items:
        for c in chs:
            for m in ('a','t'):res+=pg.evaluate("([c,it,m])=>__AU.run(c,it,m)",[c,it,m])
        print(it,'done',round(time.time()-t0),'s',flush=True)
    json.dump({'state':res},open(OUT,'w'))
    drawn=[r for r in res if r.get('nM')]
    allf=[(r,f) for r in res for f in flags(r)]
    sev=collections.Counter(f[0] for _,f in allf)
    print('states',len(res),'| with a change drawn',len(drawn),'| findings: defects (sev 2)',sev[2],'| to look at (sev 1)',sev[1])
    for r,f in allf[:60]:print('  ',r['it'],r['c'],r['mode'],r['d'],f)
    print('errs',errs[:5]);b.close()
sys.exit(0 if sev[2]==0 and not errs else 1)
