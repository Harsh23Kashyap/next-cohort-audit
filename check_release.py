import hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
historical=json.loads((ROOT/'science-seal.json').read_text());release=json.loads((ROOT/'release-science-seal.json').read_text())
assert historical==release['sha256']|release['omitted_transient_bytecode']
assert all('__pycache__/' in n and n.endswith('.pyc') for n in release['omitted_transient_bytecode'])
for path,expected in release['sha256'].items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==expected,path
for name in ['results/first-outcome-hashes.json','portability-evidence-seal.json']:
 for path,expected in json.loads((ROOT/name).read_text()).items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==expected,path
for path,expected in json.loads((ROOT/'FREEZE.json').read_text())['sha256'].items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==expected,path
raw=(ROOT/'results/first-cells.jsonl').read_bytes();data=json.loads((ROOT/'website/evidence.json').read_text());assert data['first_output_sha256']==hashlib.sha256(raw).hexdigest()
cells=[json.loads(s) for s in raw.decode().splitlines()]
for c in cells:
 for p in ['raw','calibrated','quota','source']:c[p].pop('selected_ids',None)
assert cells==data['cases'];assert data['summary']==json.loads((ROOT/'results/summary.json').read_text())
html=(ROOT/'website/index.html').read_text();ids=re.findall(r'\bid="([^"]+)"',html);assert len(ids)==len(set(ids))
for url in re.findall(r'(?:href|src)="([^"]+)"',html):
 if not url.startswith(('https:','http:','mailto:','#')):assert (ROOT/'website'/url).is_file(),url
for path in re.findall(r"url\(['\"]?([^)'\"]+)",(ROOT/'website/style.css').read_text()):
 if not path.startswith('#'):assert (ROOT/'website'/path).is_file(),path
files={str(p.relative_to(ROOT/'website')):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'website').rglob('*') if p.is_file()};assert files==json.loads((ROOT/'publication-manifest.json').read_text())['runtime_files']
print('Frozen science, original outcomes, aggregate projection and runtime assets pass.')
