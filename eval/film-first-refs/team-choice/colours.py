"""Second look, after the frozen rule failed: learn the film's own two or three shirt colours, then count sleeves in each."""
import sys,numpy as np
from pathlib import Path
from measure import load
from choose import votes
from sklearn.mixture import GaussianMixture
for run in sys.argv[1:]:
    t,blue,light,dark,b=load(run);a=np.load(Path(run)/'work/looks.npy')
    f=np.round(t*5).astype(int);c=b[:,2];y=b[:,4]+b[:,6]
    ok=(c>.35)&(b[:,6]>64)&(y>183)&(y<528)
    X=a[:,6:9].astype(float)
    print(run[-10:],'bodies',ok.sum(),'light rule',light.sum(),'torso brightness deciles of it',np.percentile(X[light,0],range(10,100,20)).round())
    rng=np.random.default_rng(0);I=np.flatnonzero(ok);S=rng.choice(I,min(20000,len(I)),False)
    for k in (3,4,5):
        g=GaussianMixture(k,random_state=0,n_init=2).fit(X[S]);z=g.predict(X)
        for j in np.argsort(-g.weights_):
            m=ok&(z==j);one,many=votes(f,m&(blue>=.65))
            print('  k',k,'share %.2f'%g.weights_[j],'YUV',g.means_[j].round().astype(int),'one',one,'many',many,'rate %.1f%%'%(100*(blue[m]>=.65).mean()))
