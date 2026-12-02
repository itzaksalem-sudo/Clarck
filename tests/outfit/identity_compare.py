# Compares the fingerprints of v210 and v211 (identity_dump.py): every state that v211 did not mean to change must be pixel-identical.
#   python3 identity_compare.py v210.json v211.json [report.json]
import json,sys,collections
a=json.load(open(sys.argv[1]));b=json.load(open(sys.argv[2]))
A=a['states'];B=b['states'];rep=sys.argv[3] if len(sys.argv)>3 else None
KS={0,1,3,4,5,7}
cat=collections.Counter();bad=[];changed=collections.defaultdict(list);padchg=[]
for key in sorted(set(A)|set(B)):
    if key not in A or key not in B:bad.append(('missing',key));continue
    L,c,m,k=key.split('|');L=L.split('+');k=int(k);x=A[key];y=B[key]
    d1=(c=='eg' and m=='t' and 'cape' in L)
    d2=(c=='eg' and m=='t' and 'tshirt_star' in L and k in KS)
    if x['f']==y['f'] and (x['px'],x['pt'],x['o'])==(y['px'],y['pt'],y['o']):cat['identical']+=1
    elif d1 or d2:cat['changed by a fix (D1 / D2)']+=1;changed['D1' if d1 and not (d2 and 'cape' not in L) else 'D2'].append(key)
    else:bad.append(('UNEXPECTED change',key,x,y))
tot=len(set(A)&set(B))
print('states compared:',tot)
for k_,v in cat.most_common():print('  ',k_,v)
print('looks:',len(a['looks']),'| v210 states',len(A),'| v211 states',len(B))
# which states changed by a fix, grouped by (what changed)
grp=collections.Counter((k.split('|')[1],k.split('|')[2],int(k.split('|')[3])) for ks in changed.values() for k in ks)
print('changed by a fix, distinct (char,pose,view):',len(grp),sorted(grp)[:20])
print('looks with cape on eg seated that changed:',sum(1 for k in changed.get('D1',[])),'| star shirt eg seated views changed:',sum(1 for k in changed.get('D2',[])))
print('UNEXPECTED:',len(bad))
for q in bad[:20]:print('  ',q)
ok=not bad
if rep:json.dump({'compared':tot,'counts':dict(cat),'unexpected':[list(map(str,q)) for q in bad],'changed':changed,'pad':padchg},open(rep,'w'))
print('RESULT','PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
