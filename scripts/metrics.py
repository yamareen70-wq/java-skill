#!/usr/bin/env python3
"""Measured journal counts only; not an invented quality score."""
import argparse,json,collections
from pathlib import Path
a=argparse.ArgumentParser();a.add_argument('--project',type=Path,required=True);x=a.parse_args();j=json.loads((x.project/'.skill-learning/journal.json').read_text());sessions=j['sessions'];runs=j['runs'];issues=j['issues'];c=collections.Counter(e.get('fingerprint',e['id']) for e in issues);first=[]
for s in sessions:
    r=next((r for r in runs if r['session']==s['id'] and r['gate']=='assemble'),None)
    if r:first.append(r['exit']==0 and r['before']==r['after'])
print(json.dumps({'sessions':len(sessions),'completed':sum(s['status']=='complete' for s in sessions),'blocked':sum(s['status']=='blocked' for s in sessions),'open_incidents':sum(e['status']=='open' for e in issues),'repeated_incidents':sum(n-1 for n in c.values()),'first_assemble_success':sum(first),'sessions_with_assemble':len(first),'source':'local journal; not independent certification'},indent=2))
