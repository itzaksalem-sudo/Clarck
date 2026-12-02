# The regression test of the outfit engine: the dressed picture of every state of 74 looks (9,472 states) must be pixel-identical to the golden fingerprints (golden_fingerprints.json).
# A change that moves a garment changes the fingerprint of exactly the states it moves; if that was meant, run once with --update and commit the new golden file together with the change.
#   python3 identity_check.py PORT [--update]
import sys,json,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import identity_lib as L
PORT=sys.argv[1];G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'golden_fingerprints.json')
cur=L.dump(PORT)
if '--update' in sys.argv:
    json.dump(L.compact(cur),open(G,'w'),separators=(',',':'));print('golden written:',G,len(cur['states']),'states');sys.exit(0)
gold=L.expand(json.load(open(G)));A=gold['states'];B=cur['states'];diff=[k for k in sorted(set(A)|set(B)) if A.get(k)!=B.get(k)]
g=collections.Counter((k.split('|')[0],k.split('|')[1],k.split('|')[2]) for k in diff)
print('states compared:',len(set(A)&set(B)),'| different:',len(diff),'| in different looks/characters/poses:',len(g),'| page errors:',cur['errs'][:3])
for (l,c,m),n in list(g.items())[:25]:print('  ',l,c,m,n,'views')
print('RESULT','PASS' if not diff and not cur['errs'] else 'FAIL');sys.exit(0 if not diff and not cur['errs'] else 1)
