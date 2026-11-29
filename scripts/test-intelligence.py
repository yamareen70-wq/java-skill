#!/usr/bin/env python3
import json, shutil, sqlite3, subprocess, sys, tempfile
from pathlib import Path
S=Path(__file__).resolve().parents[1]
def run(*args,ok=True):
    x=subprocess.run([sys.executable,*map(str,args)],capture_output=True,text=True,timeout=30)
    assert (x.returncode==0)==ok,(args,x.stdout,x.stderr)
    return x
with tempfile.TemporaryDirectory() as t:
    p=Path(t)/'project';shutil.copytree(S/'starter',p);q=p/'tools/quality.py';run(q,'all')
    f=p/'app/src/main/res/layout/activity_main.xml';good=f.read_text();f.write_text(good.replace('@string/theme','hardcoded').replace('@dimen/screen_padding','12dp'));x=run(q,'all',ok=False);assert 'literal display text' in x.stderr and 'literal dimension' in x.stderr
    f.write_text(good);r={'id':'forbidden-demo','glob':'app/src/main/res/layout/*.xml','kind':'forbid-literal','pattern':'badexample','good':'<a/>','bad':'<badexample/>'};rule=Path(t)/'rule.json';rule.write_text(json.dumps(r));run(S/'scripts/knowledge.py','propose','--project',p,'--rule',rule);run(q,'all');f.write_text(good+'<!-- badexample -->');run(q,'all',ok=False);f.write_text(good)
    r['id']='invalid';r['bad']='also good';rule.write_text(json.dumps(r));run(S/'scripts/knowledge.py','propose','--project',p,'--rule',rule,ok=False)
    run(p/'tools/review.py',p/'quality/review-template.json',ok=False)
    sk=Path(t)/'skill';(sk/'scripts').mkdir(parents=True);shutil.copy(S/'scripts/learn.py',sk/'scripts');shutil.copytree(S/'learning',sk/'learning',ignore=shutil.ignore_patterns('*.sqlite3*'));cmd=[sys.executable,str(sk/'scripts/learn.py'),'--project',str(p),'prefer','--scope','skill','--source','explicit','--value','test','--key'];children=[subprocess.Popen(cmd+[f'fixture.{i}'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) for i in range(4)]
    for c in children:
        out,err=c.communicate(timeout=30);assert c.returncode==0,(out,err)
    with sqlite3.connect(sk/'learning/knowledge.sqlite3') as db:
        d=json.loads(db.execute("SELECT body FROM knowledge WHERE name='preferences.json'").fetchone()[0]);assert len([x for x in d['preferences'] if x['key'].startswith('fixture.')])==4;assert db.execute('SELECT count(*) FROM audit').fetchone()[0]>=4
    run(S/'scripts/dependencies.py');run(S/'scripts/wrapper.py','--project',p,ok=False)
    try:from PIL import Image
    except ImportError:print('SKIP visual comparison: Pillow not installed')
    else:
        a=Path(t)/'a.png';b=Path(t)/'b.png';Image.new('RGB',(4,4),'white').save(a);Image.new('RGB',(4,4),'black').save(b);run(p/'tools/visual.py','compare',a,a);run(p/'tools/visual.py','compare',a,b,ok=False);print('PASS synthetic image comparison (no device)')
print('PASS quality lint, permanent rule positive/negative fixtures, incomplete review rejection, concurrent SQLite preferences/audit, pin check and missing-wrapper rejection')
