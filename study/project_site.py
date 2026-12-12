"""Publish lossless aggregate evidence, excluding individual score/demographic rows."""
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def main():
    raw=(ROOT/'results/first-cells.jsonl').read_bytes()
    cases=[]
    for line in raw.decode().splitlines():
        c=json.loads(line)
        for name in ('raw','calibrated','quota','source'):
            c[name].pop('selected_ids',None)
        cases.append(c)
    out=dict(title='Next Cohort',source=json.loads((ROOT/'inputs/source-pin.json').read_text()),
             first_output_sha256=hashlib.sha256(raw).hexdigest(),protocol_commit='66dafbbb979f0fc3f12313eabab842b53be03671',
             cases=cases,summary=json.loads((ROOT/'results/summary.json').read_text()))
    (ROOT/'website/evidence.json').write_text(json.dumps(out,separators=(',',':'),allow_nan=False)+'\n')
    print(len(cases),'aggregate cases; no individual scores or demographic rows')

if __name__=='__main__':main()
