#!/usr/bin/env python3
"""Bounded repair of selected source files. No automatic destructive Git reset."""
import argparse,base64,hashlib,json,os,re,sys,tempfile
from pathlib import Path
P=Path(__file__).resolve().parents[1]; L=P/'.skill-learning/repairs'
def safe(n):
    f=P/n
    if not n.startswith('app/src/') or '..' in Path(n).parts or f.is_symlink() or not f.resolve().is_relative_to(P) or f.suffix not in ('.xml','.java'):raise ValueError('Only explicit Java/XML source paths allowed')
    return f
def sha(b):return hashlib.sha256(b).hexdigest()
def write(p,b):
    with tempfile.NamedTemporaryFile(dir=p.parent,delete=False) as t:t.write(b);tmp=t.name
    os.replace(tmp,p)
def main():
    a=argparse.ArgumentParser();a.add_argument('action',choices=['begin','seal','rollback','accept']);a.add_argument('incident');a.add_argument('files',nargs='*');x=a.parse_args()
    if not re.fullmatch(r'E\d{4,}',x.incident):raise ValueError('Expected incident ID')
    L.mkdir(parents=True,exist_ok=True);f=L/(x.incident+'.json');d=json.loads(f.read_text()) if f.exists() else {'attempts':0,'state':'new'}
    if x.action=='begin':
        if d['state'] not in ('new','rolled-back') or d['attempts']>=3 or not x.files:raise ValueError('Repair active, accepted or attempt limit (3) reached')
        if len(set(x.files))!=len(x.files):raise ValueError('Duplicate paths')
        d={'attempts':d['attempts']+1,'state':'open','files':{n:{'before':base64.b64encode(safe(n).read_bytes()).decode()} for n in x.files}}
    elif x.action=='seal':
        if d['state']!='open':raise ValueError('No active repair')
        for n,v in d['files'].items():v['after']=sha(safe(n).read_bytes())
        d['state']='sealed'
    else:
        if d['state']!='sealed':raise ValueError('Seal changes first')
        if any(sha(safe(n).read_bytes())!=v['after'] for n,v in d['files'].items()):raise ValueError('Concurrent edits; refusing overwrite')
        if x.action=='rollback':
            for n,v in d['files'].items():write(safe(n),base64.b64decode(v['before']))
            d['state']='rolled-back'
        else:
            j=json.loads((P/'.skill-learning/journal.json').read_text());e=next((e for e in j['issues'] if e['id']==x.incident),None)
            if not e or e['status']!='resolved':raise ValueError('Incident not resolved by verified ledger')
            import subprocess
            subprocess.run([sys.executable,str(P/'tools/enforce.py'),'verify'],cwd=P,check=True)
            d['state']='accepted'
    write(f,json.dumps(d,indent=2).encode());print(d['state'],d['attempts'])
if __name__=='__main__':
    try:main()
    except (ValueError,OSError,KeyError) as e:sys.exit(str(e))
