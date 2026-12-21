"""Compare fixed timing perturbations only after each resolution is complete."""
from pathlib import Path
import json,sys
P=Path(__file__).resolve().parent
def read(path):return json.loads(path.read_bytes())

def rows(level):
    result=[]
    for g,day in [('S','08'),('Q','22')]:
        windows=read(P/f'net-{level}{g}.json')
        crossings={r['t']:r['tests'] for r in read(P/f'exit-{level}{g}.json')}
        refs=sum([read(P.parents[3]/'checks'/f'ruzzty-net{name}.json')['2026-10-'+day]
                  for name in ('','-validation','-challenge')],[])
        assert len(dict(refs))==len(refs) and set(dict(refs))<={r['t'] for r in windows}
        for e in windows:
            t=e['t']
            result.append((g,t,dict(refs).get(t),e['base'],crossings.get(t)))
    assert len(result)==220 and sum(r[2] is not None for r in result)==63
    return result

def score(level):
    data=rows(level)
    for mode in ('base','cross','-2','-1','0','1','2'):
        counts=[0]*8
        additional=[]
        for g,t,y,b,tests in data:
            new=False
            if mode=='base':new=b
            elif b is not False and tests:
                hit=tests[int(mode)+2] if mode!='cross' else None
                new=b is True or bool(hit and hit['delta']>=4)
            if new:
                if y is None:
                    counts[6]+=1
                    counts[7]+=b is None
                else:
                    counts[int(not y)]+=1
                    if b is None:
                        counts[2+int(not y)]+=1
                        additional.append((g,t,y))
            elif y is not None and b is True:
                counts[4+int(not y)]+=1
        print(level,mode,counts,additional)
if __name__=='__main__':
    print('make TP FP, new TP FP, removed TP FP, unreviewed calls and additions')
    for arg in sys.argv[1:]:
        assert arg in ('native','low')
        score(arg)
