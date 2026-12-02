# Performance of v211 against v210 (the backup), measured in the same browser, one after the other, three rounds: the size of the page, the time to load it, the memory after the load,
# the time to build the dressed pictures (the real work of the clothes: HAT.build of 12 looks x 8 characters x (8 standing + the seated strip)), and the cost of the two functions that the
# game calls in every frame for a dressed character (HAT.padPx, HAT.lg).  Nothing else of the engine runs per frame.
#   python3 perf_compare.py PORT_V210 PORT_V211 [out.json]       (run it when the machine is quiet)
from playwright.sync_api import sync_playwright
import sys,json,statistics,gzip,urllib.request
P0,P1=sys.argv[1],sys.argv[2];OUT=sys.argv[3] if len(sys.argv)>3 else 'perf_compare.json'
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-sandbox']
INIT="window.__noacct=1;window.__lvKeep=1;window.__fxd={nolimit:1};window.requestAnimationFrame=function(){return 0};"
LOOKS=[['tshirt_hammer'],['tshirt_star','shorts_light','sneakers'],['tshirt_squirrel','shorts_dark','sneakers','scarf'],['cape'],['cap_all'],['crown'],['hammer'],['umbrella'],
       ['cap_all','tshirt_star','scarf','shorts_light','sneakers','cape','hammer'],['crown','tshirt_hammer','scarf','cargo_navy','sneakers','cape','hammer'],
       ['hat','tshirt_squirrel','shorts_dark','sneakers'],['tshirt_star','cargo_navy','sneakers','cape','umbrella']]
BUILD="""async(looks)=>{const u0=HAT.url;HAT.url=async cv=>cv;const sigOf=(c,items)=>items.map(it=>({s:it==='hat'?'cap':OSLOT[OUTD.slot[it]],id:it==='hat'?'hat_'+c[0]:'pz:'+it})).sort((a,b)=>OSL.indexOf(a.s)-OSL.indexOf(b.s)).map(p=>p.id).join('+');
 const per=[];let n=0;const t0=performance.now();
 for(const items of looks)for(const c of CHS){const sig=sigOf(c,items);if(!HAT.ok(c,sig))continue;
  for(let k=0;k<8;k++){const a=performance.now();await HAT.build(c,'a',HATI[k],sig);per.push(performance.now()-a);n++}
  const a=performance.now();await HAT.build(c,'t',null,sig);per.push(performance.now()-a);n++}
 HAT.url=u0;per.sort((a,b)=>a-b);return {n,total:performance.now()-t0,median:per[per.length>>1],p90:per[Math.floor(per.length*.9)]}}"""
FRAME="""()=>{const sigs=['pz:cape','pz:tshirt_star+pz:shorts_light+pz:sneakers','pz:tshirt_star+pz:shorts_light+pz:sneakers+pz:cape+pz:hammer'];let acc=0;const N=60000;
 const t0=performance.now();for(let i=0;i<N;i++){const c=CHS[i&7],s=sigs[i%3];const p=HAT.padPx(c,i&1?'a':'t',s);acc+=p[0]+p[1]}const t1=performance.now();
 let m=0;for(let i=0;i<N;i++){const c=CHS[i&7];const g=HAT.lg(c+HATI[i&7]+'|'+sigs[i%3]);if(g)m++}const t2=performance.now();
 return {padPx_us:1000*(t1-t0)/N,lg_us:1000*(t2-t1)/N,acc,m}}"""
def one(port):
    with sync_playwright() as p:
        b=p.chromium.launch(args=ARGS);pg=b.new_context(viewport={'width':1280,'height':720}).new_page();pg.add_init_script(INIT)
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto('http://127.0.0.1:%s/index.html'%port,wait_until='load');pg.wait_for_timeout(4500)
        nav=pg.evaluate("(()=>{const n=performance.getEntriesByType('navigation')[0];return {dcl:n.domContentLoadedEventEnd,load:n.loadEventEnd}})()")
        mem=pg.evaluate("performance.memory?performance.memory.usedJSHeapSize/1048576:null")
        pg.evaluate(BUILD,LOOKS[:2])      # warm-up (decode of the atlases)
        bd=pg.evaluate(BUILD,LOOKS);fr=pg.evaluate(FRAME);b.close()
    return {'dcl':nav['dcl'],'load':nav['load'],'heapMB':mem,'build':bd,'frame':fr,'errs':errs[:3]}
def size(port):
    raw=urllib.request.urlopen('http://127.0.0.1:%s/index.html'%port).read();return len(raw),len(gzip.compress(raw,6))
R={'v210':[],'v211':[]}
for rnd in range(3):
    for tag,port in (('v210',P0),('v211',P1)):
        r=one(port);R[tag].append(r);print(rnd,tag,'load %d ms | heap %.1f MB | build median %.1f ms p90 %.1f ms (%d builds, %d ms) | padPx %.2f us, lg %.2f us'%(r['load'],r['heapMB'] or 0,r['build']['median'],r['build']['p90'],r['build']['n'],r['build']['total'],r['frame']['padPx_us'],r['frame']['lg_us']),flush=True)
med=lambda tag,f:statistics.median(f(r) for r in R[tag])
S={'size':{'v210':size(P0),'v211':size(P1)}}
for k,f in (('load_ms',lambda r:r['load']),('dcl_ms',lambda r:r['dcl']),('heap_MB',lambda r:r['heapMB'] or 0),('build_median_ms',lambda r:r['build']['median']),('build_p90_ms',lambda r:r['build']['p90']),('build_total_ms',lambda r:r['build']['total']),('padPx_us',lambda r:r['frame']['padPx_us']),('lg_us',lambda r:r['frame']['lg_us'])):
    S[k]={'v210':round(med('v210',f),2),'v211':round(med('v211',f),2)}
S['errs']=[r['errs'] for tag in R for r in R[tag] if r['errs']]
print(json.dumps(S,indent=1));json.dump({'rounds':R,'summary':S},open(OUT,'w'))
sys.exit(0 if not S['errs'] else 1)
