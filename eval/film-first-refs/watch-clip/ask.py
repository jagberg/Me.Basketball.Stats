"""Exp-247. Load each clip's pictures once, then ask several questions. Reads pictures only, never labels.
usage: ask.py CLIPS_FOLDER OUT.jsonl [LIMIT]    resumes; LIMIT -1 checks the shortcut against full passes on two clips"""
import copy,json,random,re,subprocess,sys,time
from pathlib import Path
import watch as w
import mlx.core as mx
from mlx_vlm.models.cache import make_prompt_cache
HEAD=('These are {n} pictures from one basketball video, in time order, 0.2 seconds apart. A yellow triangle points at the '
      'head of one player, the marked player. Follow the ball.\n')
ME,OTHER,NONE=('the marked player shoots the ball at the basket (a jump shot, layup or free throw).',
               'a different player shoots the ball at the basket.','nobody shoots in these pictures.')
three=lambda *o:''.join(f'{c}: {t}\n'for c,t in zip('ABC',o))+'Answer with one letter.'
ASKS=dict(abc=(three(ME,OTHER,NONE),' A',(' B',' C')),bca=(three(NONE,ME,OTHER),' B',(' A',' C')),cab=(three(OTHER,NONE,ME),' C',(' A',' B')),
          yes=('Does the marked player release a shot at the basket in these pictures? Answer Yes or No.',' Yes',(' No',)))


def main(folder,out,limit=None):
    model,proc=w.load(w.PATH);cfg=w.load_config(w.PATH);tok=getattr(proc,'tokenizer',proc);lm=model.language_model
    one=lambda s:(lambda i:i[0]if len(i)==1 else 1/0)(tok.encode(s,add_special_tokens=False))
    ids={k:(one(a),[one(b)for b in bs])for k,(_,a,bs)in ASKS.items()}
    def full(pics,text):
        p=w.apply_chat_template(proc,cfg,HEAD.format(n=len(pics))+text,num_images=len(pics),enable_thinking=False)+'Answer:'
        x=w.prepare_inputs(proc,images=pics,prompts=p,image_token_index=getattr(model.config,'image_token_index',None))
        return x,{k:v for k,v in x.items()if k not in('input_ids','pixel_values','attention_mask')and v is not None}
    def margin(z,k):
        z=(z-mx.logsumexp(z)).astype(mx.float32);a,b=ids[k];return round(float(z[a]-mx.logsumexp(z[mx.array(b)])),4)
    END=one('<|vision_end|>');mx.set_cache_limit(10**9)
    tail=lambda i:len(i)-i[::-1].index(END)          # first token after the last picture
    text={}
    def clip(pics):
        x,e=full(pics,ASKS['abc'][0]);i=x['input_ids'];n=tail(i[0].tolist());m=x.get('attention_mask');cache=make_prompt_cache(lm)
        N=len(pics)
        if N not in text:
            text[N]={}
            for k,(q,_,_)in ASKS.items():
                p=tok.encode(w.apply_chat_template(proc,cfg,HEAD.format(n=len(pics))+q,num_images=len(pics),enable_thinking=False)+'Answer:',add_special_tokens=False);text[N][k]=p[tail(p):]
        assert i[0,n:].tolist()==text[N]['abc']
        model(i[:,:n],x['pixel_values'],mask=None if m is None else m[:,:n],cache=cache,**e);mx.eval([c.state for c in cache])
        return {k:margin(lm(mx.array([t]),cache=copy.deepcopy(cache)).logits[0,-1],k)for k,t in text[N].items()}
    rows=json.loads((folder/'clips.json').read_text());only=folder/'only.json';rows=[r for r in rows if not only.exists()or r['id']in json.loads(only.read_text())];random.Random(0).shuffle(rows);P=lambda r:[str(folder/p)for p in r['frames']]
    if limit==-1:
        for r in rows[:2]:
            t=time.time();a=clip(P(r));t1=time.time();b={}
            for k,(q,_,_)in ASKS.items():
                x,e=full(P(r),q);b[k]=margin(model(x['input_ids'],x['pixel_values'],mask=x.get('attention_mask'),**e).logits[0,-1],k)
            print('shortcut',a,round(t1-t,1),'s\nfull    ',b,round(time.time()-t1,1),'s',flush=True)
        return
    done={json.loads(l)['id']for l in out.read_text().splitlines()}if out.exists()else set();start=time.time();n=0
    with out.open('a')as f:
        for r in rows[:limit]:
            if r['id']in done:continue
            print(json.dumps(dict(id=r['id'],t=r['t'],pics=len(r['frames']),**clip(P(r)))),file=f,flush=True);n+=1;mx.clear_cache()
            if n%10==0 and int(re.search(r'(\d+)%',subprocess.run('memory_pressure',capture_output=True,text=True).stdout)[1])<12:raise SystemExit('low memory, stopped; run again to resume')
            if n%20==0:print(n,'clips',round((time.time()-start)/n,1),'s each',flush=True)
    print('done',n,round(time.time()-start,1),'s')


if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3])if len(sys.argv)>3 else None)
