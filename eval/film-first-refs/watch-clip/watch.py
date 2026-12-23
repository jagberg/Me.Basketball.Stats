"""Exp-246. Ask a local model about each clip. Reads pictures only, never labels. Own environment, offline.
usage: watch.py CLIPS_FOLDER OUT.jsonl [LIMIT]     resumes if OUT exists"""
import json,os,random,sys,time
from pathlib import Path
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1')
import mlx.core as mx
from huggingface_hub import snapshot_download
from mlx_vlm import load
from mlx_vlm.prompt_utils import apply_chat_template
from mlx_vlm.utils import load_config,prepare_inputs
PATH=snapshot_download('mlx-community/Qwen3.5-9B-4bit',revision='8b2b98c00a6b4d291155e4890773ca8f769aee53',local_files_only=True)
ASK=('These are {n} pictures from one basketball video, in time order, 0.2 seconds apart. A yellow triangle points at the '
     'head of one player, the marked player. Follow the ball.\nA: the marked player shoots the ball at the basket '
     '(a jump shot, layup or free throw).\nB: a different player shoots the ball at the basket.\n'
     'C: nobody shoots in these pictures.\nAnswer with one letter.')


def main(folder,out,limit=None):
    model,proc=load(PATH);config=load_config(PATH);tok=getattr(proc,'tokenizer',proc)
    ids=[tok.encode(c,add_special_tokens=False)for c in(' A',' B',' C')];assert all(len(i)==1 for i in ids);ids=[i[0]for i in ids]
    rows=json.loads((folder/'clips.json').read_text());random.Random(0).shuffle(rows)
    done={json.loads(l)['id']for l in out.read_text().splitlines()}if out.exists()else set();start=time.time();n=0
    with out.open('a')as f:
        for r in rows[:limit]:
            if r['id']in done:continue
            pics=[str(folder/p)for p in r['frames']]
            prompt=apply_chat_template(proc,config,ASK.format(n=len(pics)),num_images=len(pics),enable_thinking=False)
            prompt+='Answer:'   # the model otherwise opens with prose, see addendum.md
            x=prepare_inputs(proc,images=pics,prompts=prompt,image_token_index=getattr(model.config,'image_token_index',None))
            extra={k:v for k,v in x.items()if k not in('input_ids','pixel_values','attention_mask')and v is not None}
            z=model(x['input_ids'],x['pixel_values'],mask=x.get('attention_mask'),**extra).logits[0,-1]
            lp=(z-mx.logsumexp(z)).astype(mx.float32);p=[float(lp[i])for i in ids];top=tok.decode([int(mx.argmax(z))])
            print(json.dumps(dict(id=r['id'],t=r['t'],A=p[0],B=p[1],C=p[2],top=top,tokens=int(x['input_ids'].size))),file=f,flush=True)
            n+=1;mx.clear_cache()
            if n%10==0 or n<=3:print(n,'clips',round((time.time()-start)/n,1),'s each, peak GB',round(mx.get_peak_memory()/1e9,1),flush=True)
    print('done',n,round(time.time()-start,1),'s')


if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3])if len(sys.argv)>3 else None)
