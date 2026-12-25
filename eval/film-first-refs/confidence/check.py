"""Rate one finished game and list the clips worth a second look. Trial tool: nothing runs it by itself and it sends nothing.
usage: check.py OUT RUN EXTRA:SHIFT EXTRA:SHIFT EXTRA:SHIFT [--clips N]     RUN and EXTRA are finished output folders, SHIFT the frames the extra film was moved by (RUN may have one too)
Writes OUT/check.json and OUT/clip-NN.mp4, 8 seconds each, no sound. Never changes a stat."""
import argparse,json,subprocess,sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
import evidence as e,model as mo
WORD=dict(fga='field goal',ft='free throw',oreb='offensive rebound',dreb='defensive rebound',tov='turnover')
def level(c):return'looks solid'if c>=.8 else'check'if c>=.2 else'check first'
def read(arg):
    p,_,k=arg.rpartition(':')if arg.rpartition(':')[2].isdigit()else(arg,'','0');return Path(p).expanduser().resolve(),int(k)
def film(run):
    a=json.loads((run/'analysis.json').read_text());return str(run/'film.mp4')if(run/'film.mp4').exists()else a['video']
def main():
    q=argparse.ArgumentParser();q.add_argument('out',type=Path);q.add_argument('runs',nargs='+');q.add_argument('--clips',type=int,default=30);o=q.parse_args()
    if len(o.runs)<4:q.error('give the game and three extra runs; fewer did not pass the test')
    m=json.loads((H/'model.json').read_text());(run,k0),*extra=map(read,o.runs);kind=lambda r:(r/'proxy.lift.npz').exists()
    if any(kind(r)!=kind(run)for r,_ in extra):q.error('the runs are from different kinds of game')
    P,R=e.rows(run,kind(run));back=lambda P,k:[dict(p,t=p['t']-k/25+k0/25)for p in P]
    r=mo.assess(P,R,[back(e.predictions(json.loads((x/'analysis.json').read_text())),k)for x,k in extra],m);o.out.mkdir(parents=True);C=sorted(mo.clips(r['doubts'],o.clips));v=film(run);jobs=[];rows=[]
    for n,(t,c)in enumerate(C,1):
        s=max(0,t-4);name=f'clip-{n:02}.mp4';D=sorted((d for d in r['doubts']if abs(d[0]-t)<=4 and d[2]>=.1),key=lambda d:-d[2])[:3];rows.append(dict(clip=name,start=round(s,2),doubt=round(c,2),reasons=[f"possible {WORD[k]} at {q-s:.1f} s, "+('credited, unsure'if w=='credited'else'not credited')for q,k,_,w in D]))
        jobs.append(['ffmpeg','-v','error','-ss',f'{s:.2f}','-i',v,'-t','8','-an','-map_metadata','-1','-vf','scale=1280:-2','-c:v','libx264','-preset','fast','-b:v','1350k','-pix_fmt','yuv420p',str(o.out/name)])
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3)as pool:list(pool.map(lambda j:subprocess.run(j,check=True),jobs))
    S={s:level(c)for s,c in r['stats'].items()};S.update({s:'not enough evidence'for s in mo.UNRATED});json.dump(dict(stats=S,clips=rows,note='Trial. Order is by doubt; a label is not a promise. All runs can share one mistake, such as following the wrong team.'),(o.out/'check.json').open('x'),indent=1)
    print(S);print(len(rows),'clips',round(sum(p.stat().st_size for p in o.out.glob('*.mp4'))/1e6,1),'MB in',o.out)
if __name__=='__main__':main()
