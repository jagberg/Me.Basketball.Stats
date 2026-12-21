"""Offline detection on the fixed crop addresses. No annotations."""
import sys,os,time,json,resource
from pathlib import Path
P=Path(__file__).resolve().parent
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
sys.path.insert(0,str(P.parent/'impulse-transfer'))
from observe import schedule,cv2
import numpy as np
import onnxruntime as ort

def session(k):
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=4
    opt.inter_op_num_threads=1
    return ort.InferenceSession(str(next((P/k).glob('*.onnx'))),opt,providers=['CPUExecutionProvider'])

def infer(net,k,tile):
    h,w=tile.shape[:2]
    if k=='damo':
        img=cv2.resize(tile,(640,640))[:,:,::-1].astype('f')
        scale=np.array([640/w,640/h])
    else:
        ratio=640/max(w,h)
        img=np.full((640,640,3),114,'f')
        resize=cv2.resize(tile,(int(w*ratio),int(h*ratio)))
        img[:resize.shape[0],:resize.shape[1]]=resize
        scale=ratio
        if k=='rtm':img=(img-np.array([103.53,116.28,123.675],'f'))/np.array([57.375,57.12,58.395],'f')
    out=net.run(None,{net.get_inputs()[0].name:np.ascontiguousarray(img.transpose(2,0,1)[None])})
    if k=='rtm':
        box=out[0][0];cls=out[1][0];s=box[:,4]
    elif k=='damo':
        sc=out[0][0];box=out[1][0];cls=sc.argmax(1);s=sc.max(1)
    else:
        pred=out[0][0];cls=pred[:,5:].argmax(1);s=pred[:,4]*pred[:,5:].max(1)
    pt=(pred[:,:2]if k=='yolox'else (box[:,:2]+box[:,2:4])/2)/scale
    return s,cls,pt

def transformer():
    sys.path.insert(0,str(P/'vendor'))
    import torch
    from transformers import AutoModelForObjectDetection,AutoImageProcessor
    torch.set_num_threads(4)
    model=AutoModelForObjectDetection.from_pretrained(P/'rf',local_files_only=True).eval()
    assert model.config.id2label[0]=='ball'
    processor=AutoImageProcessor.from_pretrained(P/'rf',local_files_only=True)
    @torch.inference_mode()
    def predict(tile):
        inputs=processor(images=cv2.cvtColor(tile,cv2.COLOR_BGR2RGB),return_tensors='pt')
        y=model(**inputs)
        probs=y.logits[0].sigmoid().numpy()
        return probs.max(1),probs.argmax(1),y.pred_boxes[0,:,:2].numpy()*np.array(tile.shape[1::-1])
    return predict

def run(k):
    start=time.monotonic()
    if k=='rf':predict=transformer()
    else:
        net=session(k)
        predict=lambda tile:infer(net,k,tile)
    setup=time.monotonic()-start
    jobs=json.loads((P/'jobs.json').read_text())
    rows={};calls=0;sec=0
    for g in 'ND':
        plan=list(schedule(g,'wide'))
        cap=cv2.VideoCapture(str(plan[0][0]),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
        assert [cap.get(k)for k in (3,4,5)]==[1280,720,25]
        for key,frames in jobs.items():
            if key[0]!=g:continue
            _,_,a,b,x,y,w,h=plan[int(key[1:])]
            assert a<=min(frames)<=max(frames)<b and cap.set(1,min(frames))
            rows[key]={}
            for f in range(min(frames),max(frames)+1):
                assert cap.grab()
                if f not in frames:continue
                ok,img=cap.retrieve()
                assert ok and cap.get(1)==f+1
                t=time.monotonic()
                s,cls,pt=predict(img[y:y+h,x:x+w])
                sec+=time.monotonic()-t
                assert np.isfinite(s).all() and np.isfinite(pt).all()
                best={}
                for j in np.flatnonzero(s>=.01):
                    c=int(cls[j]);u,v=pt[j]
                    if 0<=u<w and 0<=v<h and (c not in best or s[j]>best[c][0]):
                        best[c]=[round(float(s[j]),5),round(float(x+u),3),round(float(y+v),3)]
                rows[key][f]=best
                calls+=1
                if calls==1 or calls%300==0:print(k,calls,round(sec,2),list(best.items())[:4],flush=True)
        cap.release()
    assert calls==1444
    stats=dict(name=k,calls=calls,setup=setup,inference=sec,wall=time.monotonic()-start,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    (P/(k+'.json')).write_text(json.dumps(dict(stats=stats,rows=rows),separators=(',',':')))
    print(stats,flush=True)
if __name__=='__main__':
    cv2.setNumThreads(1)
    run(sys.argv[1])
