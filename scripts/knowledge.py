#!/usr/bin/env python3
"""Manage verified, portable regression rules; never execute lesson text."""
import argparse, importlib.util, json, os, sys, tempfile
from pathlib import Path
S=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('quality',S/'starter/tools/quality.py');q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)
a=argparse.ArgumentParser();a.add_argument('action',choices=['check','propose']);a.add_argument('--project',type=Path,required=True);a.add_argument('--rule',type=Path);x=a.parse_args();p=x.project.resolve()
if x.action=='check':
    errors=q.regressions(p);print('\n'.join(errors) if errors else 'Verified regression registry');sys.exit(bool(errors))
if not x.rule:a.error('--rule is required')
r=q.validate(json.loads(x.rule.read_text(encoding='utf-8')))
files=[f for f in p.glob(r['glob']) if f.is_file() and not f.is_symlink() and f.resolve().is_relative_to(p)]
if not files or any(not q.passes(r,f.read_text(encoding='utf-8')) for f in files):a.error('Fixed project does not pass proposed rule')
# Project rule is committed alongside the source; global promotion is independent review.
f=p/'quality/regressions.json';d=json.loads(f.read_text());
if any(z['id']==r['id'] for z in d['rules']):a.error('Duplicate id; review existing rule')
d['rules'].append(r)
with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=f.parent,delete=False) as t:json.dump(d,t,indent=2,ensure_ascii=False);t.write('\n');tmp=t.name
os.replace(tmp,f);print('Added executable project rule; rerun gates, then propose portable starter update for review.')
