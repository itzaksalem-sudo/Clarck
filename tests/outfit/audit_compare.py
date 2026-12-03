# v212: compares two dumps of pixel_audit.py (python3 audit_compare.py OLD.json NEW.json): the states whose findings differ, and the states in which any metric differs (by item and pose).
import json,sys,collections
def flags(r):
    f=[]
    if not r.get('nM'):return f
    if r.get('edge',0)>0:f.append((2,'edge',r['edge']))
    if r.get('float',0)>0:f.append((2,'float',r['float']))
    if r.get('armArea') and r['armHit']/r['armArea']>.12:f.append((1,'arm covered %d%%'%round(100*r['armHit']/r['armArea']),r['armHit']))
    if r.get('skin',0)>.15:f.append((1,'skin %d%%'%round(100*r['skin']),r['skin']))
    return f
A=json.load(open(sys.argv[1]))['state'];B=json.load(open(sys.argv[2]))['state']
key=lambda r:(r['it'],r['c'],r['mode'],r['d'])
a={key(r):r for r in A};b={key(r):r for r in B}
print('states',len(a),len(b),'same keys',set(a)==set(b))
def fs(r):return sorted((f[0],f[1].split(' ')[0]) for f in flags(r))
sev=lambda d:collections.Counter(f[0] for r in d.values() for f in flags(r))
print('findings v211:',dict(sev(a)),'| v212:',dict(sev(b)))
chg=[k for k in a if fs(a[k])!=fs(b.get(k,{}))]
print('states whose findings differ:',len(chg))
for k in chg[:40]:print('  ',k,'v211',[(f[0],f[1]) for f in flags(a[k])],'-> v212',[(f[0],f[1]) for f in flags(b[k])])
# the states whose raw metrics differ at all
num=[k for k in a if any(a[k].get(m)!=b[k].get(m) for m in ('edge','float','armHit','armArea','skin','nM'))]
g=collections.Counter((k[0],k[2]) for k in num);print('states with any metric different:',len(num),'| by (item,pose):',sorted(g.items()))
