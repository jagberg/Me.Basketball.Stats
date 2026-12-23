"""Pictures at given frames with one seek per run of nearby frames."""
import cv2
class Reader:
    def __init__(self,path):self.cap=cv2.VideoCapture(path);self.at=None;self.im=None
    def get(self,f):
        if f==(self.at or 0)-1 and self.im is not None:return self.im.copy()
        if self.at is None or not 0<=f-self.at<=30:self.cap.set(cv2.CAP_PROP_POS_FRAMES,f);self.at=f
        while self.at<f:
            if not self.cap.grab():return None
            self.at+=1
        ok,im=self.cap.read();self.at+=1
        if not ok:return None
        self.im=im;return im.copy()
