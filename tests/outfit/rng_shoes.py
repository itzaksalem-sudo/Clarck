# recompute the plausible band (OUTFIT.RNG) of the seated shoes with the same formula as v211 (make_rng.py): [min - margin, max + margin] over everything that is in the game
#   python3 rng_shoes.py PORT   (prints the band of shoes/t and shoes/a as the engine holds it, and as recomputed from the boxes of the running game)
from playwright.sync_api import sync_playwright
import sys,json
PORT=sys.argv[1]
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-sandbox']
W={'tn':10,'bw':12,'bb':10,'cx':12,'ls':14,'rs':14,'wr':.12}
with sync_playwright() as p:
    b=p.chromium.launch(args=ARGS);pg=b.new_context(viewport={'width':1280,'height':720}).new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__noacct=1;window.__lvKeep=1;window.__fxd={nolimit:1};")
    pg.goto('http://127.0.0.1:%s/index.html'%PORT);pg.wait_for_timeout(4000)
    D=pg.evaluate("""()=>{const o={held:OUTFIT.RNG.shoes,rows:{a:[],t:[]}};
      for(const m of ['a','t'])for(const c of OUTFIT.CH)for(let k=0;k<8;k++){const bx=OUTFIT.box(c,'sneakers',m,k),S=OUTFIT.anc(c,m,k);if(!bx||!S)continue;
        o.rows[m].push({c,k,x:bx[0],y:bx[1],w:bx[2],h:bx[3],S:{neck:S.neck,waist:S.waist,bot:S.bot,head:S.head,x0:S.x0,x1:S.x1,shL:S.shL,shR:S.shR}})}
      return o}""")
    b.close()
def band(rows):
    R={n:[] for n in W}
    for r in rows:
        S=r['S'];x,y,w,h=r['x'],r['y'],r['w'],r['h']
        R['tn'].append(y-S['neck'][1]);R['bw'].append(y+h-S['waist'][1]);R['bb'].append(y+h-S['bot']);R['cx'].append(x+w/2-S['head'][0]);R['wr'].append(w/max(1,S['x1']-S['x0']))
        if r['k'] not in (2,6) and S['shL'] and S['shR']:R['ls'].append(x-S['shL'][0]);R['rs'].append(x+w-S['shR'][0])
    return {n:[round(min(v)-W[n],2) if n=='wr' else int(min(v)-W[n]),round(max(v)+W[n],2) if n=='wr' else int(max(v)+W[n])] for n,v in R.items()},{n:[min(v),max(v)] for n,v in R.items()}
for m in 'at':
    bd,raw=band(D['rows'][m]);print('shoes/%s held by the engine :'%m,json.dumps(D['held'][m],separators=(',',':')))
    print('shoes/%s recomputed         :'%m,json.dumps(bd,separators=(',',':')));print('     raw min/max            :',json.dumps(raw,separators=(',',':')));print('     same as held:',bd==D['held'][m])
print('errs',errs[:2])
