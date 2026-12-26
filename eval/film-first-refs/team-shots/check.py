"""Frozen rule on one unseen game: check.py GAME RUN_FOLDER. Needs a finished Ruzzty run for the one-a-second detections."""
import json,sys
from pathlib import Path
import numpy as np,torch
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import ball,count,net_model,sides,total,watch
MODEL=Path.home()/'Movies/GloryLeague/Development/ruzzty/team-shots-model/without-all.pt'

if __name__=='__main__':
    g,run=sys.argv[1],Path(sys.argv[2]).expanduser().resolve();d=count.BASE/g;film=Path(json.loads((run/'analysis.json').read_text())['video'])
    if not (d/'rows.npy').exists():watch.main(film,run,d)
    if not (d/'ball.npz').exists():ball.run(d)
    ms=[]
    for s in torch.load(MODEL):
        m=net_model.Net();m.load_state_dict(s);ms.append(m.to('mps').eval())
    net_model.judge(ms,g,d);z=np.load(d/f'{g}.npz');c,h=sides.cue(run);got=total.total(z,h,sum(c)>0)
    r=dict(game=g,half_time=[int(a) for a in h],end_cue=c,end_clear=bool(c[0]*c[1]>0),tries=got[0],makes=got[1],other_tries=got[2],other_makes=got[3])
    (d/'result.json').write_text(json.dumps(r)+'\n');print(json.dumps(r));print(g,total.verdict(got,json.loads((HERE/'sheet.json').read_text())[g]))
