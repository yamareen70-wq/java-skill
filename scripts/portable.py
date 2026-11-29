#!/usr/bin/env python3
"""Share only reviewed executable rules; verify detached signature with owner's trusted public key."""
import argparse,hashlib,importlib.util,json,os,subprocess,sys,tempfile
from pathlib import Path
S=Path(__file__).resolve().parents[1]; spec=importlib.util.spec_from_file_location('quality',S/'starter/tools/quality.py');q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)
def save(p,d):
    with tempfile.NamedTemporaryFile('w',encoding='utf-8',dir=p.parent,delete=False) as f:json.dump(d,f,indent=2,ensure_ascii=False);t=f.name
    os.replace(t,p)
def main():
    a=argparse.ArgumentParser();a.add_argument('action',choices=['export','approve']);a.add_argument('--project',type=Path);a.add_argument('--bundle',type=Path,required=True);a.add_argument('--signature',type=Path);a.add_argument('--public-key',type=Path);x=a.parse_args()
    if x.action=='export':
        if not x.project or x.bundle.exists():raise ValueError('Project required; bundle must be new')
        if q.regressions(x.project.resolve()):raise ValueError('Project regression checks failed')
        rules=json.loads((x.project/'quality/regressions.json').read_text())['rules']
        # Owner must review exact exported fixtures for secrets before signing/sharing.
        with x.bundle.open('x') as f:json.dump({'schema':1,'material':'1.14.0','rules':rules},f,indent=2)
        print('Candidate only. Review for private data and sign outside agent-controlled workspace.');return
    if not x.signature or not x.public_key:raise ValueError('Detached signature and independently trusted public key required')
    # Pin owner-supplied key outside workspace; owner must control it. Never generate/store private key here.
    subprocess.run(['openssl','dgst','-sha256','-verify',str(x.public_key),'-signature',str(x.signature),str(x.bundle)],check=True)
    bundle=json.loads(x.bundle.read_text());
    if bundle['schema']!=1 or bundle['material']!='1.14.0':raise ValueError('Incompatible bundle')
    dest=S/'starter/quality/regressions.json';data=json.loads(dest.read_text());existing={r['id']:r for r in data['rules']}
    for rule in bundle['rules']:
        q.validate(rule)
        if rule['id'] in existing and existing[rule['id']]!=rule:raise ValueError('Conflicting rule '+rule['id'])
        existing[rule['id']]=rule
    # Test all merged rules on canonical starter before writing.
    for r in existing.values():
        files=[f for f in (S/'starter').glob(r['glob']) if f.is_file() and not f.is_symlink()]
        if not files or any(not q.passes(r,f.read_text()) for f in files):raise ValueError('Rule not portable to starter '+r['id'])
    data['rules']=list(existing.values()); save(dest,data);print('Signed portable rules imported; rerun full skill tests and commit with independent review')
if __name__=='__main__':
    try:main()
    except (ValueError,OSError,KeyError,subprocess.SubprocessError) as e:sys.exit(str(e))
