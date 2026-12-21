from pathlib import Path
import hashlib,json,urllib.request as req,sys,shutil
P=Path(__file__).resolve().parent
for k in sys.argv[1:]:
 d=P/k
 m=json.loads((d/'meta.json').read_bytes())
 assert m['cardData']['license'] in ('apache-2.0','mit')
 for entry in m['siblings']:
    n=entry['rfilename']
    if not n.endswith(('.onnx','.json','.safetensors','.pt')):continue
    assert Path(n).name==n
    p=d/n
    try:
        if not p.exists():
            temp=p.with_suffix('.part')
            url='https://huggingface.co/'+m['id']+'/resolve/'+m['sha']+'/'+n
            with req.urlopen(url,timeout=90)as f,temp.open('wb')as w:shutil.copyfileobj(f,w)
        else:temp=p
        data=temp.read_bytes()
        assert len(data)==entry['size'],len(data)
        if 'lfs'in entry:assert hashlib.sha256(data).hexdigest()==entry['lfs']['sha256']
        else:assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==entry['blobId']
        if temp!=p:temp.replace(p)
        print('verified',n,flush=True)
    except Exception as e:print(k,n,type(e).__name__,str(e)[:90],flush=True)
