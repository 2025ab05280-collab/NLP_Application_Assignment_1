import csv,re
from collections import Counter
from difflib import SequenceMatcher
from app import correct
def edits(s,t):
    a=re.findall(r'\w+|[^\w\s]',s);b=re.findall(r'\w+|[^\w\s]',t)
    return Counter((i,j,tuple(b[k:l])) for op,i,j,k,l in SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if op!='equal')
def div(a,b):return a/b if b else 0
rows=list(csv.DictReader(open('test.csv',encoding='utf8'))); details=[]; summary=[]
for mode in ('t5',):
    tp=fp=fn=exact=controls=over=0
    for r in rows:
        s,t=r['source'],r['target']; pred=correct(s,mode)['corrected']; gold=edits(s,t); got=edits(s,pred); hit=sum((gold&got).values());tp+=hit;fp+=sum(got.values())-hit;fn+=sum(gold.values())-hit;exact+=pred==t;controls+=s==t;over+=s==t and pred!=s
        details.append(dict(mode=mode,source=s,target=t,prediction=pred,category=r['category'],exact=pred==t,overcorrection=s==t and pred!=s))
    p=div(tp,tp+fp);r=div(tp,tp+fn);summary.append(dict(mode=mode,precision=p,recall=r,f05=div(1.25*p*r,.25*p+r),accuracy=div(exact,len(rows)),overcorrection=div(over,controls)))
for name,data in [('metrics.csv',summary),('predictions.csv',details)]:
    with open(name,'w',newline='',encoding='utf8') as f:w=csv.DictWriter(f,fieldnames=data[0]);w.writeheader();w.writerows(data)
print(summary)
