"""Recheck the local low-resolution report against completed outputs, never run inference."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import ast,json,sys,subprocess
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from exports import verify,HOME
def read(p):return json.loads(p.read_bytes())
def check():
    assert __debug__
    for f in P.glob('*.py'):ast.parse(f.read_text(),filename=str(f))
    for f in P.glob('*.sh'):subprocess.run(['bash','-n',str(f)],check=True)
    path=P.parents[1]/'floor-run/scores.json'
    assert sha256(path.read_bytes()).hexdigest()=='3433f0c13b59d4b80831e4230f9a2b8066ece82f815d4ed79997d598693daffb'
    prior=read(path)
    assert prior['results']['physical']['total']==8.75
    for k,n in zip('ND',[9,15]):
        assert all(prior['protected'][k][field]==n for field in ['reference','matched','outcomes','same_class'])
    for k in 'SQ':
        assert prior['protected'][k]['all']==dict(n=12,x=12)
        assert prior['protected'][k]['false_on_negative']['x']==0
    print('Protected results checked')
    for method,expected in [('adapt',[86,34,13]),('reject',[76,0,0])]:
        scores=read(P/f'scored-{method}.json')
        assert [sum(q[key]['selected'][j] for q,key in zip(scores,('rq','rs'),strict=True)) for j in range(3)]==expected
    for k in ['rs','rq','j2','j9','S','Q']:
        if k=='rs':continue
        old=HOME/f'run163-{k}' if len(k)==1 else Path((P/f'fresh-{k}-paired.log').read_text().splitlines()[0].split()[1])
        assert old.parent==HOME
        assert read(P/f'vote-{k}.json')['events']==read(old/'proxy.fusion.json')['events']
    absence=(P/'absence-gate.log').read_text()
    assert "'seeds': 0" in absence and 'RuntimeError: Insufficient number evidence' in absence
    absent=Path(absence.splitlines()[0].split()[1])
    assert absent.parent==HOME and not any((absent/f).exists() for f in ['analysis.json','index.html','proxy.linked.json'])
    print('Reader and absent-film checks passed')
    files=read(P/'exports.json')
    def folder(tag):return HOME/files['fresh-'+tag]['folder']
    for k in ['j2-paired','j9-recover','rs-consensus','rq-recover']:
        row=verify(P/f'fresh-{k}.log')
        assert row and row==files['fresh-'+k]
        if 'sheet' in row:
            m=row['sheet']['workbook']['measures']
            assert m['reference']==16 and m['matches']==0 and m['compared']==(3 if k.startswith('j9') else 0)
        assert read(folder(k)/'proxy.linked.json')==read(folder(k[:2]+'-paired')/'proxy.linked.json')
    for suffix in ['analysis.json','proxy.linked.json']:
        assert read(folder('rs-2')/suffix)==read(folder('rs-paired')/suffix)
    for k,tag,expected in [('rs','consensus',[17,0,11,0,2,3]),('rq','recover',[16,1,7,0,1,2])]:
        data=read(P/f'outcomes-{k}.json')
        def metrics(d):
            a=Counter(d['main'])+Counter(d['spaced'])
            return [a[i] for i in ('correct','wrong','missing','false')]+[d['bench'],d['legacy']['all']['x']]
        v=data[f'fresh-{k}-{tag}']
        assert metrics(v)==expected,(k,metrics(v))
        assert metrics(data['saved'])==([16,1,11,4,139,1] if k=='rs' else [3,2,19,0,16,0])
        assert not v['legacy']['unmatched_calls'] and not v['legacy']['false_on_negative']['x']
        print(k,metrics(data['saved']),'to',metrics(v))
    repeat=verify(P/'fresh-rs-repeat.log')
    assert repeat==files['fresh-rs-repeat']
    for name in ('analysis.json','proxy.linked.json','plays.csv','court.mp4','highlights.mp4','index.html'):
        import hashlib
        def digest(k):
            with (folder(k)/name).open('rb') as stream:return hashlib.file_digest(stream,'sha256').digest()
        assert digest('rs-repeat')==digest('rs-consensus'),name
    print('Spars repeated with six identical files')
    from exit_score import rows
    for level,expected in [('low',(13,1,2)),('native',(14,0,2))]:
        calls=[y for g,t,y,b,tests in rows(level) if b is None and tests and tests[2] and tests[2]['delta']>=4]
        prior=[y for g,t,y,b,tests in rows(level) if b is True]
        assert (sum(y is True for y in prior+calls),sum(y is False for y in prior+calls),calls.count(None))==expected
        assert not any(y is False for y in calls)
    print('Nominal exit test reproduced')
    motion=read(P/'stability.json')
    assert motion['False']==motion['True']
    for k,frames in [('rq',[61920,61921,61923,61931]),('j9',[56910,56912,56915,56924])]:
        assert motion['True'][k]==[frames]*5
    report=(P/'results.md').read_text()
    for k in ('rs-repeat','rs-consensus','rq-recover','j9-recover','j2-paired','rq-paired','j9-paired','rs-paired'):
        data=files['fresh-'+k]
        mins,secs=divmod(data['wall'],60)
        line=f"{int(mins)}:{secs:05.2f} | {data['worker']:,.2f} | {data['peak']/1e6:,.0f} | {data['linked']:,}"
        assert line in report.replace('**',''),line
    print('Timing table and repeated crop paths verified')
    print('OK')
if __name__=='__main__':check()
