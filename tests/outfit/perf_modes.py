# Where does a difference in the time to build the dressed pictures come from?  The same builds as perf_compare.py, but the times are kept per kind:
# standing ('a', one build per view) and seated ('t', the strip of 8 views), and per look.  Alternating browsers, N rounds each.
#   python3 perf_modes.py PORT_OLD PORT_NEW [rounds] [out.json]      (run it when the machine is quiet; rounds should be even: A B, B A, ...)
from playwright.sync_api import sync_playwright
import sys,json,statistics
P0,P1=sys.argv[1],sys.argv[2];N=int(sys.argv[3]) if len(sys.argv)>3 else 4;OUT=sys.argv[4] if len(sys.argv)>4 else 'perf_modes.json'
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-sandbox']
INIT="window.__noacct=1;window.__lvKeep=1;window.__fxd={nolimit:1};window.requestAnimationFrame=function(){return 0};"
LOOKS=[['tshirt_hammer'],['tshirt_star','shorts_light','sneakers'],['tshirt_squirrel','shorts_dark','sneakers','scarf'],['cape'],['cap_all'],['crown'],['hammer'],['umbrella'],
       ['cap_all','tshirt_star','scarf','shorts_light','sneakers','cape','hammer'],['crown','tshirt_hammer','scarf','cargo_navy','sneakers','cape','hammer'],
       ['hat','tshirt_squirrel','shorts_dark','sneakers'],['tshirt_star','cargo_navy','sneakers','cape','umbrella']]
BUILD="""async(looks)=>{const u0=HAT.url;HAT.url=async cv=>cv;const sigOf=(c,items)=>items.map(it=>({s:it==='hat'?'cap':OSLOT[OUTD.slot[it]],id:it==='hat'?'hat_'+c[0]:'pz:'+it})).sort((a,b)=>OSL.indexOf(a.s)-OSL.indexOf(b.s)).map(p=>p.id).join('+');
 const out=[];
 for(let li=0;li<looks.length;li++){const items=looks[li];for(const c of CHS){const sig=sigOf(c,items);if(!HAT.ok(c,sig))continue;
  for(let k=0;k<8;k++){const a=performance.now();await HAT.build(c,'a',HATI[k],sig);out.push(['a',li,c,k,performance.now()-a])}
  const a=performance.now();await HAT.build(c,'t',null,sig);out.push(['t',li,c,-1,performance.now()-a])}}
 HAT.url=u0;return out}"""
def one(port):
    with sync_playwright() as p:
        b=p.chromium.launch(args=ARGS);pg=b.new_context(viewport={'width':1280,'height':720}).new_page();pg.add_init_script(INIT)
        pg.goto('http://127.0.0.1:%s/index.html'%port,wait_until='load');pg.wait_for_timeout(4500)
        pg.evaluate(BUILD,LOOKS)            # warm-up of everything (decode of the atlases, JIT)
        r=pg.evaluate(BUILD,LOOKS);b.close()
    return r
R={P0:[],P1:[]};ORDER=[]
for rnd in range(N):
    # alternating order (A B, B A, A B, ...): the machine drifts (the same code gets slower from one browser session to the next), and a fixed order would charge the drift to the second version
    for port in ((P0,P1) if rnd%2==0 else (P1,P0)):R[port].append(one(port));ORDER.append((port,round(sum(r[4] for r in R[port][-1]))))
def stat(port,mode,sel=lambda r:True):
    per=[]   # median over the rounds, build by build
    n=len(R[port][0])
    for i in range(n):
        if R[port][0][i][0]==mode and sel(R[port][0][i]):per.append(statistics.median(R[port][r][i][4] for r in range(N)))
    per.sort();return {'n':len(per),'median':round(per[len(per)//2],2),'p90':round(per[int(len(per)*.9)],2),'sum':round(sum(per),1)}
print('port   kind  n   median   p90    sum (ms; each build = median of %d rounds)'%N)
for mode in ('a','t'):
    for port in (P0,P1):print(port,mode,stat(port,mode))
for li in range(len(LOOKS)):
    row=[]
    for port in (P0,P1):row.append(stat(port,'t',lambda r:r[1]==li)['sum'])
    print('look %2d %-60s seated sum old %.1f ms | new %.1f ms  (%+.0f%%)'%(li,'+'.join(LOOKS[li])[:60],row[0],row[1],100*(row[1]/row[0]-1) if row[0] else 0))
print('sessions in the order they ran (port, total ms of all builds):',ORDER)
tot={p:[sum(r[4] for r in R[p][i]) for i in range(N)] for p in (P0,P1)}
print('total of all builds, per port, median of %d sessions: old %.0f ms | new %.0f ms (%+.1f%%)'%(N,statistics.median(tot[P0]),statistics.median(tot[P1]),100*(statistics.median(tot[P1])/statistics.median(tot[P0])-1)))
json.dump({'R':R,'looks':LOOKS,'order':ORDER},open(OUT,'w'))
