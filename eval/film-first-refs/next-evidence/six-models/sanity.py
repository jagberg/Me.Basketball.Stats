"""Check reader plumbing on unambiguous artificial numerals, never as film labels."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from jerseys import cv,torch,Reader,np
from collections import Counter
torch.set_num_threads(2)
r=Reader()
for num in [4,6,8,9,35,42,48,49,66,89]:
    imgs=[]
    for bg,fg in [(240,25),(25,240)]:
        for font in (cv.FONT_HERSHEY_SIMPLEX,cv.FONT_HERSHEY_DUPLEX):
            for t in range(-4,4):
                im=np.full((128,128,3),bg,'uint8')
                (w,h),_=cv.getTextSize(str(num),font,2.4,5)
                cv.putText(im,str(num),((128-w)//2+t,(128+h)//2),font,2.4,(fg,fg,fg),5,cv.LINE_AA)
                imgs.append(im)
    reads=r.read(imgs)
    print(num,[(k,[int(v[0])for v in vs])for k,vs in reads.items()if k.endswith('hidden')],sum(v[0]==num for vs in reads.values()for v in vs),flush=True)
