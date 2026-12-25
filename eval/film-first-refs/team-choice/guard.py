"""Does the followed kit hold the blue sleeves? Usage: guard.py RUN... Exit 4 if any run followed the wrong kit.

Reads a finished Maccabi run and changes nothing. 'contradicted' means its stats must not be used.
"""
import json,sys
from pathlib import Path
import numpy as np
from measure import load
from choose import votes

def verdict(kit,v,least=60):
    # Votes for the other kit count in full: shorts can fake a sleeve, but only on a team that is really there in blue.
    mine=v[kit][0];other=v['dark' if kit=='light' else 'light'][0]
    if other>=least and other>=2*mine:return 'contradicted'
    return 'supported' if mine>=least and mine>=2*other else 'not confirmed'

if __name__=='__main__':
    bad=False
    for run in sys.argv[1:]:
        t,blue,light,dark,_=load(run);f=np.round(t*5).astype(int)
        v={k:votes(f,m&(blue>=.65)) for k,m in (('light',light),('dark',dark))}
        kit=json.loads((Path(run)/'work/legacy-time.json').read_text())['kit']
        r=verdict(kit,v);bad|=r=='contradicted'
        print(Path(run).name[-12:],'followed',kit,'·',r,v)
    sys.exit(4 if bad else 0)
