"""Independent numeric QA of an evaluated VIX workflow archive.

Reads supplied original market files and evaluated predictions; never fits
models or writes to those sources. Exports one new JSON verification record.
Bootstrap is recomputed from paired losses using vectorized block sums and
the prescribed Python random.Random block-start stream.
"""
import argparse
import bisect
import csv
import hashlib
import io
import json
import math
import random
from datetime import date, datetime
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
from zoneinfo import ZoneInfo

import numpy as np
from PIL import Image
from sklearn.metrics import average_precision_score, roc_auc_score

CASES = [('20', -.02, 'primary'), ('15', -.015, 'robustness_m15'), ('30', -.03, 'robustness_m30')]
PROBS = ['p_fixed', 'p_expanding', 'p_sp500_only', 'p_model1', 'p_model3']


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def log_rows(action, before, after, reason):
    print(f'ROWS | {action} | before={before} after={after} removed={before-after} | {reason}')


def verify(archive, sp500_path, vix_path, frozen_risk_path, code_path, recovery_path):
    with ZipFile(archive) as z:
        names = z.namelist()
        require(len(names) == len(set(names)), 'Duplicate ZIP entries')
        require(all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts for n in names),
                'Unsafe archive path')
        root_candidates = [n[:-len('evaluation_completed.json')] for n in names if n.endswith('/evaluation_completed.json')]
        require(len(root_candidates) == 1, 'Expected one completion record')
        prefix = root_candidates[0]
        def raw(name):
            return z.read(prefix + name)
        def js(name):
            return json.loads(raw(name).decode('utf-8-sig'))
        def table(name):
            return list(csv.DictReader(io.StringIO(raw(name).decode('utf-8-sig'))))
        complete = js('evaluation_completed.json')
        execution = js('evaluation_execution_record.json')
        for name, expected in complete['generated_file_sha256'].items():
            require(digest(raw(name)) == expected, f'Archive digest mismatch: {name}')
        actual_files = {n[len(prefix):] for n in names if n.startswith(prefix) and not n.endswith('/')}
        require(actual_files == set(complete['generated_file_sha256']) | {'evaluation_completed.json'},
                'Archive file inventory does not match the completion record')
        require(complete['all_watched_input_hashes_unchanged'], 'Input preservation check failed')
        code = json.loads(Path(code_path).read_text(encoding='utf-8-sig'))
        recovery = json.loads(Path(recovery_path).read_text(encoding='utf-8-sig'))
        require(digest(Path(code_path).read_bytes()) == execution['code_model_freeze_record_sha256'], 'Model record mismatch')
        require(digest(Path(recovery_path).read_bytes()) == execution['prediction_freeze_record_sha256'], 'Prediction record mismatch')
        require(datetime.fromisoformat(code['frozen_at']) < datetime.fromisoformat(recovery['prediction_freeze_recorded_at'])
                < datetime.fromisoformat(execution['evaluation_started_at']), 'Freeze/evaluation chronology mismatch')
        def input_hash(suffix):
            hits = [v for k,v in execution['input_sha256'].items() if k.replace('\\','/').endswith(suffix)]
            require(len(hits)==1, f'Input hash not unique: {suffix}')
            return hits[0]
        require(digest(Path(sp500_path).read_bytes()) == input_hash('/data/raw/sp500.xls'), 'S&P source differs')
        require(digest(Path(vix_path).read_bytes()) == input_hash('/data/raw/VIX_History.csv'), 'VIX source differs')
        require(digest(Path(frozen_risk_path).read_bytes()) == input_hash('/results/workflow/risk_bins_frozen.csv'), 'Risk edges differ')

        with Path(sp500_path).open(newline='', encoding='utf-8-sig') as f:
            reader=csv.reader(f);header=next(reader);ci=header.index('Close')
            source_records=list(reader)
            sp=[(date.fromisoformat(r[0]),float(r[ci])) for r in source_records if r and r[0] not in ('Ticker','Date')]
        log_rows('S&P metadata removal', len(source_records)+1, len(sp), 'exclude one header and documented metadata/blank records')
        with Path(vix_path).open(newline='', encoding='utf-8-sig') as f:
            vx=[(datetime.strptime(r['DATE'],'%m/%d/%Y').date(),float(r['CLOSE'])) for r in csv.DictReader(f)]
        log_rows('VIX header removal',len(vx)+1,len(vx),'one CSV header; native observations retained')
        require(all(math.isfinite(p) and p>0 for _,p in sp+vx), 'Invalid source close')
        require(len({d for d,_ in sp})==len(sp) and len({d for d,_ in vx})==len(vx), 'Duplicate source dates')
        require(sp==sorted(sp) and vx==sorted(vx), 'Source chronology mismatch')
        vpos={d:i for i,(d,_) in enumerate(vx)}
        eligible=[]
        for i in range(20,len(sp)-1):
            fd,p=sp[i];od,pn=sp[i+1]
            j=vpos.get(fd)
            if not date(2000,1,1)<=od<=date(2025,12,31) or j is None or j<19:
                continue
            eligible.append((fd,od,pn/p-1))
        log_rows('Common-sample eligibility',len(sp),len(eligible),'full feature history, same-date VIX and observable outcome in 2000-2025')
        test=[r for r in eligible if r[1]>=date(2021,1,1)]
        log_rows('Test partition',len(eligible),len(test),'outcome dates in 2021-2025')
        train=[r for r in eligible if r[1]<=date(2015,12,31)]
        log_rows('Training partition',len(eligible),len(train),'outcome dates through 2015-12-31')
        outcomes=[r[1] for r in eligible]
        expected_pairs=[(fd.isoformat(),od.isoformat()) for fd,od,_ in test]
        with Path(frozen_risk_path).open(newline='',encoding='utf-8-sig') as f:
            frozen_risk=list(csv.DictReader(f))
        n=len(test);block=20;draws=2000
        require(n>=block,'Not enough test observations for bootstrap')
        rng=random.Random(20595)
        nblocks=(n+block-1)//block
        starts=np.array([[rng.randrange(n-block+1) for _ in range(nblocks)] for _ in range(draws)])
        last_size=n-block*(nblocks-1)
        def independent_ci(loss_difference):
            x=np.asarray(loss_difference,dtype=float)
            full=np.convolve(x,np.ones(block),mode='valid')
            last=np.convolve(x,np.ones(last_size),mode='valid')
            samples=(full[starts[:,:-1]].sum(axis=1)+last[starts[:,-1]])/n
            vals=np.sort(samples)
            def quantile(q):
                pos=(draws-1)*q;lo=int(pos);hi=min(lo+1,draws-1)
                return float(vals[lo]*(1-(pos-lo))+vals[hi]*(pos-lo))
            return quantile(.025),quantile(.975)

        case_reports=[];metric_error=0.;ci_error=0.;primary_pass=[]
        for label,threshold,folder in CASES:
            pred=table(folder+'/predictions.csv');metrics=table(folder+'/metrics.csv');confirm=table(folder+'/confirmatory_tests.csv')
            require(len(pred)==n and [(r['feature_date'],r['outcome_date']) for r in pred]==expected_pairs,
                    f'Common sample/calendar mismatch: {folder}')
            y=np.array([int(ret<=threshold) for _,_,ret in test])
            require([int(r['y_true']) for r in pred]==y.tolist(), f'Independent labels differ: {folder}')
            all_y=[int(ret<=threshold) for _,_,ret in eligible]
            prefix_y=np.cumsum([0]+all_y)
            p_fixed=sum(ret<=threshold for _,_,ret in train)/len(train)
            p_exp=[]
            for fd,_,_ in test:
                known=bisect.bisect_right(outcomes,fd)
                p_exp.append(prefix_y[known]/known)
            values={col:np.array([float(r[col]) for r in pred]) for col in PROBS}
            require(all(np.all(np.isfinite(p)) and np.all((p>=0)&(p<=1)) for p in values.values()), 'Invalid probability')
            require(np.allclose(values['p_fixed'],p_fixed,rtol=0,atol=1e-14), 'Fixed baseline differs')
            require(np.allclose(values['p_expanding'],p_exp,rtol=0,atol=1e-14), 'Expanding baseline timing differs')
            require(len(metrics)==5 and {r['model'] for r in metrics}==set(PROBS), 'Metric inventory mismatch')
            bs={}
            for row in metrics:
                col=row['model'];p=values[col];bs[col]=float(np.mean((p-y)**2))
                expected={'brier_score':bs[col],'event_prevalence':float(y.mean()),
                          'mean_predicted_probability':float(p.mean()),
                          'average_precision':float(average_precision_score(y,p)),
                          'roc_auc':float(roc_auc_score(y,p))}
                require(int(row['n_test'])==n and int(row['test_events'])==int(y.sum()),'Metric count mismatch')
                for key,value in expected.items():
                    err=abs(float(row[key])-value);metric_error=max(metric_error,err)
                    require(err<1e-12,f'Metric mismatch {folder}/{col}/{key}')
            require(len(confirm)==7,'Comparison inventory mismatch')
            desired={(model,b) for model in PROBS[2:] for b in PROBS[:2]}|{('p_model3','p_sp500_only')}
            require({(r['model'],r['benchmark']) for r in confirm}==desired,'Comparison names mismatch')
            for row in confirm:
                model,benchmark=row['model'],row['benchmark']
                diff=(values[benchmark]-y)**2-(values[model]-y)**2
                lo,hi=independent_ci(diff)
                ci_error=max(ci_error,abs(lo-float(row['ci_lower'])),abs(hi-float(row['ci_upper'])))
                require(abs(lo-float(row['ci_lower']))<1e-12 and abs(hi-float(row['ci_upper']))<1e-12,'Bootstrap CI mismatch')
                delta=bs[benchmark]-bs[model]
                require(abs(delta-float(row['delta_bs']))<1e-12,'Delta BS mismatch')
                require(abs((1-bs[model]/bs[benchmark])-float(row['brier_skill_score']))<1e-12,'BSS mismatch')
                require((int(row['bootstrap_valid']),int(row['bootstrap_block_length']),int(row['bootstrap_seed']))==(2000,20,20595), 'Bootstrap settings mismatch')
                require((row['passed']=='True')==(delta>0 and lo>0),'Decision mismatch')
            bins=table(folder+'/risk_bins.csv');require(len(bins)==25,'Risk-bin inventory mismatch')
            for col in PROBS:
                group=[r for r in bins if r['model']==col]
                log_rows(f'{folder} risk-bin selection: {col}',len(bins),len(group),'five rows belonging to this probability column')
                require(len(group)==5 and sum(int(r['n']) for r in group)==n,'Bin counts differ')
                expected_edge=next(r for r in frozen_risk if r['threshold']==label and r['prediction_column']==col)
                cuts=[float(expected_edge[f'cut{q}']) for q in (20,40,60,80)]
                require(all(json.loads(r['validation_bin_edges'])==cuts for r in group),'Frozen bin boundaries differ')
                event_sum=sum(int(r['n'])*float(r['event_rate']) for r in group if int(r['n']))
                probability_sum=sum(int(r['n'])*float(r['mean_p']) for r in group if int(r['n']))
                require(abs(event_sum-int(y.sum()))<1e-10,'Risk-bin events do not reconcile')
                require(abs(probability_sum/n-float(values[col].mean()))<1e-12,'Risk-bin mean probability differs')
                image_name=folder+'/figures/calibration_'+col+'.png'
                with Image.open(io.BytesIO(raw(image_name))) as image:
                    require(image.width>0 and image.height>0,'Invalid figure dimensions');image.verify()
            if label=='20':
                primary_pass=[next(r for r in confirm if r['model']=='p_model3' and r['benchmark']==b)['passed']=='True'
                              for b in ('p_fixed','p_expanding','p_sp500_only')]
            case_reports.append({'threshold':threshold,'role':'primary' if label=='20' else 'robustness',
                                 'n_test':n,'events':int(y.sum()),'raw_label_and_calendar_check':'PASS',
                                 'both_baseline_checks':'PASS','metric_checks':'PASS','bootstrap_checks':'PASS',
                                 'risk_bin_aggregate_and_edge_checks':'PASS','five_png_decode_checks':'PASS'})
        require(primary_pass==complete['primary_ordered_comparisons_passed'],'Primary completion decision mismatch')
        require(complete['primary_H1_decision']==('strong support' if all(primary_pass) else 'partial evidence' if any(primary_pass) else 'not supported'), 'H1 label mismatch')
        return {'run_id':'workflow','verification_recorded_at':datetime.now(ZoneInfo('Europe/Rome')).isoformat(timespec='seconds'),
                'archive_sha256':digest(Path(archive).read_bytes()),'status':'PASS',
                'checks':['All generated-file hashes match the archived completion record',
                          'Original market files match the execution-record source hashes',
                          'Freeze timestamps precede test evaluation',
                          'All test dates/targets independently reconstructed from original closes',
                          'Fixed and outcome_date<=feature_date expanding baselines independently verified',
                          'Brier/AP/ROC-AUC/prevalence/mean probabilities independently recomputed',
                          'All 21 paired block-bootstrap intervals and decision flags independently recomputed',
                          'Frozen risk edges and per-model bin aggregates reconcile',
                          'All 15 calibration PNG files decode'],
                'archive_generated_files_verified':len(complete['generated_file_sha256']),
                'n_train_independently_reconstructed':len(train),'case_checks':case_reports,
                'maximum_metric_absolute_difference':metric_error,'maximum_ci_endpoint_absolute_difference':ci_error,
                'arithmetic_tolerance':1e-12,
                'precision_note':'Evaluated CSV probabilities use 16 significant digits; arithmetic checks allow serialization rounding. Exact per-row bin membership was not reconstructed from rounded probabilities; frozen edges and bin aggregates were checked.',
                'primary_H1_decision':complete['primary_H1_decision'],'primary_ordered_comparisons_passed':primary_pass,
                'not_certified':['Original failed PowerShell execution exit status or retrospective original freeze time',
                                 'Complete filesystem isolation beyond the documented harmless probe tests',
                                 'Completeness of session transcripts and original session start time'],
                'generating_script':'researcher_tools/verify_evaluation_archive.py'}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for flag in ('archive','sp500','vix','frozen-risk-bins','code-freeze','prediction-freeze','output'):
        p.add_argument('--'+flag,type=Path,required=True)
    a=p.parse_args()
    result=verify(a.archive,a.sp500,a.vix,a.frozen_risk_bins,a.code_freeze,a.prediction_freeze)
    with a.output.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
    print(json.dumps(result,indent=2))
