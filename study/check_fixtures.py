"""Exhaustive authored tie fixtures, separate from empirical-policy validation."""
import itertools
import json
from pathlib import Path
import numpy as np
from run import tie_bounds

def main():
    checked=0
    groups=np.array([0]*4+[1]*4)
    for bits in itertools.product((0,1),repeat=8):
        y=np.array(bits)
        den=[int(((groups==g)&(y==0)).sum()) for g in (0,1)]
        if not all(den): continue
        for k in range(1,8):
            b=tie_bounds(y,groups,np.zeros(8),np.arange(k))
            values=[]
            for ids in itertools.combinations(range(8),k):
                fp=[sum(y[i]==0 and groups[i]==g for i in ids) for g in (0,1)]
                values.append(abs(fp[0]*den[1]-fp[1]*den[0]))
            assert (min(values),max(values))==(b['min_numerator'],b['max_numerator'])
            checked+=1
    result=dict(status='pass',authored_fixtures=checked,scope='All binary labels on two four-record groups, every nontrivial capacity, all tied scores. Helper imported only by this fixture oracle; empirical checker shares no runner code.')
    root=Path(__file__).resolve().parents[1]
    (root/'results/tie-fixture-validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)

if __name__=='__main__':main()
