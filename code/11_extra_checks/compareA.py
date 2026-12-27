"""Part A comparison at equal recall; method of steps 3, 4 and 6."""
from common import *; import glob
S=pd.concat([pd.read_csv(f) for n in ('OC-SORT','BoT-SORT') for f in sorted(glob.glob(f'{N11}/parts/{n}_*.csv'))]); assert len(S)==2*2*7*4*11,len(S); S.to_csv(N11+'/out/sweep.csv',index=False)
S3=pd.read_csv(RES+'/03_recall_control/sweep.csv').replace({'version':{'average 8':'shift'}}).query("version in ['single','shift']"); S4=pd.read_csv(RES+'/04_ensemble_control/sweep.csv').query("version in ['light','noise']")
COLS=['IDSW','IDTP','GT','PR','TP']; X=pd.concat([S,S3,S4]); X['tau']=X.tau.round(2); g=X.groupby(['model','tracker','version','tau','video'])[COLS].mean(); T=list(TAUS)
NEW=['OC-SORT','BoT-SORT']; OLD=['SORT','ByteTrack']; A={k:np.stack([g.loc[(*k,t)].loc[SEQS].to_numpy() for t in T]) for k in product(MODELS,OLD+NEW,('single','shift','light','noise'))}
FL=np.array(list(product((1,-1),repeat=7))); BS=np.random.default_rng(0).integers(0,7,(10000,7)); pv=lambda d:np.mean(abs(FL@d)>=abs(d.sum())-1e-9)
at=lambda a,t:np.array([[np.interp(t,T,a[:,v,c]) for c in range(5)] for v in range(7)]); rec=lambda x:x[...,4].sum(-1)/x[...,2].sum(-1)
def match(a,target): r=rec(a); o=np.argsort(r); return float(np.interp(target,r[o],np.array(T)[o])),bool(r.min()<=target<=r.max())
I=lambda z:200*z[:,1].sum()/(z[:,2].sum()+z[:,3].sum()); det,over=[],[]
for (v,ref),how in product([('shift','single'),('shift','light'),('light','single'),('shift','noise'),('noise','single')],('reference matched','version matched')):
    D={}
    for m,n in product(MODELS,OLD+NEW):
        a,b=A[m,n,ref],A[m,n,v]; ta=tb=.6
        if how=='reference matched': ta,ok=match(a,rec(at(b,.6)))
        else: tb,ok=match(b,rec(at(a,.6)))
        x,y=at(a,ta),at(b,tb); d=y[:,0]-x[:,0]; D[m,n]=100*d/x[:,0].mean()
        det.append({'version':v,'vs':ref,'matching':how,'model':m,'tracker':n,'thr version':tb,'thr ref':ta,'in range':ok,'recall':100*rec(y),'IDSW version':y[:,0].sum(),'IDSW ref':x[:,0].sum(),'change %':100*d.sum()/x[:,0].sum(),'videos down':f'{(d<0).sum()}/7','p':pv(d),'IDF1 change':I(y)-I(x)})
    for lab,ns in (('OC-SORT and BoT-SORT',NEW),('OC-SORT',NEW[:1]),('BoT-SORT',NEW[1:]),('SORT and ByteTrack (steps 3 and 4)',OLD),('all four trackers',OLD+NEW)):
        d=np.mean([D[m,n] for m in MODELS for n in ns],0); ci=np.percentile(d[BS].mean(1),[2.5,97.5]); over.append({'version':v,'vs':ref,'matching':how,'trackers':lab,'mean change %':d.mean(),'CI low':ci[0],'CI high':ci[1],'videos down':f'{(d<0).sum()}/7','p':pv(d),'main test':'MAIN' if (v,ref,how)==('shift','single','reference matched') and ns is NEW else '','per video':' '.join(f'{q:.1f}' for q in d)})
det,over=pd.DataFrame(det),pd.DataFrame(over); det.to_csv(N11+'/out/detail.csv',index=False); over.to_csv(N11+'/out/overall.csv',index=False)
pd.set_option('display.width',250); pd.set_option('display.max_rows',99); print(over.round(3).to_string(index=False)); print(det[det.tracker.isin(NEW)&(det.matching=='reference matched')].round(2).drop(columns='matching').to_string(index=False))
