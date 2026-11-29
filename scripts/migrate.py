#!/usr/bin/env python3
"""Conservative additive migration; never overwrites existing project resources or build files."""
import argparse,hashlib,json,shutil,sys
from pathlib import Path
S=Path(__file__).resolve().parents[1]/'starter'
def hashfile(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def main():
    a=argparse.ArgumentParser();a.add_argument('action',choices=['plan','apply','rollback']);a.add_argument('--project',required=True,type=Path);x=a.parse_args();p=x.project.resolve()
    if not (p/'app/build.gradle').is_file() or not (p/'settings.gradle').is_file():raise ValueError('Only conventional app/Groovy projects; review others manually')
    journal=p/'.skill-learning/migration.json'
    if x.action=='rollback':
        d=json.loads(journal.read_text());added=d['added'];
        for n,h in added.items():
            f=p/n
            if not f.resolve().is_relative_to(p) or not f.is_file() or f.is_symlink() or hashfile(f)!=h:raise ValueError('File modified since migration: '+n)
        for n in added:(p/n).unlink()
        journal.unlink();print('Removed unchanged added files; no original overwritten');return
    paths=[f for f in S.rglob('*') if f.is_file() and not f.is_symlink() and ('__pycache__' not in f.parts) and (f.relative_to(S).parts[0] in {'tools','quality','.githooks','.github','.codex','.claude','.gemini','.cursor'} or f.name in {'test-quality.gradle','AGENTS.md','CLAUDE.md','GEMINI.md','learning-enforcement.gradle'})]
    added={}; conflicts=[]
    for src in paths:
        n=src.relative_to(S).as_posix();dst=p/n
        if not dst.resolve().is_relative_to(p) or dst.is_symlink():conflicts.append(n);continue
        if dst.exists():
            if not dst.is_file() or hashfile(src)!=hashfile(dst):conflicts.append(n)
        else:added[n]=hashfile(src)
    report={'add':list(added),'conflicts':conflicts,'manual':['Review existing AGP/SDK/Material dependencies and AAR metadata','Merge Gradle guard, JaCoCo plugin, test-quality.gradle and ignore rules manually; adapt the PIT profile to the real application','Merge theme tokens only after resource collision review','Preserve applicationId, signing and data; run actual build and tests','Install hooks only after owner review']};print(json.dumps(report,indent=2))
    if x.action=='plan':return
    if conflicts or journal.exists():raise ValueError('Migration conflicts or existing receipt; no files changed')
    done=[]
    try:
        for n in added:
            dst=p/n;dst.parent.mkdir(parents=True,exist_ok=True)
            with dst.open('xb') as f:f.write((S/n).read_bytes())
            done.append(n);shutil.copymode(S/n,dst)
        journal.parent.mkdir(exist_ok=True);journal.write_text(json.dumps({'added':added},indent=2))
    except Exception:
        for n in done:(p/n).unlink(missing_ok=True)
        raise
if __name__=='__main__':
    try:main()
    except (ValueError,OSError,KeyError) as e:sys.exit(str(e))
