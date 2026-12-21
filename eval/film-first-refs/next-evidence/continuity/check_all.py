"""Regression and integrity checks for completed research outputs, no film access."""
from pathlib import Path
import sys,json,hashlib,gzip
from collections import Counter
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from verify import verify,read

def run():
    verify()
    expected=read('schedule')
    small=read('tiles')
    for prior,name,method,n in [(expected,'bounded','pad4',9518),(small,'compact','p2r40',6803)]:
        actual=read(name)
        assert all(all(a[k]==b[k] for k in a) for a,b in zip(actual,prior,strict=True))
        timings=read(name+'-time')
        assert sum(timings[g]['calls']for g in 'ND')==n
    changes=0
    for r in small:
        a,b=r['pad4'],r['p2r40']
        if a==b:continue
        assert (a['frame'],a['last'])==(b['frame'],b['last'])
        assert a['body'].keys()==b['body'].keys()
        for f,p in a['body'].items():
            assert p[:2]==b['body'][f][:2] and p[-1]==b['body'][f][-1]
        changes+=1
    assert changes==13
    print('Both measured schedules reproduced. 13 changes only in body scale.')
    for mode,rows in read('retry-score').items():
        assert len(rows)==13
        assert all(r['nearest'] and r['nearest'][2]==r['expected'] and not r['conflict'] for r in rows)
        assert sum(r['expected']!='unknown'for r in rows)==8
    for g,n in [('W',173),('A',289),('S',217),('Q',131)]:
        contacts=read(g+'-contacts')
        aliases=read(g+'-aliases')
        assert len(contacts)==len(aliases)==len(read(g+'-brief'))==n
        if g in 'WA':
            for mode in ['0','140']:
                paths=read(g+mode+'-paths')
                assert len(paths)==len(read(g+mode+'-net'))==len(read(g+mode+'-late'))==n
                assert all(r['index']==i for i,r in enumerate(paths))
        for i,row in enumerate(contacts):
            assert row['i']==i
            with gzip.open(P/'observations/venue'/g/f'{i:03}.json.gz')as fp:data=json.load(fp)
            assert len(data['rows'])==row['stop']-row['start']
            assert data['meta']['start']==row['start']
        print(g,n,'checked',sum(row['stop']-row['start']for row in contacts),'frames')
    print('Verification complete')

if __name__=='__main__':
    assert __debug__
    run()
