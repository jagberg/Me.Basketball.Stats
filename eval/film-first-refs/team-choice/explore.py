import sys,numpy as np
from measure import load
for run in sys.argv[1:]:
    t,blue,light,dark,_=load(run);f=np.round(t*5).astype(int);n=f.max()+1
    print(run[-10:])
    for hi,lo in ((.65,.65),(.9,.4),(1.,.2)):
        for nm,m in (('light',light),('dark',dark)):
            A=np.bincount(f[m&(blue>=hi)],minlength=n);L=np.bincount(f[m&(blue>=lo)],minlength=n);tot=np.bincount(f[m],minlength=n)
            one=(A==1)&(L==1)
            print(' ',hi,lo,nm,'one',one.sum(),'one with 3+ mates',(one&(tot>=3)).sum(),'many',(L>1).sum(),'frames',(tot>=3).sum(),
                  'by sixth',[int(((one)&(np.arange(n)*6//n==k)).sum()) for k in range(6)])
