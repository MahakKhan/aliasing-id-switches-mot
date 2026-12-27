"""Part B on MOT17. python labels17.py table | fit. Functions as in notebook 05; only the overlap OV is a parameter."""
from common import *
import multiprocessing as mp
from scipy.optimize import linear_sum_assignment
TR=['SORT','ByteTrack']; COL=['score_sens','box_sens','score','seen','missed','occ','docc','crowd','logh','speed','flicker','jitter']
def center(b): return np.stack([b[:,0]+b[:,2]/2,b[:,1]+b[:,3]/2],1)
def matches(gt,tr,ov):
    last,prev,out={},{},[]
    for t,((gi,gb),(ti,tb)) in enumerate(zip(gt,tr)):
        now={}
        if len(gi) and len(ti):
            s=iou(gb,tb); same=np.array([prev.get(i,-1) for i in gi])[:,None]==np.asarray(ti)[None]
            sc=np.where(s>=ov,1000.*same+s,0); r,c=linear_sum_assignment(-sc); ok=sc[r,c]>0; now=dict(zip(gi[r[ok]],np.asarray(ti)[c[ok]]))
        for i,k in now.items():
            if i in last: out.append((i,t,last[i][1],int(last[i][0]!=k)))
            last[i]=(k,t)
        prev=now
    return pd.DataFrame(out,columns=['id','t','tp','y'])
def people(D,q,ov):
    cut=np.searchsorted(D[:,0],np.arange(q['n']+1)); rows=[]
    for t in range(q['n']):
        x=D[cut[t]:cut[t+1]]; i,b,v=q['ids'][t],q['box'][t],q['vis'][t]; n=len(i)
        if not n: continue
        S,E=np.zeros((8,n)),np.full((8,n,2),np.nan); c,h=center(b),b[:,3:4]
        for k in range(8):
            d=x[x[:,1]==k,2:]; g,j=assign(1-iou(b,d[:,:4]),1-ov); S[k,g]=d[j,4]; E[k,g]=(center(d[j,:4])-c[g])/h[g]
        o=iou(b,b); np.fill_diagonal(o,0); m=(S>0).sum(0); bs=np.full(n,np.nan); a=m>=4
        if a.any(): bs[a]=100*np.sqrt(np.nanvar(E[:,a],0).sum(1))
        rows.append(pd.DataFrame(dict(id=i,t=t,score_sens=S.std(0),box_sens=bs,score=S.mean(0),s0=S[0],ex=E[0,:,0],ey=E[0,:,1],occ=1-v,crowd=o.max(0),logh=np.log(b[:,3]),cx=c[:,0],cy=c[:,1],h=b[:,3])))
    P=pd.concat(rows).sort_values(['id','t']).reset_index(drop=True); g=P.groupby('id'); ok=g.t.diff()==1
    P['speed']=(100*np.hypot(g.cx.diff(),g.cy.diff())/P.h).where(ok); P['flicker']=g.s0.diff().abs().where(ok); P['jitter']=(100*np.hypot(g.ex.diff(),g.ey.diff())).where(ok); P['docc']=g.occ.diff().abs().where(ok)
    P['missed']=(P.s0==0).astype(float); P['seen']=P.s0.where(P.s0>0); return P
def job(a):
    m,s=a; q=load_seq(s); D=np.load(f'{RAW}/02_shift_averaging/dets8_{m}_{s}.npz')['d'].astype(float); cut=np.searchsorted(D[:,0],np.arange(q['n']+1)); gt=list(zip(q['ids'],q['box'])); W={}
    for ov in (.5,.3): P=people(D,q,ov); W[ov]=pd.concat([P[['id','t']],P.groupby('id')[COL].rolling(10,min_periods=1).mean().reset_index(drop=True)],axis=1)
    z=[x[x[:,1]==0,2:] for x in (D[cut[t]:cut[t+1]] for t in range(q['n']))]; out=[]
    for name in TR:
        tr=drop_distractors(run_tracker(name,[(d[:,:4],d[:,4]) for d in z]),q['ign'],gt)
        for lab,op,oy in (('published',.5,.5),('B1',.3,.5),('B2',.3,.3)):
            out.append(matches(gt,tr,oy).merge(W[op],on=['id','t'],how='left').merge(W[op].rename(columns={'t':'tp'}),on=['id','tp'],how='left',suffixes=('','_pre')).assign(model=m,video=s,tracker=name,setting=lab))
    f=f'{N11}/parts/ev_{m}_{s}.pkl'; pd.concat(out).to_pickle(f); return f
# ---- regression, as in notebook 05
def logit(X,y,pen,it=30):
    b=np.zeros(X.shape[1])
    for _ in range(it):
        p=1/(1+np.exp(-np.clip(X@b,-30,30))); d=np.linalg.solve((X*(p*(1-p))[:,None]).T@X+np.diag(pen),X.T@(y-p)-pen*b); b+=np.clip(d,-3,3)
        if abs(d).max()<1e-6: break
    return b
def fit(Z,e,cols): k=e.groupby(['model','tracker']).ngroup().to_numpy(); G=np.eye(k.max()+1)[k]; return logit(np.c_[Z[cols].to_numpy(),G],e.y.to_numpy(float),np.r_[np.ones(len(cols)),np.full(G.shape[1],1e-3)])[:len(cols)]
def per_video(Z,e,cols): return np.array([fit(Z[(e.video==s).to_numpy()],e[(e.video==s).to_numpy()],cols) for s in SEQS])
FL=np.array(list(product((1,-1),repeat=7))); BS=np.random.default_rng(0).integers(0,7,(10000,7))
def summ(B,cols,show,lab):
    r=[]
    for c in show: b=B[:,cols.index(c)]; ci=np.exp(np.percentile(b[BS].mean(1),[2.5,97.5])); r.append({'analysis':lab,'predictor':c,'OR':np.exp(b.mean()),'lo':ci[0],'hi':ci[1],'above 1':f'{(b>0).sum()}/7','p':np.mean(abs(FL@b)>=abs(b.sum())-1e-9)})
    return r
GEO=['occ','docc','crowd','logh','speed']; SENS=['score_sens','box_sens']; RAWC=['score_sens','box_sens','score','occ','docc','crowd','logh','speed','flicker','jitter']
if __name__=='__main__':
    if sys.argv[1]=='table':
        t0=time.time()
        with mp.Pool(2) as p:
            for f in p.imap_unordered(job,list(product(MODELS,SEQS))): print(os.path.basename(f),f'{time.time()-t0:.0f}s',flush=True)
    else:
        E=pd.concat([pd.read_pickle(f'{N11}/parts/ev_{m}_{s}.pkl') for m,s in product(MODELS,SEQS)],ignore_index=True); T=[]
        for lab,e in E.groupby('setting',sort=False):
            e=e.reset_index(drop=True); Z=e[RAWC]; k=Z.notna().all(axis=1); Z=Z[k]; Z=Z.clip(Z.quantile(.001),Z.quantile(.999),axis=1); Z=(Z-Z.mean())/Z.std(); Z['score2']=Z.score**2
            cols=SENS+GEO+['score','score2']; r=summ(per_video(Z,e[k],cols),cols,SENS+['score'],'main')
            def ready(sf):
                C=COL[:10]; Z=e[[c+sf for c in C]].set_axis(C,axis=1); nob=Z.box_sens.isna().to_numpy(float); Z=Z.clip(Z.quantile(.001),Z.quantile(.999),axis=1); Z=((Z-Z.mean())/Z.std()).fillna(0); Z['seen2'],Z['nobox']=Z.seen**2,nob; return Z
            now,pre=ready(''),ready('_pre'); BASE=SENS+GEO+['nobox','seen','seen2']
            for l,z,c in (('A',now,BASE),('B',now,BASE+['missed']),('C',pre,BASE+['missed'])): r+=summ(per_video(z,e,c),c,SENS+['seen']+(['missed'] if 'missed' in c else []),l)
            r=pd.DataFrame(r); r.insert(0,'setting',lab); r['rows'],r['switches']=len(e),int(e.y.sum()); r['mean missed']=e.missed.mean(); T.append(r)
        T=pd.concat(T); T.to_csv(N11+'/out/labels_mot17.csv',index=False); pd.set_option('display.width',220); print(T.round(3).to_string(index=False))
