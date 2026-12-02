# load the game, run the geometric self-test of the OUTFIT module: anchors, the fixes, the audit of every item on every state, and the sensitivity of the detectors (the two v210 defects must be found again when their old boxes are put back)
from playwright.sync_api import sync_playwright
import sys,json,collections,os
HERE=os.path.dirname(os.path.abspath(__file__))
PORT=sys.argv[1]
ARGS=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-gpu-sandbox']
OLD=json.load(open(os.path.join(HERE,'v210_boxes.json')))      # the boxes of v210 of the two defects (the earth girl seated: the cape and the star shirt)
with sync_playwright() as p:
    b=p.chromium.launch(args=ARGS)
    pg=b.new_context(viewport={'width':1280,'height':720}).new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.__noacct=1;window.__lvKeep=1;window.__fxd={nolimit:1};")
    pg.goto('http://127.0.0.1:%s/index.html'%PORT);pg.wait_for_timeout(4000)
    r=pg.evaluate("""()=>({log:OUTFIT.log,anc:OUTFIT.checkAnchors(),audit:OUTFIT.audit(),n:Object.keys(OUTD.slot).length})""")
    ok=True
    print('items',r['n'])
    print('fix log:');[print('  ',l['c'],l['it'],l['m'],l['k'],l['op'],l['v'],'boxes:',l['n']) for l in r['log']]
    print('anchor problems:',len(r['anc']))
    au=r['audit'];print('audit problems after the fixes:',len(au));[print('  ',q['c'],q['it'],q['m'],q['k'],q['rule'],q['sev'],q['msg'][:110]) for q in au[:30]]
    ok&=len(r['anc'])==0 and len(au)==0
    # sensitivity: put the v210 boxes back and look at what the detectors say
    s=pg.evaluate("""(old)=>{const o={};
      const keep={cape:OUTD.pl.eg.cape.t,star:OUTD.pl.eg.tshirt_star.t};
      OUTD.pl.eg.cape.t=old.eg.cape.t;OUTD.pl.eg.tshirt_star.t=old.eg.tshirt_star.t;
      o.cape=[];o.star=[];for(let k=0;k<8;k++){o.cape.push(OUTFIT.check('eg','cape','t',k).map(q=>q.rule));o.star.push(OUTFIT.check('eg','tshirt_star','t',k).map(q=>q.rule))}
      OUTD.pl.eg.cape.t=keep.cape;OUTD.pl.eg.tshirt_star.t=keep.star;return o}""",OLD)
    print('v210 eg cape seated, rules found per view:',s['cape']);print('v210 eg star seated, rules found per view:',s['star'])
    capeok=all('cut-bottom' in x for x in s['cape']); staro=[k for k in (0,1,3,4,5,7) if 'hangs' in s['star'][k]]
    print('detector finds the cape cut in all 8 views:',capeok,'| finds the star hem hanging in views',staro)
    ok&=capeok and set([3,4,5])<=set(staro)

    # v211 (2): the rules of the neighbouring views, the fit modes of new items, the flag nb
    x=pg.evaluate("""()=>{const o={};const b=OUTD.pl.wb.tshirt_star.a;
      const keep=b[3].slice();b[3][3]+=60;o.jump=[2,3].map(k=>OUTFIT.check('wb','tshirt_star','a',k).map(q=>q.rule));b[3].splice(0,b[3].length,...keep);
      o.jump_restored=[2,3].map(k=>OUTFIT.check('wb','tshirt_star','a',k).map(q=>q.rule));
      const k4=b[4].slice();b[4][2]=Math.round(b[4][2]*1.7);b[4][3]=Math.round(b[4][3]*1.7);o.qjump=[3,4].map(k=>OUTFIT.check('wb','tshirt_star','a',k).map(q=>q.rule));b[4].splice(0,b[4].length,...k4);
      // fit modes: the box keeps the proportions of the picture
      const err={};for(const fm of ['contain','width','height']){const id='t_fit_'+fm;OUTFIT.reg(id,{cat:'shirt',ref:'tshirt_hammer',fit:fm,adj:{sy:1.15}},OUTD.src.tshirt_star);let worst=0,n=0;
        for(const c of OUTFIT.CH)for(const m of ['a','t'])for(let k=0;k<8;k++){const r=OUTFIT.raw(c,id,m,k);if(!r||!OUTFIT.plain(r))continue;const a=OUTFIT.art(c,id,m,k,r);if(!a)continue;const q=(r[2]/r[3])/(a[2]/a[3]);worst=Math.max(worst,Math.abs(q-1));n++}
        err[fm]={worst:+worst.toFixed(3),n}}
      o.fit=err;
      // nb: a backpack in the category cape is not tested against the bands of the capes
      OUTFIT.reg('t_pack1',{cat:'cape',ref:'cape',adj:{sx:.4,sy:.4,dy:80}});OUTFIT.reg('t_pack2',{cat:'cape',ref:'cape',adj:{sx:.4,sy:.4,dy:80},nb:1});
      const cnt=id=>OUTFIT.audit([id]).filter(q=>q.rule.startsWith('band:')).length;o.band_without_nb=cnt('t_pack1');o.band_with_nb=cnt('t_pack2');
      return o}""")
    print('jump rule (wb star standing, hem of view d+60 px): views dr(k=2)/ur(k=3) ->',x['jump'],'| restored ->',x['jump_restored'])
    print('qjump rule (view u enlarged 1.7x): views ur(k=3)/u(k=4) ->',x['qjump'])
    print('fit modes: worst deviation of w/h from the proportions of the picture',x['fit'])
    print('band findings of a backpack without / with nb:',x['band_without_nb'],x['band_with_nb'])
    ok&=all('jump' in x['jump'][i] for i in (0,1)) and not any('jump' in r or 'qjump' in r for r in x['jump_restored'])
    ok&=all('qjump' in x['qjump'][i] for i in (0,1))
    ok&=all(v['worst']<0.03 and v['n']>0 for v in x['fit'].values()) and x['band_without_nb']>0 and x['band_with_nb']==0
    # the room above the picture (OUTD.def[it].pt): no shipped item needs it today, but a new tall item can ask for it in its definition; the check rule cut-top must take the room into account
    y=pg.evaluate("""()=>{const o={};const d=OUTD.def.cape,old=d.pt;o.before=HAT.padPx('wb','a','pz:cape');d.pt=7;o.after=HAT.padPx('wb','a','pz:cape');o.seated=HAT.padPx('wb','t','pz:cape');
      const b=OUTD.pl.wb.cape.a[0],keep=b.slice();b[1]=-6;d.pt=0;o.cut=OUTFIT.check('wb','cape','a',0).map(q=>q.rule);d.pt=7;o.nocut=OUTFIT.check('wb','cape','a',0).map(q=>q.rule);b.splice(0,b.length,...keep);
      if(old===undefined)delete d.pt;else d.pt=old;o.restored=HAT.padPx('wb','a','pz:cape');return o}""")
    print('room above (def.pt):',y)
    ok&=y['before'][1]==0 and y['after'][1]==7 and y['seated'][1]==0 and 'cut-top' in y['cut'] and 'cut-top' not in y['nocut'] and y['restored'][1]==0
    if len(sys.argv)>2:json.dump(au,open(sys.argv[2],'w'))
    print('errs',errs[:10]);print('RESULT','PASS' if ok and not errs else 'FAIL');b.close()
