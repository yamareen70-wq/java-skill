#!/usr/bin/env python3
"""Validate review artifact references. Reviewer identity is a claim, not authentication."""
import argparse,json,hashlib,sys
from pathlib import Path
DOMAINS=('requirements','code','design','security','performance','localization','accessibility','learning')
def check(report,project):
    errors=[]
    for domain in DOMAINS:
        item=report.get(domain,{})
        if item.get('status')!='pass' or not str(item.get('evidence','')).strip():errors.append(domain+': missing passing evidence')
        if item.get('reviewer') not in ('same-agent','independent-human','independent-agent'):errors.append(domain+': reviewer not identified')
        refs=item.get('artifacts',[])
        if not isinstance(refs,list) or not refs:errors.append(domain+': missing referenced evidence');continue
        for ref in refs:
            try:
                path=project/ref['path']
                if path.is_symlink() or not path.resolve().is_relative_to(project.resolve()) or not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=ref['sha256']:errors.append(domain+': missing/stale referenced evidence')
            except (TypeError,KeyError,OSError):errors.append(domain+': malformed evidence')
    return errors
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('report',type=Path);p.add_argument('--project',type=Path,default=Path(__file__).resolve().parents[1]);a=p.parse_args();r=json.loads(a.report.read_text());errors=check(r,a.project.resolve())
    if errors:raise SystemExit('\n'.join(errors))
    print('Review artifact references valid. Independent review must be verified externally.')
