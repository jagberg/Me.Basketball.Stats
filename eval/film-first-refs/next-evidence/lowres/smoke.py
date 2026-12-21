from pathlib import Path
import sys
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p))
import fresh
sys.path.insert(0,str(p))
import pair_recovery,repeat_ft,rim_vote
assert rim_vote.fusion is fresh.direction.fusion
import second
assert pair_recovery.detector_session is second.detector_session
fresh.isolate()
from importlib.util import spec_from_file_location,module_from_spec
spec=spec_from_file_location('trial_probe',p.parents[1]/'timing-views/benchmark.py')
v=module_from_spec(spec)
spec.loader.exec_module(v)
assert v.r.core().ruzzty.ruzzty_identity is fresh.route.identity
print('Benchmark module and identity worker agree')
v.r.stack()
v.prior.addition()
print('Contest and timing modules load')
