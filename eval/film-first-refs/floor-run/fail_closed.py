"""Failure controls using only invented streams, registration rows and colour fractions."""
from pathlib import Path
import sys,tempfile
ROOT=Path(__file__).resolve().parent
APP=ROOT.parents[2]
sys.path[:0]=[str(ROOT),str(APP)]
from gymfloor import camera,features,replay,view
from launch import research
import numpy as np


def test():
    x=np.array([[.8,.3,.03,.55],[.7,.14,0,.6],[.73,.01,.25,.02],[.84,.02,.04,.14],[.1,.01,0,.76]])
    for light in (False,True):
        veto,kit=features.eligible(x,light)
        assert all(veto[:2])and not any(kit[:2])
        assert kit[4]==light and kit[3] and (light or veto[2])
    with tempfile.TemporaryDirectory()as tmp:
        p=Path(tmp);(p/'work').mkdir()
        low=np.zeros((25,2,4),dtype='<f8')
        low[:,:,0:4]=[170,14,7,120]
        low[:2,1,0]+=4
        assert camera.angles(low)is None
        low.tofile(p/'work/floor.f64')
        recorded=dict(num=35,team='Maccabi',kit='Light blue',duration=5,path=[{'t':.04}])
        data,detail=replay.compute(recorded,p)
        assert data is recorded and detail==dict(applied=False,reason='insufficient_view_support',samples=25,accepted=23)
        view.write(p,data,detail)
        assert not (p/'route.csv').exists()
        for option in [dict(num=42),dict(team='Rival'),dict(kit='Red'),dict(floor_replay={})]:
            try:replay.compute(dict(recorded,**option),p)
            except ValueError:pass
            else:raise AssertionError('profile error')
    for w,h,label,runner in [(1280,720,'Maccabi #35','empty-throws/bench.py'),
                            (1920,1080,'Ruzzty #42','timing-views/benchmark.py')]:
        valid=dict(width=w,height=h,r_frame_rate='25',avg_frame_rate='25/1',nb_frames='500',duration='20')
        assert research.pick(valid,Path('training.mp4'))[::2]==(label,runner)
        for change in [dict(width=640),dict(side_data_list=[dict(rotation=90)]),dict(avg_frame_rate='30'),
                       dict(nb_frames='501')]:
            try:research.pick(dict(valid,**change),Path('training.mp4'))
            except ValueError:pass
            else:raise AssertionError('input validation error')
    print('Verified team veto, low support fallback, four profile refusals and both game dispatch paths')


if __name__=='__main__':
    assert __debug__
    test()
