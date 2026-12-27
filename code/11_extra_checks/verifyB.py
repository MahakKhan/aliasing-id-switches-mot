"""Independent rebuild of loose (0.3) score sensitivity and missed share for random rows, plain loops; and a refit with scipy."""
from common import *
from scipy.optimize import linear_sum_assignment, minimize
import labels17 as L
def ov(a,b):
    x=max(0,min(a[0]+a[2],b[0]+b[2])-max(a[0],b[0])); y=max(0,min(a[1]+a[3],b[1]+b[3])-max(a[1],b[1])); return x*y/(a[2]*a[3]+b[2]*b[3]-x*y)
m,s='yolox-s','MOT17-09'; q=load_seq(s); X=np.load(f'{RAW}/02_shift_averaging/dets8_{m}_{s}.npz')['d'].astype(float); K=pd.read_pickle(f'{N11}/parts/ev_{m}_{s}.pkl'); K=K[(K.setting=='B1')&(K.tracker=='SORT')].sample(12,random_state=3); memo={}
def sc(t):
    if t not in memo:
        o=np.zeros((8,len(q['ids'][t]))); x=X[X[:,0]==t]
        for k in range(8):
            d=x[x[:,1]==k,2:]; C=np.array([[min(1-ov(g,r),.7) for r in d] for g in q['box'][t]])
            for i,j in zip(*linear_sum_assignment(C)):
                if C[i,j]<.7: o[k,i]=d[j,4]
        memo[t]=o
    return memo[t]
e=[]
for r in K.itertuples():
    fr=[t for t in range(r.tp+1) if r.id in q['ids'][t]][-10:]; z=[sc(t)[:,list(q['ids'][t]).index(r.id)] for t in fr]; e.append((abs(np.mean([v.std() for v in z])-r.score_sens_pre),abs(np.mean([v[0]==0 for v in z])-r.missed_pre)))
print('largest difference, score sensitivity and missed share:',np.max(e,0))
