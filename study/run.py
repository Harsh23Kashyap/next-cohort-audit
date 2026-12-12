"""Frozen chronological experiment. Refuse to overwrite a first execution."""
import os
for key in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']:
    os.environ[key] = '1'
import hashlib
import json
import time
import traceback
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from source import load_source

ROOT = Path(__file__).resolve().parents[1]
BUDGETS = [.01, .02, .05, .1, .15, .2, .3, .4, .5]

def save(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')

def exact_order(values, keys, k, ascending=False):
    return np.array(sorted(range(len(values)), key=lambda i: (float(values[i]) if ascending else -float(values[i]), keys[i]))[:k])

def metrics(y, g, selected, k):
    chosen = np.zeros(len(y), dtype=bool)
    chosen[selected] = True
    groups = []
    for a in [0, 1]:
        m = g == a
        tp = int((m & chosen & (y == 1)).sum())
        fp = int((m & chosen & (y == 0)).sum())
        pos = int((m & (y == 1)).sum())
        neg = int((m & (y == 0)).sum())
        groups.append(dict(n=int(m.sum()), positives=pos, negatives=neg, tp=tp, fp=fp,
                           selected=int((m & chosen).sum()), fpr=fp/neg if neg else None))
    tp = sum(a['tp'] for a in groups)
    n = len(selected)
    return dict(groups=groups, selected=n, target=k, capacity_error=n-k,
                precision=tp/n if n else None, recall=tp/int(y.sum()) if y.sum() else None,
                fpr_gap=abs(groups[0]['fpr']-groups[1]['fpr']) if all(a['fpr'] is not None for a in groups) else None)

def tie_bounds(y, g, rank, selected):
    cutoff = float(rank[selected[-1]])
    fixed = rank < cutoff
    tied = rank == cutoff
    n = [int(((g == a) & (y == 0)).sum()) for a in [0, 1]]
    base = [int((fixed & (g == a) & (y == 0)).sum()) for a in [0, 1]]
    tn = [int((tied & (g == a) & (y == 0)).sum()) for a in [0, 1]]
    positives = int((tied & (y == 1)).sum())
    slots = len(selected)-int(fixed.sum())
    lower, upper = None, None
    # Common integer denominator avoids floating-point extremum decisions.
    for x in range(tn[0]+1):
        lo, hi = max(0, slots-x-positives), min(tn[1], slots-x)
        if lo > hi:
            continue
        numerator = (base[0]+x)*n[1]-base[1]*n[0]
        near = numerator//n[0]
        options = {lo, hi, max(lo, min(hi, near)), max(lo, min(hi, near+1))}
        for z in options:
            value = abs(numerator-z*n[0])
            lower = value if lower is None else min(lower, value)
            upper = value if upper is None else max(upper, value)
    return dict(cutoff=cutoff, fixed_count=int(fixed.sum()), tied_count=int(tied.sum()),
                slots=slots, negative_denominators=n, fixed_negative=base,
                tied_negative=tn, tied_positive=positives,
                min_gap=lower/(n[0]*n[1]), max_gap=upper/(n[0]*n[1]),
                gap_denominator=n[0]*n[1], min_numerator=lower, max_numerator=upper)

def main():
    output = ROOT/'results/first-cells.jsonl'
    if output.exists():
        raise RuntimeError('First execution already exists; no overwrite permitted.')
    start = time.time()
    freeze = json.loads((ROOT/'FREEZE.json').read_text())
    for name, expected in freeze['sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == expected, name
    df = pd.read_csv(ROOT/'inputs/bank-additional-full.csv', sep=';')
    assert len(df) == 41188
    g = (df.age.to_numpy() >= 40).astype(int)
    y = (df.y == 'yes').to_numpy(dtype=int)
    X = df.drop(columns=['y', 'age', 'duration'])
    cat = list(X.select_dtypes(include='object').columns)
    num = [c for c in X if c not in cat]
    Source = load_source()
    cells = 0
    with output.open('x') as f, (ROOT/'results/first-warnings.txt').open('x') as warnfile:
        with warnings.catch_warnings(record=True) as seen:
            warnings.simplefilter('always')
            for block in range(8):
                test_start = 25188+2000*block
                val_start = test_start-4000
                prep = ColumnTransformer([('numeric', StandardScaler(), num),
                    ('category', OneHotEncoder(handle_unknown='ignore', sparse_output=False), cat)])
                train_x = prep.fit_transform(X.iloc[:val_start])
                val_x = prep.transform(X.iloc[val_start:test_start])
                test_x = prep.transform(X.iloc[test_start:test_start+2000])
                vy, vg = y[val_start:test_start], g[val_start:test_start]
                ty, tg = y[test_start:test_start+2000], g[test_start:test_start+2000]
                keys = [hashlib.sha256(f'capacity-20261212:{i}'.encode()).hexdigest() for i in range(test_start, test_start+2000)]
                for model_name in ['logistic', 'histogram']:
                    model = LogisticRegression(C=1, max_iter=2000, random_state=20261212) if model_name == 'logistic' else HistGradientBoostingClassifier(max_iter=100, max_leaf_nodes=15, learning_rate=.1, l2_regularization=1, random_state=20261212)
                    model.fit(train_x, y[:val_start])
                    vs, ts = model.predict_proba(val_x)[:, 1], model.predict_proba(test_x)[:, 1]
                    rank = np.empty(2000)
                    for a in [0, 1]:
                        neg = np.sort(vs[(vg == a) & (vy == 0)])
                        assert len(neg)
                        rank[tg == a] = (len(neg)-np.searchsorted(neg, ts[tg == a], side='left'))/len(neg)
                    record = dict(block=block, model=model_name, train=[0,val_start], validation=[val_start,test_start], test=[test_start,test_start+2000], columns=list(X.columns),
                        test_labels=ty.tolist(), test_groups=tg.tolist(), validation_labels=vy.tolist(), validation_groups=vg.tolist(), validation_scores=vs.tolist(), test_scores=ts.tolist(), calibrated_rank=rank.tolist(), tie_keys=keys)
                    save(ROOT/f'results/scores-{block}-{model_name}.json', record)
                    for budget in BUDGETS:
                        k = int(2000*budget)
                        raw = exact_order(ts, keys, k)
                        calibrated = exact_order(rank, keys, k, ascending=True)
                        group_counts = np.bincount(tg, minlength=2)
                        quota = group_counts*k/2000
                        allocation = np.floor(quota).astype(int)
                        for a in sorted(range(2), key=lambda a: (-(quota[a]-allocation[a]), a))[:k-int(allocation.sum())]:
                            allocation[a] += 1
                        quota_ids = []
                        for a in [0,1]:
                            ids = np.flatnonzero(tg == a)
                            local = exact_order(ts[ids], [keys[i] for i in ids], int(allocation[a]))
                            quota_ids.extend(ids[local].tolist())
                        source = dict(status='not_run')
                        try:
                            fitted = Source('top_pct', budget, 'fpr', alpha=1)
                            fitted.fit(pd.DataFrame(val_x), pd.Series(vs), pd.Series(vy), pd.Series(vg))
                            predictions = fitted.transform(pd.DataFrame(test_x), pd.Series(ts), pd.Series(tg)).sort_index()
                            indices = np.flatnonzero(predictions.to_numpy() == 1)
                            source = dict(status='complete', selected_ids=indices.tolist(), thresholds={str(a):float(t.threshold_value) for a,t in fitted.thresholds.items()}, metrics=metrics(ty,tg,indices,k))
                        except Exception as e:
                            source = dict(status='error', error_type=type(e).__name__, message=str(e), traceback=traceback.format_exc())
                        cell = dict(block=block, model=model_name, budget=budget, k=k,
                            raw=dict(selected_ids=raw.tolist(), metrics=metrics(ty,tg,raw,k)),
                            calibrated=dict(selected_ids=calibrated.tolist(), metrics=metrics(ty,tg,calibrated,k), tie_bounds=tie_bounds(ty,tg,rank,calibrated)),
                            quota=dict(selected_ids=quota_ids, metrics=metrics(ty,tg,np.array(quota_ids),k)), source=source)
                        f.write(json.dumps(cell, allow_nan=False)+'\n'); f.flush(); cells += 1
                    save(ROOT/'results/progress.json', dict(status='running', cells=cells, block=block, model=model_name))
                    print(f'Finished {block+1}/8 {model_name}; {cells}/144 cells', flush=True)
            for w in seen:
                warnfile.write(f'{w.category.__name__}: {w.message}\n')
    terminal = dict(status='complete', cells=cells, fitted_models=16, elapsed_seconds=time.time()-start)
    save(ROOT/'results/terminal.json', terminal)
    print(json.dumps(terminal), flush=True)

if __name__ == '__main__':
    main()
