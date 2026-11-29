"""Validate actual fresh JaCoCo and PIT XML reports and their configured project scope."""
import argparse,json,xml.etree.ElementTree as ET,hashlib,shutil,time,math,re,fnmatch
from pathlib import Path
P=Path(__file__).resolve().parents[1]
PATHS={'coverage':'jacoco/jacoco.xml','mutation':'pit/mutations.xml'}

def ratio(missed,covered):
    missed,covered=int(missed),int(covered);total=missed+covered
    if missed<0 or covered<0 or total==0:raise ValueError('Invalid coverage counter')
    return covered/total

def coverage(f):
    r=ET.parse(f).getroot();n=next((n for n in r.findall('counter') if n.get('type')=='LINE'),None)
    if r.tag!='report' or n is None:raise ValueError('No aggregate JaCoCo line counter')
    return ratio(n.get('missed'),n.get('covered'))

def mutation(f,patterns=None):
    root=ET.parse(f).getroot();rows=list(root.iter('mutation'))
    if root.tag!='mutations' or not rows:raise ValueError('No mutations executed')
    allowed={'KILLED','SURVIVED','NO_COVERAGE','TIMED_OUT','NON_VIABLE','MEMORY_ERROR','RUN_ERROR'}
    states=[n.get('status') for n in rows]
    if any(s not in allowed for s in states):raise ValueError('Incomplete/unknown mutation status')
    if any(s in {'TIMED_OUT','NON_VIABLE','MEMORY_ERROR','RUN_ERROR'} for s in states):raise ValueError('PIT execution incomplete; investigate mutation errors')
    if patterns:
        classes={n.findtext('mutatedClass') for n in rows}
        if None in classes or any(not any(fnmatch.fnmatchcase(c,p) for p in patterns) for c in classes):raise ValueError('PIT report includes classes outside configured scope')
        if any(not any(fnmatch.fnmatchcase(c,p) for c in classes) for p in patterns):raise ValueError('PIT target produced no mutations')
    return states.count('KILLED')/len(states)

def profile(p):
    cfg=json.loads((p/'quality/test-quality.json').read_text());
    if cfg.get('schema')!=1:raise ValueError('Unknown test quality profile')
    for k in PATHS:
        v=cfg[k]['minimum']
        if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not 0<=v<=1:raise ValueError('Invalid minimum: '+k)
    for k in ('target_classes','target_tests'):
        vs=cfg['mutation'][k]
        if not isinstance(vs,list) or not vs or len(set(vs))!=len(vs) or any(not isinstance(v,str) or not re.fullmatch(r'[A-Za-z_$][\w.$*?]*',v) for v in vs):raise ValueError('Invalid PIT scope: '+k)
    return cfg

def path(p,kind):return p/'app/build/reports/skill'/PATHS[kind]
def clear(p,kind):
    folder=path(p,kind).parent
    if folder.is_symlink() or not folder.resolve().is_relative_to(p.resolve()):raise ValueError('Unsafe quality report path')
    if folder.exists():shutil.rmtree(folder)
    return time.time_ns()

def check(p,kind,started_ns=None):
    cfg=profile(p);f=path(p,kind)
    if f.is_symlink() or not f.resolve().is_relative_to(p.resolve()) or not f.is_file():raise ValueError('Missing/unsafe report '+str(f))
    if started_ns is not None and f.stat().st_mtime_ns<started_ns:raise ValueError('Stale report '+str(f))
    score=coverage(f) if kind=='coverage' else mutation(f,cfg['mutation']['target_classes'])
    if score<cfg[kind]['minimum']:raise ValueError(f'{kind} score {score:.3f} below minimum {cfg[kind]["minimum"]}')
    return {'score':score,'minimum':cfg[kind]['minimum'],'path':f.relative_to(p).as_posix(),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'profile_sha256':hashlib.sha256((p/'quality/test-quality.json').read_bytes()).hexdigest()}

def main():
    a=argparse.ArgumentParser();a.add_argument('kind',choices=['coverage','mutation','verify']);a.add_argument('report');a.add_argument('--minimum',type=float);x=a.parse_args()
    if x.kind=='verify':
        if x.report not in PATHS:a.error('verify coverage|mutation')
        print(json.dumps(check(P,x.report),indent=2));return 0
    if x.minimum is None or not 0<=x.minimum<=1:a.error('minimum must be fraction 0..1')
    score=(coverage if x.kind=='coverage' else mutation)(Path(x.report));print(json.dumps({'score':score,'minimum':x.minimum,'source':x.report,'note':'report content only; independent fresh generation required'}));return int(score<x.minimum)
if __name__=='__main__':raise SystemExit(main())
