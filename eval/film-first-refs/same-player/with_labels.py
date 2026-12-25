"""One local game. Generate a separate view after the measured run has closed."""
from pathlib import Path
import os,sys,subprocess,argparse,platform,json,time
ROOT=Path(__file__).resolve().parent
APP=ROOT.parents[2]
sys.path[:0]=[str(ROOT.parent/'floor-run'),str(APP)]
from launch import research
from gymfloor import labels
assert research.PARENT==ROOT.parent


def publish(folder):
    # Read only this run's manifest. Do not require calibration on an unknown court.
    b=json.loads((folder/'baseline-benchmark.json').read_bytes())
    if b.get('status')!='complete'or Path(b['report'])!=folder/'index.html':
        raise ValueError('Incomplete local output')
    if not b.get('movement_floor',{}).get('applied'):
        return folder/'index.html'
    return labels.publish(folder)


def run(value,check=False):
    if not __debug__ or sys.platform!='darwin'or platform.machine()!='arm64':
        raise ValueError('Native Apple Silicon Python required')
    p=research.plan(value)
    print(f'{p.label} · {p.n:,} frames · {p.worker}',flush=True)
    if check:return
    p.directory.parent.mkdir(exist_ok=True,parents=True)
    if p.directory.parent.resolve()!=p.directory.parent:
        raise ValueError('Use a direct local output directory')
    research.fresh(p.directory)
    print('New output',p.directory,flush=True)
    settings=dict(os.environ,HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',
                  TOKENIZERS_PARALLELISM='false',PYTHONDONTWRITEBYTECODE='1')
    subprocess.run(p.argv(),cwd=APP,env=settings,check=True)
    if p.worker==ROOT.parent/'empty-throws/bench.py':
        start=time.perf_counter()
        view=publish(p.directory)
        print('Replay',view,flush=True)
        print('Optional display pass',round(time.perf_counter()-start,4),'s',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('film')
    parser.add_argument('--check',action='store_true')
    options=parser.parse_args()
    try:run(options.film,options.check)
    except (ValueError,OSError,subprocess.TimeoutExpired)as err:parser.error(str(err))
    except subprocess.CalledProcessError as err:raise SystemExit(err.returncode)

