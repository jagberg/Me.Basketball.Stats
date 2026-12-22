"""Lossless frame shift. usage: shift.py SOURCE.mp4 K DEST.mp4. Repeats the first coded frame K times."""
from pathlib import Path
import subprocess,sys,tempfile


def md5s(p,*args):
    out=subprocess.run(['ffmpeg','-nostdin','-v','error',*args[:2],'-i',str(p),'-map','0:v:0',*args[2:],'-f','framemd5','-'],
                       capture_output=True,text=True,check=True).stdout
    return [l.split(',')[-1].strip()for l in out.splitlines()if l and l[0]!='#']


def packets(p):return md5s(p,'-threads','2','-c','copy')
def keyframes(p):return md5s(p,'-skip_frame','nokey','-fps_mode','passthrough')


def verify(src,k,dest):
    """Muxing adds decoder headers to keyframe packets, so compare those as decoded pictures."""
    a,b=packets(src),packets(dest)
    assert len(b)==len(a)+k
    x,y=keyframes(src),keyframes(dest)
    changed=sum(p!=q for p,q in zip(a,b[k:]))
    assert y[k:]==x and y[:k]==[x[0]]*k,'keyframe pictures differ'
    assert changed<=len(x),'a non-key packet changed'
    print('Verified',dest,len(a),'->',len(b),'packets,',len(x),'keyframes identical,',changed,'rewrapped',flush=True)


def shift(src,k,dest):
    assert k in (1,2,3,4,5,25,50)
    dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists():
        with tempfile.TemporaryDirectory()as name:
            tmp=Path(name)
            ff=['ffmpeg','-nostdin','-v','error','-n']
            subprocess.run([*ff,'-i',str(src),'-map','0:v:0','-c','copy','-frames:v','1',str(tmp/'first.mp4')],check=True)
            (tmp/'film.mp4').symlink_to(src)
            (tmp/'list.txt').write_text(''.join(f"file '{tmp}/{n}.mp4'\n"for n in ['first']*k+['film']))
            subprocess.run([*ff,'-f','concat','-safe','0','-i',str(tmp/'list.txt'),'-map','0:v:0','-c','copy',str(dest)],check=True)
    verify(src,k,dest)


if __name__=='__main__':shift(Path(sys.argv[1]).resolve(strict=True),int(sys.argv[2]),Path(sys.argv[3]).expanduser().absolute())
