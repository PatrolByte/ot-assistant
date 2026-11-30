import csv, json, io, urllib.request, pathlib, sys, os
root = pathlib.Path(__file__).parent
meta_url = 'https://data.cityofnewyork.us/api/views/2fir-qns4.json'
url = 'https://data.cityofnewyork.us/api/views/2fir-qns4/rows.csv?accessType=DOWNLOAD'
def fetch(url):
    with urllib.request.urlopen(url, timeout=180) as response:
        return response.read()
state = root / 'directory_state.json'
target = root / 'directory.json'
revision = None
if len(sys.argv) > 1:
    raw = pathlib.Path(sys.argv[1]).read_bytes()
else:
    revision = json.loads(fetch(meta_url)).get('rowsUpdatedAt')
    if not revision:
        raise ValueError('Missing source revision')
    if state.exists() and target.exists() and json.loads(state.read_text()).get('revision') == revision:
        print('Source unchanged; skipping download')
        sys.exit(0)
    raw = fetch(url)
rows = csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))
keys = ['Tax ID','Officer First Name','Officer Last Name','Current Rank Abbreviation','Current Command','Shield No']
if not set(keys+['Active Per Last Reported Status','As Of Date']) <= set(rows.fieldnames or []):
    raise ValueError('Unexpected schema')
active = {}; dates = set()
for r in rows:
    if r['Active Per Last Reported Status'].strip().lower() == 'yes' and r['Tax ID'].strip():
        active[r['Tax ID'].strip()] = [r[k].strip() for k in keys]
        dates.add(r['As Of Date'])
if len(active) < 20000 or not dates:
    raise ValueError('Unexpected roster; retaining previous snapshot')
if target.exists():
    previous = json.loads(target.read_text())
    if len(active) < .85 * len(previous['rows']) or max(dates) < max(previous['dates']):
        raise ValueError('Unexpected roster reduction or older snapshot')
result = json.dumps({'dates':sorted(dates),'rows':[active[k] for k in sorted(active)]},ensure_ascii=False,separators=(',',':'))
def atomic(path, content):
    temp = path.with_suffix('.tmp'); temp.write_text(content); os.replace(temp,path)
atomic(target,result)
if revision is not None:
    atomic(state,json.dumps({'revision':revision}))
print(len(active),dates)
