"""Exit 3 if stage 100 has throws to check. Given only GATES.json, stop there. Otherwise write the candidate file from the drive route alone."""
from pathlib import Path
import json,sys
F=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(F/'loss-budget'),str(F/'loss-ledger')]
from pipeline import HOME,target
import ledger as l


def empty(rows):return not any(set(r['request'])&{'turn','lift','cross'}for r in rows)


def main(src,out,dest):
    assert src.parent==out.parent==HOME
    lead=target(src,out,99)
    gates=l.read(lead/'gates.json');assert gates['input']==l.digest(lead/'paths.json')
    if not empty(gates['plans']['main']):sys.exit(3)
    drive=target(src,out,107);ruling=l.read(drive/'ruling.json')
    assert ruling['source']==[l.digest(drive/k)for k in('circle.json','poses.json','edges.json')]
    plan={r['end']:r for r in l.read(lead/'paths.json')['rows']}
    packet=dict(candidates=l.claims(plan,[],[],[],ruling['rows']),source=l.digest(src/'rim/input.json'),
                pins={'99/paths.json':l.digest(lead/'paths.json'),'107/ruling.json':l.digest(drive/'ruling.json')},
                code=l.digest(Path(l.__file__)),skipped=[100,101,102,103,104])
    with dest.open('x')as f:json.dump(packet,f,ensure_ascii=False,allow_nan=False,indent=2)
    print('No throw to check. Candidates from the drive route:',len(packet['candidates']),flush=True)


if __name__=='__main__':
    if sys.argv[1:]==['demo']:
        assert empty([])and empty([{'request':{}},{'request':{'lost':5}}])and not empty([{'request':{'turn':5}}]);print('ok')
    elif len(sys.argv)==2:sys.exit(0 if empty(l.read(Path(sys.argv[1]))['plans']['main'])else 3)
    else:main(*[Path(p).resolve()for p in sys.argv[1:]])
