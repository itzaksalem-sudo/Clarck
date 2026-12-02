# The lab (tools/outfit-lab.html) in a real browser: every tab is used and what it shows is checked; screenshots go to SHOTS.
#   python3 lab_check.py PORT [SHOTS_DIR]       (PORT serves a root with index.html, a/ and tools/)
from playwright.sync_api import sync_playwright
import sys,json,time,os,base64
PORT=sys.argv[1];SH=sys.argv[2] if len(sys.argv)>2 else '/tmp/lab_shots';os.makedirs(SH,exist_ok=True)
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-sandbox']
res=[]
def ok(name,cond,extra=''):
    res.append(bool(cond));print(('PASS ' if cond else 'FAIL ')+name+(' '+str(extra) if extra!='' else ''),flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(args=ARGS)
    pg=b.new_context(viewport={'width':1600,'height':1100}).new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append('PAGE '+str(e)));pg.on('console',lambda m:errs.append('CON '+m.text) if m.type=='error' and 'ERR_TUNNEL' not in m.text and 'Failed to load resource' not in m.text else None)
    pg.goto('http://127.0.0.1:%s/tools/outfit-lab.html'%PORT)
    pg.wait_for_function("window.__lab&&window.__lab.ready",timeout=120000)
    ok('the lab boots the game inside itself and is ready','מוכן' in pg.inner_text('#st'),pg.inner_text('#st'))
    # single state: standing, four items; overlays on
    pg.evaluate("async()=>{await __lab.select('wb','a',0,['tshirt_star','shorts_light','sneakers','cap_all'])}")
    ok('single state: no geometric findings, a layer list with the cap last',('תקין' in pg.inner_text('#issues')) and pg.inner_text('#layers').strip().splitlines()[-1].startswith('כובע'),pg.inner_text('#layers').strip().splitlines()[-1])
    ok('single state: the anchor table lists head, shoulders, hands, pelvis, back',all(k in pg.inner_text('#ancTbl') for k in ('head','shL','hdR','pelvis','back')))
    pg.screenshot(path=SH+'/one_wb_a_d.png')
    n=pg.evaluate("document.querySelectorAll('#stageBox canvas').length");ok('single state: one picture (after)',n==1,n)
    # before / after / difference of the fixed seated cape
    pg.evaluate("async()=>{await __lab.select('eg','t',0,['cape'])}")
    pg.click('#modes [data-v=both]');pg.wait_for_function("document.querySelectorAll('#stageBox canvas').length===3",timeout=60000)
    ok('before / after / diff: three pictures; the issues list (state after) is clean',('תקין' in pg.inner_text('#issues')),pg.inner_text('#issues')[:120])
    pg.screenshot(path=SH+'/A_eg_cape_both.png')
    bef=pg.evaluate("async()=>{const G=__lab.G();for(let i=0;i<G.OUTFIT.log.length;i++)G.OUTFIT.set(i,false);const r=G.OUTFIT.check('eg','cape','t',0).map(q=>q.rule);for(let i=0;i<G.OUTFIT.log.length;i++)G.OUTFIT.set(i,true);return r}")
    ok('the same state without the fix: the cut hem is found',bef==['cut-bottom'],bef)
    pg.click('#modes [data-v=after]')
    # the matrix
    pg.evaluate("async()=>{await __lab.select('wg','a',0,['tshirt_star','shorts_light','sneakers','cap_all'])}")
    pg.click('#tabs [data-t=mat]');pg.click('#bMat')
    pg.wait_for_function("document.querySelectorAll('#matCells .cell').length===16&&![...document.querySelectorAll('#matCells .cell')].some(c=>c.textContent==='…')&&!document.querySelector('#bMat').disabled",timeout=120000)
    cl=pg.evaluate("[...document.querySelectorAll('#matCells .cell')].map(c=>c.className)");ok('matrix: 16 states (8 standing + 8 seated), all green',len(cl)==16 and all(c.endswith('b0') for c in cl),cl);pg.screenshot(path=SH+'/B_matrix_wg.png')
    # the sheet of the 8 characters
    pg.click('#tabs [data-t=all]');pg.click('#bAll');pg.wait_for_function("document.querySelector('#allSt').textContent==='מוכן'||document.querySelector('#allSt').textContent.startsWith('שגיאה')",timeout=300000)
    ok('sheet: 64 pictures (8 characters x 8 views) made',pg.inner_text('#allSt')=='מוכן' and pg.evaluate("__lab.G().sheet.width>1000&&__lab.G().sheet.height>1000"))
    png=pg.evaluate("__lab.G().sheet.toDataURL('image/png')");open(SH+'/C_sheet_wg_look.png','wb').write(base64.b64decode(png.split(',')[1]))
    # the tests of the full tab
    pg.click('#tabs [data-t=full]');pg.click('#bGeo');pg.wait_for_function("document.querySelector('#geoOut').textContent.length>0",timeout=60000)
    ok('geometric test: 1,664 placements + 128 anchor states, no findings','אין ממצאים' in pg.inner_text('#geoOut') and '1664' in pg.inner_text('#geoOut'),pg.inner_text('#geoOut')[:100])
    pg.evaluate("[...document.querySelector('#pxItems').options].forEach(o=>o.selected=(o.value==='cap_all'||o.value==='tshirt_star'))")
    pg.click('#bPx');pg.wait_for_function("!document.querySelector('#bPx').disabled",timeout=900000)
    t=pg.inner_text('#pxOut');ok('pixel test of two items (256 states): no defects (a "to look at" may remain: the hair of the water girl lies over the star shirt seen from behind)','נסרקו 256' in t and 'פגם' not in t,t[:120]);pg.screenshot(path=SH+'/E_pixels.png')
    # the looks
    pg.click('#tabs [data-t=combo]');pg.click('#bCbAll');pg.wait_for_function("!document.querySelector('#bCbAll').disabled",timeout=1500000)
    t=pg.inner_text('#cbOut');ok('6 full looks x 128 states: no findings','אין ממצאים' in t and t.count('128 מצבים')==6,t[:160]);pg.screenshot(path=SH+'/F_combos.png')
    # fixes
    pg.click('#tabs [data-t=fix]');pg.click('#bFixImg');pg.wait_for_function("document.querySelectorAll('#fixImgs img').length===2",timeout=300000)
    ok('fixes tab: 2 fixes listed, 2 before / after pictures',pg.evaluate("document.querySelectorAll('#fixTbl input[type=checkbox]').length")==2);pg.screenshot(path=SH+'/G_fixes.png')
    # a fix switched off in the table is really off (the cut comes back), and on again
    off=pg.evaluate("async()=>{document.querySelector('#fixTbl input[data-fix=\"0\"]').click();await new Promise(r=>setTimeout(r,800));const G=__lab.G();return G.OUTFIT.log[0].on}")
    ok('a fix switched off in the table is off',off is False,off)
    pg.evaluate("async()=>{document.querySelector('#fixTbl input[data-fix=\"0\"]').click();await new Promise(r=>setTimeout(r,800))}")
    ok('... and on again',pg.evaluate("__lab.G().OUTFIT.log[0].on")is True)
    # the editor writes a line for a fix
    pg.click('#tabs [data-t=one]');pg.evaluate("async()=>{await __lab.select('wb','a',0,['tshirt_star'])}");pg.click('#tabs [data-t=fix]');pg.click('#bEdCopy');pg.wait_for_timeout(500)
    ok('editor: "create a fix line" writes a ready line',pg.inner_text('#edOut').startswith("{c:'wb',it:'tshirt_star',m:'a',k:[0],op:'set'"),pg.inner_text('#edOut')[:90])
    # new items without hand-made boxes
    pg.click('#tabs [data-t=new]');pg.click('#bDemoShirt');pg.wait_for_timeout(1200);pg.click('#bDemoPack');pg.wait_for_timeout(1500)
    ok('demo items are registered for all characters and poses (1,024 placements each)',pg.evaluate("(()=>{const G=__lab.G();return ['demo_shirt','demo_pack'].every(it=>G.OUTFIT.CH.every(c=>['a','t'].every(m=>[0,1,2,3,4,5,6,7].every(k=>G.OUTFIT.raw(c,it,m,k)))))})()"))
    pg.click('#tabs [data-t=one]')
    pg.evaluate("async()=>{await __lab.select('fb','a',0,['tshirt_hammer','demo_pack'])}");la=pg.inner_text('#layers');pg.screenshot(path=SH+'/H_pack_front.png')
    pg.evaluate("async()=>{await __lab.select('fb','a',4,['tshirt_hammer','demo_pack'])}");lb=pg.inner_text('#layers');pg.screenshot(path=SH+'/H_pack_back.png')
    ok('layer order is dynamic: the backpack is behind the body in the front view and in front of it from behind','מאחורי הגוף' in la and 'מלפני הגוף' in lb,(la.split('\n')[0],lb.split('\n')[3] if len(lb.split('\n'))>3 else ''))
    ok('no errors in the page',not errs,errs[:4])
    b.close()
print('%d/%d passed'%(sum(res),len(res)));sys.exit(0 if all(res) else 1)
