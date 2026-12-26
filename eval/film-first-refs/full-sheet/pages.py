"""Lay a stretch of film out as pages of stills for a reader who has not seen the sheet.
pages.py FILM GAME START END OUT [TOP]. TOP is the first picture row kept: choose it so both rims show. Stills every half second around a possible shot, every two seconds elsewhere, plus rim close-ups."""
import json,sys
from pathlib import Path
import cv2,numpy as np
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent/'team-shots'));import count

def tries(g,least=.7,gap=1.6):
    """Possible shots, looser than the counting rule so the reader can reject them."""
    z=np.load(count.BASE/g/f'{g}.npz');out=[]
    for t,p in zip(z['ht'],z['hp']):
        if p[2]>least:continue
        if out and t-out[-1]<gap:out[-1]=t if p[1]>.5 else out[-1]
        else:out.append(float(t))
    return out

def times(a,b,T):
    q=set()
    for t in np.arange(a,b,.5):
        near=any(-4.5<=t-x<=2.5 for x in T)
        if near or (round(t*2)%4==0):q.add(round(float(t),2))
    return sorted(q)

def stamp(im,x,s=.8):
    cv2.rectangle(im,(0,0),(int(16*len(x)*s)+8,int(30*s)+4),(0,0,0),-1);cv2.putText(im,x,(4,int(26*s)),0,s,(255,255,255),2);return im
clock=lambda t:f'{int(t//60)}:{t%60:04.1f}'

def main(film,g,a,b,out,cols=2,rows=4,top=190,bottom=1010):
    out.mkdir(parents=True,exist_ok=True);T=tries(g);q=times(a,b,T);cap=cv2.VideoCapture(str(film));fps=cap.get(5);i=int(a*fps);cap.set(1,i);cells=[];n=0
    def flush():
        nonlocal cells,n
        if not cells:return
        while len(cells)<cols*rows:cells.append(np.zeros_like(cells[0]))
        cv2.imwrite(str(out/f'court-{n:02}.jpg'),np.vstack([np.hstack(cells[k:k+cols]) for k in range(0,len(cells),cols)]),[1,85]);cells=[];n+=1
    for t in q:
        while i<round(t*fps):cap.grab();i+=1
        ok,im=cap.read();i+=1
        if not ok:break
        cells.append(stamp(cv2.resize(im[top:bottom],(960,(bottom-top)//2),interpolation=cv2.INTER_AREA),clock(t)))
        if len(cells)==cols*rows:flush()
    flush()
    d=count.BASE/g;ft=np.load(d/'rows.npy')[:,0]/25;cap=cv2.VideoCapture(str(d/'rim.mp4'));strips=[]
    for t in [x for x in T if a<=x<b]:
        cap.set(1,max(0,int(np.searchsorted(ft,t-.6))));row=[];k=int(np.searchsorted(ft,t-.6))
        want=[t-.55+.16*j for j in range(10)]
        while len(row)<10 and k<len(ft):
            ok,im=cap.read()
            if not ok:break
            while len(row)<10 and ft[k]>=want[len(row)]:row.append(im.copy())
            k+=1
        while len(row)<10:row.append(np.zeros((160,192,3),np.uint8))
        stamp(row[0],clock(t),.6);strips.append(np.hstack(row))
    for j in range(0,len(strips),10):cv2.imwrite(str(out/f'rim-{j//10:02}.jpg'),np.vstack(strips[j:j+10]),[1,88])
    print(out.name,'court pages',n,'stills',len(q),'possible shots',len(strips))

if __name__=='__main__':main(Path(sys.argv[1]).expanduser(),sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),Path(sys.argv[5]),top=int((sys.argv+[190])[6]) if len(sys.argv)>6 else 190)
