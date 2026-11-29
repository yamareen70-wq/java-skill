#!/usr/bin/env python3
"""Opt-in installation into a generated project; refuses to replace user hook configurations."""
import argparse,json,os,re,subprocess,sys
from pathlib import Path
S=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--project',type=Path,required=True);p.add_argument('--owner',help='Independent GitHub reviewer, e.g. @org/team');p.add_argument('--no-git-hooks',action='store_true');a=p.parse_args();P=a.project.resolve()
def fail(msg):p.error(msg)
for f in ('tools/enforce.py','learning-enforcement.gradle','AGENTS.md','.codex/hooks.json','.claude/settings.json','.gemini/settings.json','.githooks/pre-commit','.githooks/pre-push','.github/workflows/learning-gate.yml'):
    if not (P/f).is_file():fail('Missing '+f+'; generate project with this skill or manually merge files first')
if not a.no_git_hooks:
    q=subprocess.run(['git','rev-parse','--show-toplevel'],cwd=P,capture_output=True,text=True)
    if q.returncode or Path(q.stdout.strip()).resolve()!=P:fail('Run git init in the project first, or specify --no-git-hooks')
    q=subprocess.run(['git','config','--get','core.hooksPath'],cwd=P,capture_output=True,text=True)
    if q.returncode==0 and q.stdout.strip()!='.githooks':fail('Existing hooksPath; merge existing hooks manually, do not overwrite')
    for n in ('pre-commit','pre-push'):
        q=subprocess.run(['git','rev-parse','--git-path','hooks/'+n],cwd=P,capture_output=True,text=True,check=True)
        f=P/q.stdout.strip()
        if f.exists():fail('Existing Git hook '+str(f)+'; merge manually')
if a.owner:
    if not re.fullmatch(r'@[A-Za-z0-9][A-Za-z0-9-]*(?:/[A-Za-z0-9][A-Za-z0-9_-]*)?',a.owner):fail('Expected @user or @org/team')
    f=P/'.github/CODEOWNERS';new=(P/'.github/CODEOWNERS.example').read_text().replace('@OWNER',a.owner)
    if f.exists() and f.read_text()!=new:fail('Existing CODEOWNERS; merge manually')
    f.write_text(new)
local=P/'.skill-learning';local.mkdir(exist_ok=True);config=local/'install.json'
if config.exists() and Path(json.loads(config.read_text())['skill']).resolve()!=S:fail('Project bound to another skill; owner must rebind explicitly')
config.write_text(json.dumps({'schema':1,'skill':str(S)},indent=2)+'\n')
if not a.no_git_hooks:
    for n in ('pre-commit','pre-push'):(P/'.githooks'/n).chmod(0o755)
    subprocess.run(['git','config','--local','core.hooksPath','.githooks'],cwd=P,check=True)
print('Installed learning bridge. Start agent at project root and review/trust project hooks. Configure GitHub branch rules separately.')
