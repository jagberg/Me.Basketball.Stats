import json,urllib.request as req,hashlib,sys
from pathlib import Path
P=Path(__file__).resolve().parent
names=dict(rtm='ortizeg/basketball-rtmdet-m-640',yolox='ortizeg/basketball-yolox-m-640',damo='ortizeg/basketball-damo-yolo-m-640',jersey='MHkhan50/jerseynet-onnx',digits='prxkc/jersey-number-recognition',rf='koppolusameer/rfdetr-basketball-player-ball-referee-detection')
for k in sys.argv[1:] or names:
 try:
    name=names[k];d=P/k;d.mkdir(exist_ok=True)
    api='https://huggingface.co/api/models/'+name
    meta=json.load(req.urlopen(api+'?blobs=true',timeout=25))
    (d/'meta.json').write_text(json.dumps(meta))
    print(k,meta.get('cardData',{}).get('license'),[(f['rfilename'],f.get('size'))for f in meta['siblings']][:14],flush=True)
    url='https://huggingface.co/'+name+'/resolve/'+meta['sha']+'/'
    (d/'README.md').write_bytes(req.urlopen(url+'README.md',timeout=25).read())
 except Exception as e: print(k,str(e)[:130])
