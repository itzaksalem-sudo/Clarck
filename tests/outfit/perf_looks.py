# Is a difference in the time to build ONE kind of look (e.g. the seated hammer) real, or noise?  perf_modes.py builds every look once per session, so a garbage collection or a JIT step can land in any look;
# here each look is built REPS times in a row (seated strip of the 8 characters), and the MEDIAN of the repetitions is compared.  Alternating browsers (A B, B A, ...).
#   python3 perf_looks.py PORT_OLD PORT_NEW [sessions] [reps]
from playwright.sync_api import sync_playwright
import sys,statistics,json
P0,P1=sys.argv[1],sys.argv[2];N=int(sys.argv[3]) if len(sys.argv)>3 else 4;REPS=int(sys.argv[4]) if len(sys.argv)>4 else 12
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-sandbox']
INIT="window.__noacct=1;window.__lvKeep=1;window.__fxd={nolimit:1};window.requestAnimationFrame=function(){return 0};"
LOOKS=[['hammer'],['crown'],['umbrella'],['cape'],['tshirt_star','shorts_light','sneakers'],['cap_all','tshirt_star','scarf','shorts_light','sneakers','cape','hammer']]
BUILD="""async([looks,reps])=>{const u0=HAT.url;HAT.url=async cv=>cv;const sigOf=(c,items)=>items.map(it=>({s:it==='hat'?'cap':OSLOT[OUTD.slot[it]],id:it==='hat'?'hat_'+c[0]:'pz:'+it})).sort((a,b)=>OSL.indexOf(a.s)-OSL.indexOf(b.s)).map(p=>p.id).join('+');
 const out=[];
 for(let li=0;li<looks.length;li++){const items=looks[li];const per=[];
  for(let r=0;r<reps;r++){let sum=0;for(const c of CHS){const sig=sigOf(c,items);if(!HAT.ok(c,sig))continue;const a=performance.now();await HAT.build(c,'t',null,sig);sum+=performance.now()-a}per.push(sum)}
  out.push(per)}
 HAT.url=u0;return out}"""
def one(port):
    with sync_playwright() as p:
        b=p.chromium.launch(args=ARGS);pg=b.new_context(viewport={'width':1280,'height':720}).new_page();pg.add_init_script(INIT)
        pg.goto('http://127.0.0.1:%s/index.html'%port,wait_until='load');pg.wait_for_timeout(4500)
        pg.evaluate(BUILD,[LOOKS,2])        # warm-up
        r=pg.evaluate(BUILD,[LOOKS,REPS]);b.close()
    return r
R={P0:[],P1:[]}
for s in range(N):
    for port in ((P0,P1) if s%2==0 else (P1,P0)):R[port].append(one(port))
print('seated strip of the 8 characters, ms (median of %d repetitions per session; then the median of %d sessions)'%(REPS,N))
for li,l in enumerate(LOOKS):
    m={p:statistics.median(statistics.median(R[p][s][li]) for s in range(N)) for p in (P0,P1)}
    sess={p:[round(statistics.median(R[p][s][li]),1) for s in range(N)] for p in (P0,P1)}
    print('%-72s old %6.1f | new %6.1f  (%+.0f%%)   sessions old %s new %s'%('+'.join(l)[:72],m[P0],m[P1],100*(m[P1]/m[P0]-1),sess[P0],sess[P1]))
json.dump({'R':R,'looks':LOOKS},open('perf_looks.json','w'))
