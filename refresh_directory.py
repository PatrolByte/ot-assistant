import csv,json,io,urllib.request, pathlib,sys
root=pathlib.Path(__file__).parent
url='https://data.cityofnewyork.us/api/views/2fir-qns4/rows.csv?accessType=DOWNLOAD'
raw=pathlib.Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else urllib.request.urlopen(url,timeout=180).read()
rows=csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))
keys=['Tax ID','Officer First Name','Officer Last Name','Current Rank Abbreviation','Current Command','Shield No']
assert set(keys+['Active Per Last Reported Status','As Of Date'])<=set(rows.fieldnames or [])
active={}; dates=set()
for r in rows:
 if r['Active Per Last Reported Status'].strip().lower()=='yes' and r['Tax ID'].strip():
  active[r['Tax ID']]=[r[k].strip() for k in keys];dates.add(r['As Of Date'])
assert len(active)>20000, 'Unexpected roster size; keeping previous snapshot'
(root/'directory.json').write_text(json.dumps({'dates':sorted(dates),'rows':list(active.values())},ensure_ascii=False,separators=(',',':')))
print(len(active),dates)
