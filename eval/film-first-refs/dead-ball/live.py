"""Optional check after the app: was the ball already dead when a credited field goal left the hands?

Nothing runs this by itself. It never changes the app's own files. Pictures go only where you send them.
  live.py sheets RUN OUT            16 pictures for every credited field goal
  live.py again RUN OUT FIRST.json  the plays at 30 or more plus at least four others, at new moments, renumbered
  live.py apply RUN RESULT.json FIRST.json [SECOND.json THIRD.json]
A field goal is not counted when the mean of its three reads is 60 or more. Without all three reads it stays counted.
"""
import json,random,sys
from pathlib import Path
F=Path(__file__).resolve().parent.parent;FLAG,CUT,FPS=30,60,25


def shots(run):
    sys.path[:0]=[str(F),str(F/'watch-clip')]
    from score_core_v3 import predictions
    data=json.loads((run/'analysis.json').read_text())
    film=run/'film.mp4'
    return [p['t']for p in predictions(data)if p['kind']=='fga'],str(film if film.exists()else data['video'])


def draw(film,out,plays,lead,step):
    import cv2,numpy as np
    from reader import Reader
    out.mkdir();film=Reader(film);total=int(film.cap.get(7))
    for n,t in plays:
        for page in(0,1):
            sheet=np.full((2180,1930,3),40,'u1')
            for q in range(8):
                f=round((t-lead+step*(q+8*page))*FPS);v=film.get(f)if 0<=f<total else None
                if v is None:continue
                a=cv2.resize(v,(960,540),interpolation=cv2.INTER_AREA)
                for col,th in((0,0,0),5),((255,255,255),2):cv2.putText(a,str(q+1+8*page),(8,30),0,.9,col,th)
                y,x=divmod(q,2);sheet[y*545:y*545+540,x*965:x*965+960]=a
            cv2.imwrite(str(out/f"{n:02}-{'ab'[page]}.jpg"),sheet,[1,88])


def order(times,seed=273):
    rows=list(times);random.Random(seed).shuffle(rows);return dict(enumerate(rows,1))


def second(first,count):
    """Which plays get two more reads, in what order."""
    assert set(first)==set(range(1,count+1)),'first read is incomplete'
    hi=[n for n in first if first[n]>=FLAG];lo=[n for n in sorted(first)if first[n]<FLAG]
    if not hi:return {}
    random.Random(2732).shuffle(lo);p=hi+lo[:max(4,len(hi))];random.Random(2733).shuffle(p);return dict(enumerate(p,1))


def decide(first,index,more):
    dead={}
    for i,n in index.items():
        reads=[first[n]]+[m[i]for m in more if i in m]
        if first[n]>=FLAG and len(reads)==3 and sum(reads)/3>=CUT:dead[n]=reads
    return dead


def answers(path):return{int(k):v['dead']for k,v in json.loads(Path(path).read_text()).items()}


def demo():
    first={n:2 for n in range(1,11)};first[4]=66;first[7]=58;index=second(first,10);back={n:i for i,n in index.items()}
    assert len(index)==6 and {4,7}<=set(back)
    def read(a,b):return{i:{4:a,7:b}.get(n,99)for i,n in index.items()}
    assert set(decide(first,index,[read(72,62),read(78,45)]))=={4}
    assert not decide(first,index,[read(90,90)]) and not second({1:29},1)
    print('ok')


if __name__=='__main__':
    if sys.argv[1:]==['demo']:demo();sys.exit()
    what,run=sys.argv[1],Path(sys.argv[2]).resolve();out=Path(sys.argv[3]);times,film=shots(run);key=order(times)
    if what=='sheets':draw(film,out,key.items(),1.8,.45);print(len(key),'plays')
    elif what=='again':
        index=second(answers(sys.argv[4]),len(key));print(len(index),'plays')
        if index:draw(film,out,[(i,key[n])for i,n in index.items()],2.0,.4)
    elif what=='apply':
        first=answers(sys.argv[4]);index=second(first,len(key));more=[answers(a)for a in sys.argv[5:]];dead=decide(first,index,more)
        with out.open('x')as f:json.dump(dict(not_counted=[dict(t=key[n],reads=r)for n,r in dead.items()],waiting=[key[n]for n in key if first[n]>=FLAG and len(more)<2]),f,indent=1)
        print(out.read_text())
    else:sys.exit(__doc__)
