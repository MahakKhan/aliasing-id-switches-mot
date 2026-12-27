import os, sys, time
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'): os.environ[v]='1'
import numpy as np, pandas as pd, configparser
from itertools import product
H='E:/Claude/mot-aliasing'; sys.path[:0]=[H+'/nb02',H+'/nb06']
from mot_lib import *
from dance_lib import track
P=H+'/drive_copy/CV Semester Project'; RAW,RES=P+'/6_Raw_data',P+'/3_Results'; LAB=H+'/nb10/labels'; N11=H+'/nb11'
SEQS=['MOT17-02','MOT17-04','MOT17-05','MOT17-09','MOT17-10','MOT17-11','MOT17-13']; MODELS=['yolox-s','yolox-m']
TAUS=np.round(np.arange(.40,.801,.04),2)
def load_seq(s):                                    # as data_lib.load_seq, without torch
    d=f'{LAB}/{s}-FRCNN'; c=configparser.ConfigParser(); c.read(d+'/seqinfo.ini'); c=c['Sequence']; g=np.loadtxt(d+'/gt/gt.txt',delimiter=',')
    n=int(c['seqLength']); fr=[g[g[:,0]==f] for f in range(1,n+1)]; ped=[x[(x[:,7]==1)&(x[:,6]==1)] for x in fr]
    return dict(n=n,ids=[x[:,1].astype(int) for x in ped],box=[x[:,2:6] for x in ped],vis=[x[:,8] for x in ped],ign=[x[np.isin(x[:,7],[2,7,8,12])][:,2:6] for x in fr])
def versions(m,s,n,which=('single','shift','light','noise')):
    T=np.arange(n+1); W=np.load(f'{RAW}/02_shift_averaging/dets8_{m}_{s}.npz')['d'].astype(float); cw=np.searchsorted(W[:,0],T); out={}
    first=[W[cw[t]:cw[t+1]] for t in range(n)]; single=[x[x[:,1]==0,2:] for x in first]
    for k in which:
        if k=='single': out[k]=single; continue
        X=W if k=='shift' else np.load(f'{RAW}/04_ensemble_control/dets7_{k}_{m}_{s}.npz')['d'].astype(float); c=np.searchsorted(X[:,0],T)
        out[k]=[fuse([single[t]]+[X[c[t]:c[t+1]][X[c[t]:c[t+1],1]==j,2:] for j in range(1,8)])[0] for t in range(n)]
    return out
