"""Compare rendered RGB samples with luminance measurements of the user clip."""
import json
from pathlib import Path
import numpy as np
import cv2

ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'out'
REF=json.loads((ROOT/'episodes/ep11v5_luma.json').read_text())
SCENES=json.loads((ROOT/'episodes/ep11v4.scenes.json').read_text())['scenes']
KEYS=[6,30,46,54,78,114,165,190,208,234,270]


def measure(image):
    if image.shape!=(1920,1080,3):
        raise ValueError('Require full resolution light checks')
    g=cv2.cvtColor(image[440:1700],cv2.COLOR_RGB2GRAY)
    return [round(float(v),3) for v in (g.mean(),100*(g<30).mean(),
            100*(g>=235).mean(),g[:630].mean()-g[630:].mean())]


def record(f,image):
    (OUT/f'light-{f}.json').write_text(json.dumps(measure(image)))


def judge(samples):
    detail={}
    failures=[]
    total=[]
    baseline=[]
    for name,scene in SCENES.items():
        a,b=scene['frames']
        keys=sorted(f for f in samples if a<=f<b)
        if len(keys)<3 or not all(k in samples for k in KEYS if a<=k<b):
            raise ValueError('Missing reference samples for '+name)
        target=np.array([REF['source'][f]['measure'] for f in keys])
        old=np.array([REF['v4'][f] for f in keys])
        new=np.array([samples[f] for f in keys])
        error=np.abs(new-target)
        avg=error.mean(0)
        total.extend(error)
        baseline.extend(abs(old-target))
        detail[name]=dict(frames=keys,reference=target.tolist(),measured=new.tolist(),
                          mae=avg.round(2).tolist())
        if not np.isfinite(error).all() or np.any(avg[:3]>[15,10,10]):
            failures.append(name+' exposure')
        if name in ('salute','smirk','portal') and new[:,3].mean()*target[:,3].mean()<=0:
            failures.append(name+' light direction')
    # Compare the five problem areas identified in the prior shot analysis.
    for f,j in ((46,1),(114,2),(165,1),(165,2),(270,1)):
        target=REF['source'][f]['measure'][j]
        if abs(samples[f][j]-target)>=min(10,abs(REF['v4'][f][j]-target)):
            failures.append(f'No sufficient improvement at {f} metric {j}')
    avg=np.mean(total,axis=0)
    prior=np.mean(baseline,axis=0)
    if np.any(avg[:3]>=prior[:3]) or np.any(avg[:3]>[10,7,7]):
        failures.append('Overall luminance or tail error')
    return dict(passed=not failures, failures=failures, sample_count=len(samples),
                metrics=['mean_luma','below_30_pct','above_or_equal_235_pct','upper_minus_lower'],
                mae=avg.tolist(),v4_mae=prior.tolist(),shots=detail)


if __name__=='__main__':
    import stage
    stage.select_cast('jax20_ai1')
    import render11v4 as movie
    from check_routes11v4 import check_poses
    info=json.loads((OUT/'timing.json').read_text())
    check_poses(info['performance'])
    frames=set(info['review_frames'])
    movie.setup(1080)
    for f in sorted(set(KEYS)-frames):
        movie.finish(movie.frame(f),f)
    samples={f:json.loads((OUT/f'light-{f}.json').read_text()) for f in frames.union(KEYS)}
    report=judge(samples)
    (OUT/'lighting-qa-v5.json').write_text(json.dumps(report,indent=2))
    print({k:v for k,v in report.items() if k!='shots'})
    if not report['passed']:
        raise SystemExit('Lighting QA failed. Full render blocked.')
