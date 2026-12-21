"""Single-image checkpoint control, using original frozen colour tiles."""
from pathlib import Path
from collections import Counter
import sys,json,hashlib
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from jerseys import nn,torch,torchvision,Reader,REF,RU,np,cv
sys.path.insert(0,str(REF))
from pins import TILES
torch.set_num_threads(2)
reader=Reader()
del reader.lstm
reader.load_state_dict(torch.load(P/'digits/best_anchor.pt',map_location='cpu',weights_only=True)['model'],strict=True)
order=json.loads((REF/'order.json').read_text())['order']
results={}
with torch.inference_mode():
 for g in range(2):
    path=RU/'numbers194'/f'{g}.npz'
    assert hashlib.file_digest(path.open('rb'),'sha256').hexdigest()==TILES[g]
    ids=[(i,j)for i,(k,j,_)in enumerate(order)if k==g]
    with np.load(path,allow_pickle=False)as a:tiles=a['tiles']
    for n in range(0,len(ids),16):
        block=ids[n:n+16]
        rgb=np.stack([cv.resize(tiles[j],(128,128))[:,:,::-1]for i,j in block])
        x=torch.from_numpy(rgb).float().permute(0,3,1,2)/255
        x=torchvision.transforms.functional.normalize(x,[.485,.456,.406],[.229,.224,.225])
        v=reader.proj(reader.backbone(x))
        modes=[reader.head_tens(t).argmax(1)*10+reader.head_ones(t).argmax(1)for t in (v,v.relu())]
        for (i,j),pred in zip(block,torch.stack(modes,1).tolist(),strict=True):results[i]=pred
assert len(results)==576
(P/'anchor.json').write_text(json.dumps(results))
print([Counter(v[j]for v in results.values()).most_common(10)for j in range(2)])
