"""Part C. Holm over all planned main tests, Benjamini-Hochberg over secondary p-values, all read from saved tables."""
from common import *
r=lambda f:pd.read_csv(f'{RES}/{f}'); pick=lambda d,q,c='p':float(d.query(q)[c].iloc[0]); O3,O4,O5=r('03_recall_control/matched_overall.csv'),r('04_ensemble_control/overall.csv'),r('05_regression/main.csv'); O6,O7=r('06_dancetrack/overall.csv'),r('07_shift_link_check/check_c.csv'); O9,O10=r('09_blurpool/overall.csv'),r('10_blurpool_mot17/overall.csv'); O11=pd.read_csv(N11+'/out/overall.csv')
M=[('MOT17: average of 8 vs single',7,pick(O3,"comparison=='single raised' and version=='average 8'")),('MOT17: shift vs light',7,pick(O4,"version=='shift' and vs=='light' and matching=='reference matched'")),
('MOT17 regression: score sensitivity',7,pick(O5,"predictor=='score_sens'")),('MOT17 regression: box sensitivity',7,pick(O5,"predictor=='box_sens'")),('DanceTrack: shift vs light',25,pick(O6,"`main test`=='MAIN'")),
('DanceTrack regression: score sensitivity',25,pick(O7,"analysis=='MAIN C: before the gap' and predictor=='score_sens'")),('DanceTrack: BlurPool vs plain',25,pick(O9,"planned=='MAIN'")),('MOT17: BlurPool vs plain',7,pick(O10,"planned=='MAIN'")),('MOT17: average of 8 vs single, OC-SORT and BoT-SORT',7,pick(O11,"`main test`=='MAIN'"))]
M=pd.DataFrame(M,columns=['test','videos','p'])
def holm(p): p=np.asarray(p,float); o=np.argsort(p,kind='stable'); h=np.empty(len(p)); h[o]=np.minimum(1,np.maximum.accumulate(p[o]*np.arange(len(p),0,-1))); return h
def bh(p): p=np.asarray(p,float); n=len(p); o=np.argsort(p); q=np.empty(n); q[o]=np.minimum(1,np.minimum.accumulate((p[o]*n/np.arange(1,n+1))[::-1])[::-1]); return q
M['p Holm']=holm(M.p); M.to_csv(N11+'/out/holm_main.csv',index=False); print(M.round(5).to_string(index=False))
F=[]
def add(fam,src,d,lab): F.append(pd.DataFrame(dict(family=fam,source=src,comparison=[' | '.join(str(x[c]) for c in lab) for _,x in d.iterrows()],p=d.p.to_numpy())))
add('averages','step 3',O3[~((O3.comparison=='single raised')&(O3.version=='average 8'))],['comparison','version']); x=O4[~((O4.version=='shift')&(O4.vs=='light')&(O4.matching=='reference matched'))]; x=x[~((x.version=='shift')&(x.vs=='single'))]; add('averages','step 4',x,['version','vs','matching'])
add('averages','step 6',O6[O6['main test']!='MAIN'],['version','vs','matching','trackers']); add('averages','step 11',O11[(O11['main test']!='MAIN')&~O11.trackers.str.startswith('SORT')],['version','vs','matching','trackers'])
add('BlurPool','step 9',O9[O9.planned!='MAIN'],['comparison','matching','trackers']); add('BlurPool','step 10',O10[O10.planned!='MAIN'],['comparison','matching','trackers'])
s=r('05_regression/secondary.csv'); add('regression','step 5',O5[~O5.predictor.isin(['score_sens','box_sens'])],['analysis','predictor']); add('regression','step 5 secondary',s,['analysis','predictor']); add('regression','step 5 checks',r('05_regression/check_missed.csv'),['analysis','predictor'])
add('regression','step 7',O7[~((O7.analysis=='MAIN C: before the gap')&(O7.predictor=='score_sens'))],['analysis','predictor']); add('regression','step 7 extra',r('07_shift_link_check/extra.csv'),['analysis','predictor'])
F=pd.concat(F); assert F.p.notna().all(); F['q BH']=F.groupby('family').p.transform(bh); F.to_csv(N11+'/out/bh_secondary.csv',index=False)
print(F.groupby('family').agg(n=('p','size'),below05=('p',lambda p:(p<.05).sum()),after=('q BH',lambda q:(q<.05).sum())).to_string()); pd.set_option('display.width',250); pd.set_option('display.max_colwidth',110)
print('below 0.05 before but not after:'); print(F[(F.p<.05)&(F['q BH']>=.05)].round(4).to_string(index=False))
