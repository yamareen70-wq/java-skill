#!/usr/bin/env python3
"""Exercise ledger in a temporary isolated skill/project, not real preferences."""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp);skill=d/'skill';(skill/'scripts').mkdir(parents=True);shutil.copy(root/'scripts/learn.py',skill/'scripts');shutil.copytree(root/'learning',skill/'learning');p=d/'project';p.mkdir();(p/'source.java').write_text('before')
    def call(*args,ok=True):
        q=subprocess.run([sys.executable,str(skill/'scripts/learn.py'),'--project',str(p),*args],capture_output=True,text=True)
        assert (q.returncode==0)==ok,(args,q.stdout,q.stderr)
        return q.stdout
    def gate(name,success=True):return call('run','--gate',name,'--',sys.executable,'-c', 'from pathlib import Path; ok=Path("source.java").read_text()!="before"; print("OK" if ok else "error token=example_secret");raise SystemExit(0 if ok else 1)',ok=success)
    call('start','--task','test');gate('compile',False);call('finish',ok=False)
    call('resolve','--id','E0001','--cause','test','--fix','test','--regression','regression',ok=False)
    (p/'source.java').write_text('fixed');gate('compile');gate('regression');call('resolve','--id','E0001','--cause','test','--fix','test','--regression','regression')
    for g in ('assemble','lint','test'):gate(g)
    call('finish',ok=False);call('finish','--required','compile',ok=False);call('promote','--id','E0001','--rule','Test rule','--scope','test','--versions','1')
    (p/'source.java').write_text('changed again');call('finish',ok=False)
    for g in ('assemble','lint','test'):gate(g)
    call('finish');call('prefer','--key','test.key','--value','a','--scope','skill','--source','explicit');call('prefer','--key','test.key','--value','b','--scope','skill','--source','explicit');call('prefer','--key','test.key','--value','c','--scope','skill','--source','inferred','--candidate');call('prefer','--key','test.key','--value','local','--scope','project','--source','explicit')
    assert json.loads(call('show'))['effective_preferences']['test.key']['value']=='local'
    shared=json.loads((skill/'learning/preferences.json').read_text())['preferences']; assert [e['value'] for e in shared if e['key']=='test.key' and e['status']=='active']==['b']
    call('forget','--key','test.key','--scope','skill');assert not any(e['key']=='test.key' for e in json.loads((skill/'learning/preferences.json').read_text())['preferences'])
    assert 'example_secret' not in (p/'.skill-learning/journal.json').read_text(); assert len(json.loads((skill/'learning/lessons.json').read_text())['lessons'])==len(json.loads((root/'learning/lessons.json').read_text())['lessons'])+1
    call('start','--task','blocked test');call('blocked','--reason','SDK unavailable');call('finish',ok=False)
print('PASS: capture, redaction, evidence gating, promotion, stale checks, preference supersession/candidates/scope/removal, blocked session')
