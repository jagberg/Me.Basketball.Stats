"""Freeze fitted models on the development games and replay on separate proposal streams."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
import select_model,reject

if __name__=='__main__':
    assert __debug__
    prefix=sys.argv[1]
    module={'adapt':select_model,'reject':reject}[prefix]
    keys=sys.argv[2:]
    assert keys and set(keys)<={'a','w','j2','j9'}
    for i in (0,1):
        choice,nets=module.finalists(i)
        # Require the original development output to replay exactly before transfer.
        select_model.apply_to(i,choice,nets,['r'+'qs'[i]]+keys,prefix)
