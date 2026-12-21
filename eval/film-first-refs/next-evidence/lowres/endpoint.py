"""Research-only endpoint abstention on 1 Hz, 960x540 links."""
def drop(rows):
    if not rows:return []
    assert all(r['t']==int(r['t']) for r in rows)
    assert all(a['t']<b['t'] for a,b in zip(rows,rows[1:]))
    lost=[]
    for j,q in enumerate(rows):
        if q['strength']>=.30:continue
        for step in (-1,1):
            if not 0<=j+step<len(rows):continue
            other=rows[j+step]
            if abs(other['t']-q['t'])!=1:continue
            if 0<=j-step<len(rows) and abs(rows[j-step]['t']-q['t'])<5:continue
            if abs(other['box'][0]-q['box'][0])>240:
                lost.append(q['t'])
                break
    return lost

if __name__=='__main__':
    def r(t,x,s=.2):return dict(t=t,box=[x],strength=s)
    assert drop([])==[] and drop([r(10,500)])==[]
    assert drop([r(1,200,.8),r(2,500),r(7,500)])==[2]
    assert drop([r(1,200),r(2,500,.8)])==[1]
    assert not drop([r(1,200,.8),r(2,500),r(3,600,.8)])
    assert not drop([r(1,200,.8),r(2,440)])
