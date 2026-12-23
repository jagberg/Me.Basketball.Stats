"""look.py's questions put to Molmo2-8B (Apache-2.0, 4-bit). Same output files. Own environment, offline.
usage: molmo.py SET CLIPS_FOLDER OUT_FOLDER   resumes; only.json limits the clips"""
import copy,json,os,random,re,subprocess,sys,time
from pathlib import Path
import numpy as np
import look,watch as w,mlx.core as mx
from PIL import Image
from mlx_vlm.models.cache import make_prompt_cache
P=os.path.expanduser('~/.cache/huggingface/hub/models--mlx-community--Molmo2-8B-4bit/snapshots/4fcbe926577641af12aa5086cf5c292db9dd9730')
def main(asks,folder,out):
    model,proc=w.load(P);cfg=w.load_config(P);tok=proc.tokenizer;lm=model.language_model;tap=look.Tap(lm.model.ln_f);lm.model.ln_f=tap;mx.set_cache_limit(10**9)
    one=lambda s:(lambda i:i[0]if len(i)==1 else 1/0)(tok.encode(s.strip(),add_special_tokens=False));ids={k:(one(a),[one(b)for b in bs])for k,(_,a,bs)in asks.items()}
    START=tok.convert_tokens_to_ids('<|im_start|>');first=next(iter(asks))
    def text(q,n):p=w.apply_chat_template(proc,cfg,look.HEAD.format(n=n)+q,num_images=n);return p,tok.encode(p[p.index('<|im_start|>'):],add_special_tokens=False)
    def clip(files):
        im=[Image.open(f).resize((378,378),Image.LANCZOS)for f in files];n=len(im);p,tail=text(asks[first][0],n);x=w.prepare_inputs(proc,images=im,prompts=p,image_token_index=getattr(model.config,'image_token_index',None))
        i=x['input_ids'];s=i[0].tolist();c=s.index(START);assert s[c:]==tail,'question tokens differ'
        cache=make_prompt_cache(lm);model(i[:,:c],x['pixel_values'],cache=cache,**{k:v for k,v in x.items()if k not in('input_ids','pixel_values','attention_mask')and v is not None});mx.eval([q.state for q in cache]);ans={};hid={}
        for k,(q,_,_)in asks.items():
            z=lm(mx.array([text(q,n)[1]]),cache=copy.deepcopy(cache)).logits[0,-1].astype(mx.float32);a,b=ids[k];ans[k]=round(float(z[a]-mx.logsumexp(z[mx.array(b)])),4);hid[k]=np.array(tap.out[0,-1].astype(mx.float32)).astype('f2')
        return ans,hid
    rows=json.loads((folder/'clips.json').read_text());only=folder/'only.json';keep=set(json.loads(only.read_text()))if only.exists()else None;rows=[r for r in rows if keep is None or r['id']in keep];random.Random(0).shuffle(rows);out.mkdir(parents=True,exist_ok=True);t=time.time();n=0
    for r in rows:
        f=out/f"{r['id']:04}.npz"
        if f.exists():continue
        ans,hid=clip([folder/q for q in r['frames']])
        with open(out/'part.tmp','wb')as h:np.savez(h,t=r['t'],id=r['id'],**{'m_'+k:v for k,v in ans.items()},**{'h_'+k:v for k,v in hid.items()})
        (out/'part.tmp').rename(f);n+=1;mx.clear_cache()
        if n%10==0 or n<3:
            print(folder.name,n,round((time.time()-t)/n,1),'s each',ans,flush=True)
            if int(re.search(r'(\d+)%',subprocess.run('memory_pressure',capture_output=True,text=True).stdout)[1])<12:raise SystemExit('low memory, stopped; run again to resume')
    print('done',folder.name,n,flush=True)
if __name__=='__main__':main(look.SETS[sys.argv[1]],Path(sys.argv[2]),Path(sys.argv[3]))
