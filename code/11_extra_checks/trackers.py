"""Part A. python trackers.py run OC-SORT | run BoT-SORT | check"""
from common import *
import multiprocessing as mp
def job(a):
    names,m,s,vs,taus,tag=a; f=f'{N11}/parts/{tag}_{m}_{s}.csv'
    if os.path.exists(f): return f,0
    t0=time.time(); q=load_seq(s); gt=list(zip(q['ids'],q['box'])); D=versions(m,s,q['n'],vs); w=np.load(f'{N11}/camera/camera_{s}.npz')['w'] if 'BoT-SORT' in names else [None]*q['n']; assert len(w)==q['n']
    rows=[]
    for v,tau,name in product(vs,taus,names):
        e=evaluate(gt,drop_distractors(track(name,D[v],tau,w),q['ign'],gt),hota=False); rows.append(dict(model=m,video=s,version=v,tau=tau,tracker=name,**{k:float(e[k]) for k in ('IDSW','IDTP','GT','PR','TP')}))
    pd.DataFrame(rows).to_csv(f,index=False); return f,time.time()-t0
if __name__=='__main__':
    if sys.argv[1]=='run': n=sys.argv[2]; A=[([n],m,s,('single','shift','light','noise'),TAUS,n) for m,s in product(MODELS,['MOT17-04','MOT17-02','MOT17-10','MOT17-11','MOT17-13','MOT17-05','MOT17-09'])]
    else: A=[(['SORT','ByteTrack'],m,s,('single','shift','light','noise'),[.6],'check') for m,s in product(MODELS,SEQS)]
    with mp.Pool(3) as p:
        for i,(f,t) in enumerate(p.imap_unordered(job,A),1): print(i,len(A),os.path.basename(f),f'{t:.0f}s',flush=True)
