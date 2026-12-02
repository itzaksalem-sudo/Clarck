# The overview sheets: the 8 characters x 8 views in the same full look, standing and seated, drawn by the lab (= the engine of the game).  One picture per pose.
#   python3 overview_sheets.py PORT OUT_DIR       (PORT serves a root that holds index.html, a/ and tools/)
from playwright.sync_api import sync_playwright
import sys,os,base64
PORT=sys.argv[1];OUT=sys.argv[2];os.makedirs(OUT,exist_ok=True)
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-sandbox']
LOOK=['cap_all','tshirt_star','scarf','shorts_light','sneakers','cape']      # a cap, a shirt, a scarf, shorts, sneakers and a cape: every layer of the outfit
with sync_playwright() as p:
    b=p.chromium.launch(args=ARGS);pg=b.new_context(viewport={'width':1500,'height':1000}).new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://127.0.0.1:%s/tools/outfit-lab.html'%PORT);pg.wait_for_function("window.__lab&&window.__lab.ready",timeout=120000)
    for pose,name in (('a','all_characters_standing.png'),('t','all_characters_seated.png')):
        pg.evaluate("async([m,items])=>{await __lab.select('wg',m,0,items)}",[pose,LOOK])
        pg.click('#tabs [data-t=all]');pg.evaluate("document.querySelector('#allSt').textContent=''");pg.click('#bAll')      # the status is cleared first: after the first pose it still says 'ready' and the wait below would return at once with the old sheet
        pg.wait_for_function("document.querySelector('#allSt').textContent==='מוכן'||document.querySelector('#allSt').textContent.startsWith('שגיאה')",timeout=300000)
        ok=pg.inner_text('#allSt')=='מוכן'
        png=pg.evaluate("__lab.G().sheet.toDataURL('image/png')");open(os.path.join(OUT,name),'wb').write(base64.b64decode(png.split(',')[1]))
        print(name,'ready' if ok else 'ERROR',pg.evaluate("[__lab.G().sheet.width,__lab.G().sheet.height]"),flush=True)
    print('errs',errs[:5]);b.close()
sys.exit(1 if errs else 0)
