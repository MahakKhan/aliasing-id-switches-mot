"""Independent recalculation of part A from sweep.csv, written without the functions of compareA.py. Also re-runs a few raw cases with a separate switch counter."""
import csv, itertools, collections, sys
D=collections.defaultdict(dict)
for r in csv.DictReader(open('out/sweep.csv')): D[r['model'],r['tracker'],r['version'],r['video']][round(float(r['tau']),2)]=(float(r['IDSW']),float(r['TP']),float(r['GT']))
V=sorted({k[3] for k in D}); T=sorted(next(iter(D.values())))
def val(k,t):
    for a,b in zip(T,T[1:]):
        if a<=t<=b+1e-12: f=(t-a)/(b-a); return [x+(y-x)*f for x,y in zip(D[k][a],D[k][b])]
def recall(m,n,v,t): z=[val((m,n,v,s),t) for s in V]; return sum(q[1] for q in z)/sum(q[2] for q in z)
def solve(m,n,v,target):
    for a,b in zip(T,T[1:]):
        ra,rb=recall(m,n,v,a),recall(m,n,v,b)
        if rb<=target<=ra: return a+(b-a)*(ra-target)/(ra-rb)
    raise ValueError((m,n,v,target))
for ref,new in (('single','shift'),('light','shift'),('single','light')):
    per=[0]*7
    for m,n in itertools.product(('yolox-s','yolox-m'),('OC-SORT','BoT-SORT')):
        t=solve(m,n,ref,recall(m,n,new,.6)); x=[val((m,n,ref,s),t)[0] for s in V]; y=[val((m,n,new,s),.6)[0] for s in V]; per=[p+100*(b-a)/(sum(x)/7)/4 for p,a,b in zip(per,x,y)]
    k=sum(per); p=sum(abs(sum(a*b for a,b in zip(per,s)))>=abs(k)-1e-9 for s in itertools.product((1,-1),repeat=7))/128
    print(new,'vs',ref,round(k/7,4),'p',p,[round(q,1) for q in per],'leave one out',[round((k-q)/6,1) for q in per])
