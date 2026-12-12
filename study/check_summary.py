"""Independently reconstruct primary report using scalar bootstrap means."""
import json
import math
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
cells=[json.loads(s) for s in (ROOT/'results/first-cells.jsonl').read_text().splitlines()]
summary=json.loads((ROOT/'results/summary.json').read_text())
d=[]
for block in range(8):
    c=next(c for c in cells if c['block']==block and c['model']=='logistic' and c['budget']==.1)
    errors=[]
    for name in ['calibrated','raw']:
        a,b=c[name]['metrics']['groups'];errors.append(abs(a['fp']/a['negatives']-b['fp']/b['negatives']))
    d.append(errors[0]-errors[1])
assert d==summary['primary']['paired_difference']
assert math.isclose(math.fsum(d)/8,summary['primary']['mean'],abs_tol=1e-15)
indices=np.random.default_rng(20261212).integers(0,8,size=(20000,8))
means=sorted(math.fsum(d[i] for i in row)/8 for row in indices)
def quantile(q):
    p=(len(means)-1)*q;lo=int(p);return means[lo]+(p-lo)*(means[lo+1]-means[lo])
assert np.allclose([quantile(.025),quantile(.975)],summary['primary']['ci95'],atol=1e-15,rtol=0)
for s in summary['secondary']:
    metrics=[c[s['policy']]['metrics'] for c in cells if c['model']==s['model'] and c['budget']==s['budget'] and 'metrics' in c[s['policy']]]
    assert len(metrics)==s['complete_blocks']
    for field,source in [('mean_fpr_gap','fpr_gap'),('mean_recall','recall'),('mean_precision','precision')]:
        values=[m[source] for m in metrics]
        if any(v is None for v in values): assert s[field] is None
        else: assert math.isclose(math.fsum(values)/len(values),s[field],abs_tol=1e-14)
out=dict(status='pass',primary_blocks=8,bootstrap_resamples=20000,secondary_summaries=len(summary['secondary']))
(ROOT/'results/summary-validation.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
