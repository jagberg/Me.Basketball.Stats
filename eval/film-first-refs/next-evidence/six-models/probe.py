import sys,os
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'vendor'))
os.environ['HF_HUB_OFFLINE']='1'
from transformers import AutoModelForObjectDetection,AutoImageProcessor
import torch
m=AutoModelForObjectDetection.from_pretrained(P/'rf',local_files_only=True).eval()
print(type(m),torch.backends.mps.is_available())
p=AutoImageProcessor.from_pretrained(P/'rf',local_files_only=True)
print(type(p))
with torch.inference_mode():
 print(m(pixel_values=torch.zeros(1,3,384,384)).logits.shape)
