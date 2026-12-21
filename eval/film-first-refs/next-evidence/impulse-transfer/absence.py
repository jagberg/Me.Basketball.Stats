"""Compare anonymous detection timing to old false identity samples, evaluation only."""
import csv,json
from pathlib import Path
P=Path(__file__).resolve().parent
source=Path.home()/'Movies/GloryLeague/Development/ruzzty/absence-1080/native-false-links.csv'
with source.open()as f:
    records=list(csv.DictReader(f))
assert all('2026-11-19' in r['playback_url'] and 'whatever' in r['playback_url'].lower()for r in records)
times={25*float(r['video_seconds']) for r in records if r['source']=='1 Hz linked #42 candidate'}
assert len(times)==263
rows=json.loads((P/'W-dual.json').read_text())
assert len(rows)==173
for k in ('rf','deim','both'):
    for n in (1,3,4):
        pts={r[k][0][1] for r in rows if r[k][0][0]>=n}
        print(k,n,len(pts),[sum(any(abs(t+offset-u)<=12.5 for u in times)for t in pts) for offset in (-25,0,25)])
