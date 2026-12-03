# v212: dump the fingerprints of the working copy (as identity_check.py does) and CLASSIFY every difference against a base dump / the golden file: a change is allowed only in the states that the rule names.
# The dump it writes is a valid golden file (cp OUT.json golden_fingerprints.json), so an intended change is checked and recorded with one run.
#   python3 identity_classify.py PORT BASE.json OUT.json RULE      RULE = shoes | shirt | both | none
# shoes: a state may differ only if its look has sneakers, the pose is seated (t), the character is not eg, and the view is one of 1,2,3,5,6,7 (the whole seated shoes of v212).
# shirt: only if the look has the squirrel shirt (the collar and shoulders of v212).   both: either of the two.   none: no change at all.
import sys,json,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import identity_lib as L
PORT,BASE,OUT,RULE=sys.argv[1:5]
cur=L.dump(PORT,log=lambda s:print(s,flush=True))
json.dump(L.compact(cur),open(OUT,'w'),separators=(',',':'));print('dump written',OUT,len(cur['states']),'states',flush=True)
base=L.expand(json.load(open(BASE)))['states'];now=cur['states']
diff=[k for k in sorted(set(base)|set(now)) if base.get(k)!=now.get(k)]
def expected(key):
    look,c,m,k=key.split('|');items=look.split('+');k=int(k)
    if RULE=='shoes':return 'sneakers' in items and m=='t' and c!='eg' and k in (1,2,3,5,6,7)
    if RULE=='shirt':return 'tshirt_squirrel' in items
    if RULE=='both':return ('sneakers' in items and m=='t' and c!='eg' and k in (1,2,3,5,6,7)) or 'tshirt_squirrel' in items       # v212 = the whole seated shoes + the collar and shoulders of the squirrel shirt
    return False
exp=[k for k in diff if expected(k)];bad=[k for k in diff if not expected(k)]
print('states in base',len(base),'| now',len(now),'| different',len(diff),'| expected',len(exp),'| UNEXPECTED',len(bad),'| page errors',cur['errs'][:3])
g=collections.Counter((k.split('|')[1],k.split('|')[3]) for k in exp);print('expected by (char,view):',sorted(g.items()))
for k in bad[:40]:print('  UNEXPECTED',k,base.get(k),now.get(k))
# which states that the rule allows did NOT change (shoes hidden or the same)?
allow=[k for k in now if expected(k)];same=[k for k in allow if base.get(k)==now.get(k)]
print('allowed states',len(allow),'| allowed but unchanged',len(same),same[:12])
print('RESULT','PASS' if not bad and not cur['errs'] else 'FAIL')
