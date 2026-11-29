#!/usr/bin/env python3
"""Track requirements and inspect versioned evidence; no fabricated pass statuses."""
import argparse,json,re,sys,hashlib
from pathlib import Path
P=Path(__file__).resolve().parents[1]
def load(p): return json.loads(p.read_text(encoding='utf-8'))
def file_at(p,name):
    f=p/name
    if Path(name).is_absolute() or '..' in Path(name).parts or f.is_symlink() or not f.resolve().is_relative_to(p.resolve()) or not f.is_file(): raise ValueError('Missing or unsafe evidence: '+name)
    return f
def check(p,complete=False):
    d=load(p/'quality/requirements.json'); rows=d['requirements']; ids=set(); errors=[]
    if d.get('schema')!=1 or not isinstance(rows,list): raise ValueError('Invalid requirement registry')
    if complete and not rows: errors.append('No user requirements recorded')
    for r in rows:
        i=r['id']; status=r['status']
        if not re.fullmatch(r'REQ-\d{3,}',i) or i in ids: errors.append('Invalid/duplicate ID '+i)
        ids.add(i)
        if any(not isinstance(r.get(k),str) or not r[k].strip() for k in ('description','acceptance')):errors.append(i+': missing description/acceptance')
        if status not in ('pending','implemented','verified','blocked'):errors.append(i+': unknown status')
        if complete and status!='verified':errors.append(i+': not verified')
        if status=='verified':
            if not r.get('implementation') or not r.get('tests'):errors.append(i+': implementation and tests required')
            for item in r.get('implementation',[])+r.get('tests',[]):
                try:
                    f=file_at(p,item['path']); actual=hashlib.sha256(f.read_bytes()).hexdigest()
                    if actual!=item['sha256']:errors.append(i+': stale evidence '+item['path'])
                except (ValueError,KeyError) as e:errors.append(i+': '+str(e))
            for item in r.get('tests',[]):
                path=item['path']
                if not (('/src/test/' in path or '/src/androidTest/' in path) and path.endswith('.java')):errors.append(i+': expected Java test source '+path)
                else:
                    from test_evidence import identity
                    try: identity(p,item)
                    except (ValueError,OSError,KeyError) as e:errors.append(i+': '+str(e))
            if r.get('verification') not in ('unit','device'):errors.append(i+': unknown verification gate')
            elif r['verification']=='device' and not any('/src/androidTest/' in t['path'] for t in r.get('tests',[])):errors.append(i+': missing device test')
            elif r['verification']=='unit' and not any('/src/test/' in t['path'] for t in r.get('tests',[])):errors.append(i+': missing unit test')
    return errors

def needs_device(p):return any(r.get('verification')=='device' for r in load(p/'quality/requirements.json')['requirements'])
def main():
    a=argparse.ArgumentParser();a.add_argument('action',choices=['check','complete','status','device']);x=a.parse_args()
    if x.action=='status':
        rows=load(P/'quality/requirements.json')['requirements'];print(json.dumps({'total':len(rows),'verified':sum(r['status']=='verified' for r in rows),'requirements':rows},indent=2,ensure_ascii=False));return
    if x.action=='device':print('yes' if needs_device(P) else 'no');return
    e=check(P,x.action=='complete');print('\n'.join(e) if e else 'Requirement registry validated (test execution checked separately)');sys.exit(bool(e))
if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,OSError) as e:sys.exit(str(e))
