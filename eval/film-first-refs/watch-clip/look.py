"""Exp-247. Load each clip's pictures once, ask a set of questions, keep each answer and the model's last hidden state.
Reads pictures only, never labels. usage: look.py SET CLIPS_FOLDER OUT_FOLDER   resumes; one .npz per clip"""
import copy,json,random,re,subprocess,sys,time
from pathlib import Path
import numpy as np
import watch as w
import mlx.core as mx
from mlx_vlm.models.cache import make_prompt_cache
HEAD=('These are {n} pictures from one basketball video, in time order, 0.2 seconds apart. A yellow triangle points at the '
      'head of one player, the marked player. Follow the ball.\n')
ME,OTHER,NONE=('the marked player shoots the ball at the basket (a jump shot, layup or free throw).',
               'a different player shoots the ball at the basket.','nobody shoots in these pictures.')
three=lambda *o:''.join(f'{c}: {t}\n'for c,t in zip('ABC',o))+'Answer with one letter.'
HOLD=('At any time in these pictures, is the ball in the hands of the marked player? Answer Yes or No.',' Yes',(' No',))
SETS=dict(shot=dict(abc=(three(ME,OTHER,NONE),' A',(' B',' C')),hold=HOLD,
    leave=('The ball may fly towards the basket. Just before that, where is it?\n'+three('in the hands of the marked player.','in the hands of another player, or outside the picture.','the ball does not fly towards the basket.'),' A',(' B',' C'))),
  check=dict(sleeves=('Look at the player who shoots the ball at the basket. Does that player wear bright blue knee sleeves on both legs? Answer Yes or No.',' Yes',(' No',)),
    live=('Is this live play in a game, or is it warm-up, a break or a stoppage?\n'+three('live play, or a free throw in a game.','warm-up, practice shots or a break.','play has been stopped by the referee.'),' A',(' B',' C'))),
  who=dict(pads=('These are close views of the marked player. Does the marked player wear bright blue knee sleeves on both legs? Answer Yes or No.',' Yes',(' No',))),
  board=dict(reb=('The ball may come off the basket after a missed shot. Who is the first to take hold of it?\n'+three('the marked player.','a different player.','no missed shot, or nobody takes hold of it in these pictures.'),' A',(' B',' C')),hold=HOLD,
    mate=('Who took the shot at the basket?\n'+three('the marked player or a player in the same colour shirt as the marked player.','a player in the other team\'s shirt.','it cannot be seen.'),' A',(' B',))))
SETS['shot5']={**SETS['shot'],**SETS['check']}
ASKS=SETS[sys.argv[1]]if __name__=='__main__'else SETS['shot'];FIRST=next(iter(ASKS))


class Tap:
    """Stands in for the last normalisation layer and remembers what it put out."""
    def __init__(self,layer):self.layer=layer;self.out=None
    def __call__(self,x):self.out=self.layer(x);return self.out


def main(folder,out):
    model,proc=w.load(w.PATH);cfg=w.load_config(w.PATH);tok=getattr(proc,'tokenizer',proc);lm=model.language_model;tap=Tap(lm.model.norm);lm.model.norm=tap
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
        x,e=full(pics,ASKS[FIRST][0]);i=x['input_ids'];n=tail(i[0].tolist());m=x.get('attention_mask');cache=make_prompt_cache(lm)
        N=len(pics)
        if N not in text:
            text[N]={}
            for k,(q,_,_)in ASKS.items():
                p=tok.encode(w.apply_chat_template(proc,cfg,HEAD.format(n=len(pics))+q,num_images=len(pics),enable_thinking=False)+'Answer:',add_special_tokens=False);text[N][k]=p[tail(p):]
        assert i[0,n:].tolist()==text[N][FIRST]
        model(i[:,:n],x['pixel_values'],mask=None if m is None else m[:,:n],cache=cache,**e);mx.eval([c.state for c in cache])
        ans={};hid={}
        for k,t in text[N].items():
            z=lm(mx.array([t]),cache=copy.deepcopy(cache)).logits[0,-1];ans[k]=margin(z,k);hid[k]=np.array(tap.out[0,-1].astype(mx.float32)).astype('f2')
        return ans,hid
    rows=json.loads((folder/'clips.json').read_text());only=folder/'only.json';rows=[r for r in rows if not only.exists()or r['id']in json.loads(only.read_text())];random.Random(0).shuffle(rows);out.mkdir(exist_ok=True);start=time.time();n=0
    for r in rows:
        f=out/f"{r['id']:04}.npz"
        if f.exists():continue
        ans,hid=clip([str(folder/p)for p in r['frames']])
        with open(out/'part.tmp','wb')as h:np.savez(h,t=r['t'],id=r['id'],**{'m_'+k:v for k,v in ans.items()},**{'h_'+k:v for k,v in hid.items()})
        (out/'part.tmp').rename(f);n+=1;mx.clear_cache()
        if n%10==0:
            print(folder.name,n,round((time.time()-start)/n,1),'s each',flush=True)
            if int(re.search(r'(\d+)%',subprocess.run('memory_pressure',capture_output=True,text=True).stdout)[1])<12:raise SystemExit('low memory, stopped; run again to resume')
    print('done',folder.name,n,round(time.time()-start,1),'s',flush=True)


if __name__=='__main__':main(Path(sys.argv[2]),Path(sys.argv[3]))
