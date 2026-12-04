from pathlib import Path
from datetime import date,datetime
from bisect import bisect_right
import csv,json,hashlib,statistics,random,math,argparse
import numpy as np
from sklearn.metrics import average_precision_score,roc_auc_score
parser=argparse.ArgumentParser(description='Independent reconstruction of Agent B evaluation metrics, labels, features, risk bins and paired bootstrap intervals. No model is fitted or loaded.')
parser.add_argument('--evaluation',type=Path,required=True)
parser.add_argument('--sp500',type=Path,required=True)
parser.add_argument('--vix',type=Path,required=True)
parser.add_argument('--test-features',type=Path,required=True)
parser.add_argument('--archive',type=Path)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
if args.output.exists():raise FileExistsError('Verification output already exists')
r=args.evaluation
def csvrows(path):
 with Path(path).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def js(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
with(args.sp500).open(encoding='utf-8-sig',newline='')as f:
 raw=list(csv.reader(f));ci=raw[0].index('Close');sp=[(date.fromisoformat(x[0]),float(x[ci]))for x in raw[1:]if x and x[0]not in('Ticker','Date')]
sp.sort();vix=[(datetime.strptime(x['DATE'],'%m/%d/%Y').date(),float(x['CLOSE']))for x in csvrows(args.vix)];vix.sort();vp={d:i for i,(d,_)in enumerate(vix)}
assert len({d for d,_ in sp})==len(sp)
assert len({d for d,_ in vix})==len(vix)
eligible=[]
for i in range(len(sp)-1):
 t,close=sp[i];future,next_close=sp[i+1];j=vp.get(t)
 if i<20 or j is None or j<19 or not date(2000,1,1)<=future<=date(2025,12,31):continue
 vals=[x[1]for x in vix[j-19:j+1]];returns=[sp[k][1]/sp[k-1][1]-1 for k in range(i-19,i+1)]
 eligible.append({'feature_date':str(t),'outcome_date':str(future),'ret':next_close/close-1,'vix_close_t':vix[j][1],
 'vix_change_t':vix[j][1]/vix[j-1][1]-1,'vix_relative20_t':vix[j][1]/statistics.mean(vals)-1,
 'sp500_return_t':returns[-1],'sp500_realized_vol20_t':statistics.stdev(returns)})
assert len(eligible)==6518
train=[x for x in eligible if x['outcome_date']<'2016-01-01'];validation=[x for x in eligible if '2016-01-01'<=x['outcome_date']<'2021-01-01'];test=[x for x in eligible if '2021-01-01'<=x['outcome_date']<='2025-12-31']
assert (len(train),len(validation),len(test))==(4004,1259,1255)
features=csvrows(args.test_features);max_dev={}
for a,b in zip(features,test):
 assert all(a[k]==b[k]for k in ['feature_date','outcome_date'])
 for k in ['vix_close_t','vix_change_t','vix_relative20_t','sp500_return_t','sp500_realized_vol20_t']:max_dev[k]=max(max_dev.get(k,0),abs(float(a[k])-b[k]))
assert max(max_dev.values())<1e-12
# Independent index generation, reused across comparisons, matches the specified PY RNG.
n=len(test);bootstrap_indices={}
for block in [10,20,40]:
 rng=random.Random(20595);draws=[]
 for _ in range(2000):
  starts=[rng.randrange(n-block+1)for _ in range(math.ceil(n/block))]
  draws.append([i for start in starts for i in range(start,start+block)][:n])
 bootstrap_indices[block]=np.array(draws,dtype=np.int32)
report={'zip_sha256':(digest(args.archive) if args.archive else None),'common_sample':{'train':4004,'validation':1259,'test':1255},'max_test_feature_absolute_differences':max_dev,'case_checks':{},'models_refit':False}
for name,threshold in [('primary',-.02),('thr_1p5',-.015),('thr_3p0',-.03)]:
 case=r/name;pred=csvrows(r/'inputs'/name/'predictions_frozen.csv');assessed=csvrows(case/'predictions.csv')
 y=np.array([int(x['ret']<=threshold)for x in test]);fixed=sum(x['ret']<=threshold for x in train)/len(train)
 prior=[x for x in eligible if x['outcome_date']<'2021-01-01'];ev=sum(x['ret']<=threshold for x in prior);count=len(prior);exp=[]
 for yi in y:exp.append(ev/count);ev+=int(yi);count+=1
 ps={m:np.array([float(x[m])for x in pred])for m in ['p_fixed','p_sp500_only','p_model1','p_model3']};ps['p_expanding']=np.array(exp)
 assert np.max(np.abs(ps['p_fixed']-fixed))<1e-15
 for i,(a,b,t) in enumerate(zip(pred,assessed,test)):
  assert all(a[k]==b[k]==t[k]for k in ['feature_date','outcome_date'])
  assert int(b['y_true'])==y[i]
  assert abs(float(b['p_expanding'])-exp[i])<1e-14
 metric_errors=[]
 for row in csvrows(case/'metrics.csv'):
  p=ps[row['model']];expected={'brier_score':np.mean((p-y)**2),'average_precision':average_precision_score(y,p),'roc_auc':roc_auc_score(y,p),'mean_predicted_probability':np.mean(p),'event_prevalence':np.mean(y)}
  for k,value in expected.items():metric_errors.append(abs(float(row[k])-value));assert abs(float(row[k])-value)<1e-12,(name,k,row['model'])
 comparisons=csvrows(case/'confirmatory_tests.csv');bootstrap_rows=[(20,x)for x in comparisons]+[(int(x['block_length']),x)for x in csvrows(case/'bootstrap_exploratory.csv')]
 ci_errors=[]
 for block,row in bootstrap_rows:
  diff=(ps[row['benchmark']]-y)**2-(ps[row['model']]-y)**2
  lo,hi=np.quantile(np.mean(diff[bootstrap_indices[block]],axis=1),[.025,.975])
  for k,value in [('ci_lower',lo),('ci_upper',hi),('delta_bs',np.mean(diff))]:ci_errors.append(abs(float(row[k])-value));assert abs(float(row[k])-value)<1e-12,(name,k,block)
  if block==20:assert (row['passed']=='True')==bool(np.mean(diff)>0 and lo>0)
 bins=js(r/'inputs'/name/'risk_bins_frozen.json')['cutpoints'];assigned=csvrows(r/'inputs'/name/'risk_bin_assignments_frozen.csv');riskrows=csvrows(case/'risk_bins.csv');risk_checks=0
 for model,cuts in bins.items():
  memberships=[bisect_right(cuts,float(x[model]))+1 for x in pred]
  for a,b in zip(assigned,memberships):assert int(a[model+'_risk_bin'])==b;risk_checks+=1
  for j in range(1,6):
   mask=np.array(memberships)==j;row=next(x for x in riskrows if x['model']==model and int(x['bin'])==j);assert int(row['n'])==sum(mask)
   if sum(mask):assert abs(float(row['mean_p'])-np.mean(ps[model][mask]))<1e-12 and abs(float(row['event_rate'])-np.mean(y[mask]))<1e-12
 alerts=js(r/'inputs'/name/'alert_threshold_frozen.json')['models']
 for row in csvrows(case/'alert_diagnostics.csv'):
  flags=ps[row['model']]>=alerts[row['model']]['threshold'];tp=int(np.sum(flags&(y==1)));fp=int(np.sum(flags&(y==0)));fn=int(np.sum(~flags&(y==1)));tn=int(np.sum(~flags&(y==0)))
  for key,value in [('true_positives',tp),('false_positives',fp),('false_negatives',fn),('true_negatives',tn)]:assert int(row[key])==value
  assert abs(float(row['f1'])-2*tp/(2*tp+fp+fn))<1e-12
 report['case_checks'][name]={'events':int(sum(y)),'metrics_compared':25,'max_metric_error':max(metric_errors),'bootstrap_intervals_compared':len(bootstrap_rows),'max_bootstrap_or_delta_error':max(ci_errors),'frozen_model_bin_assignments_checked':risk_checks,'alert_diagnostics':'all 3 model confusion matrices and F1 confirmed','calibration_figures':len(list((case/'figures').glob('*.png')))}
assert sum(x['bootstrap_intervals_compared']for x in report['case_checks'].values())==63
out=args.output;out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
