"""Part B on DanceTrack, check C (SORT and ByteTrack). Reuses step 7's code; only the overlap changes. python labelsD.py table | fit"""
import sys; sys.path.insert(0,'E:/Claude/mot-aliasing/nb07'); mode=sys.argv[1] if len(sys.argv)>1 else ''; sys.argv=['x','none']
import inspect, check_c as C; from check_c import *
N='E:/Claude/mot-aliasing/nb11'
def loose(f,ov):
    s=inspect.getsource(f); a=s.replace('d[:, :4]), .5)',f'd[:, :4]), {1-ov})').replace('s >= .5',f's >= {ov}'); assert ov==.5 or a!=s; g=dict(vars(C)); exec(a,g); return g[f.__name__]
def job(a):
    m,s=a; q=load_dance(s,500); z=np.load(f'{R}/dets_{m}_{s}.npz'); X,L=z['shift'].astype(float),z['light'].astype(float); out=[]
    MAINOV=float(os.environ.get('OV','.3')); P=(people if MAINOV==.5 else loose(people,.3))(X,L,q); W=pd.concat([P[['id','t']],P.groupby('id')[COL].rolling(10,min_periods=1).mean().reset_index(drop=True)],axis=1)
    X0=X[X[:,1]==0]; cut=np.searchsorted(X0[:,0],np.arange(q['n']+1)); D=[X0[cut[t]:cut[t+1],2:] for t in range(q['n'])]; gt=list(zip(q['ids'],q['box']))
    for name in NAMES[:2]:
        tr=track(name,D,.6,[None]*q['n'])
        for lab,oy in ((('published',.5),) if MAINOV==.5 else (('B1',.5),('B2',.3))): out.append((matches if oy==.5 else loose(matches,oy))(gt,tr).merge(W.rename(columns={'t':'tp',**{c:c+'_pre' for c in COL}}),on=['id','tp'],how='left').assign(model=m,video=s,tracker=name,setting=lab))
    f=f'{N}/parts/dev{"5" if MAINOV==.5 else ""}_{m}_{s}.pkl'; pd.concat(out).to_pickle(f); return f
if __name__=='__main__':
    if mode=='table':
        import multiprocessing as mp; t0=time.time()
        with mp.Pool(2) as p:
            for i,f in enumerate(p.imap_unordered(job,list(product(MODELS,SEQS))),1): print(i,os.path.basename(f),f'{time.time()-t0:.0f}s',flush=True)
    else:
        E=pd.concat([pd.read_pickle(f'{N}/parts/{k}_{m}_{s}.pkl') for k in ('dev5','dev') for m,s in product(MODELS,SEQS)],ignore_index=True); T=[]
        for lab,e in E.groupby('setting',sort=False):
            e=e.reset_index(drop=True); r=pd.DataFrame(summary(per_video(ready(e,'_pre'),e,C_COLS),C_COLS,['score_sens','box_sens','seen','missed'],'C')); r.insert(0,'setting',lab); r['rows'],r['switches']=len(e),int(e.y.sum()); T.append(r)
        T=pd.concat(T); T.to_csv(N+'/out/labels_dance.csv',index=False); print(T.round(5).to_string(index=False))
