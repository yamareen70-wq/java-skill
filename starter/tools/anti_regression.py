"""Compare Git base to current source. Reject removed/weakened tests and changed acceptance without owner-reviewed base update."""
import argparse,json,subprocess,re,hashlib
from pathlib import Path
P=Path(__file__).resolve().parents[1]
def git(p,*args):return subprocess.run(['git',*args],cwd=p,capture_output=True,check=True).stdout
def compare(p,base):
    if not re.fullmatch(r'[0-9a-f]{7,40}',base):raise ValueError('Explicit base SHA required')
    files=git(p,'ls-tree','-r','--name-only','-z',base).decode().split('\0');errors=[]
    for n in files:
        if not re.search(r'/src/(?:test|androidTest)/.*\.(?:java|kt)$',n):continue
        f=p/n
        if not f.is_file() or f.is_symlink():errors.append('Removed existing test: '+n)
        elif f.read_bytes()!=git(p,'show',base+':'+n):errors.append('Changed prior test requires independent review and baseline update: '+n)
    if 'quality/requirements.json' in files:
        old=json.loads(git(p,'show',base+':quality/requirements.json'))['requirements'];new={r['id']:r for r in json.loads((p/'quality/requirements.json').read_text())['requirements']}
        for r in old:
            q=new.get(r['id'])
            if q is None:errors.append('Removed requirement '+r['id']);continue
            if any(q.get(k)!=r.get(k) for k in ('description','acceptance','verification')):errors.append('Changed acceptance '+r['id'])
            if r.get('status')=='verified' and q.get('status')!='verified':errors.append('Downgraded requirement '+r['id'])
            old_tests={(t['path'],t.get('class'),t.get('method')) for t in r.get('tests',[])};new_tests={(t['path'],t.get('class'),t.get('method')) for t in q.get('tests',[])}
            if old_tests-new_tests:errors.append('Removed evidence identity '+r['id'])
    if 'quality/test-quality.json' in files:
        from test_quality import profile
        old=json.loads(git(p,'show',base+':quality/test-quality.json'))
        new=profile(p)
        for kind in ('coverage','mutation'):
            if new[kind]['minimum']<old[kind]['minimum']:errors.append('Lowered quality threshold: '+kind)
        for k in ('target_classes','target_tests'):
            if not set(old['mutation'][k]).issubset(new['mutation'][k]):errors.append('Changed/narrowed PIT scope requires independent review: '+k)
    return errors
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('action',choices=['compare']);a.add_argument('--base',required=True);a.add_argument('--project',type=Path,default=P);x=a.parse_args();errors=compare(x.project.resolve(),x.base)
    if errors:raise SystemExit('\n'.join(errors))
    print('Prior test/requirement inventory preserved; does not prove behavioral equivalence')
