#!/usr/bin/env python3
"""Local enforcement bridge. Never sends journals or prompt text to a server."""
import sqlite3
import argparse, hashlib, importlib.util, json, os, shutil, subprocess, sys
from pathlib import Path
P=Path(__file__).resolve().parents[1]
L=P/'.skill-learning'; CONFIG=L/'install.json'
from gates import TASKS,args as gate_args
def die(msg): raise RuntimeError(msg)
def read(path): return json.loads(path.read_text(encoding='utf-8'))
def skill():
    if not CONFIG.is_file(): die('Run installed skill scripts/install.py --project PROJECT first')
    s=Path(read(CONFIG)['skill']).resolve()
    if not (s/'scripts/learn.py').is_file(): die('Installed skill missing; repair installation')
    return s

def ledger():
    s=skill(); spec=importlib.util.spec_from_file_location('learning_ledger',s/'scripts/learn.py'); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def current(): return ledger().digest(P)[0]
def policy_digest():
    root=skill();h=hashlib.sha256()
    db=root/'learning/knowledge.sqlite3'
    if db.exists():
        with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True,timeout=10) as con:
            for name,body in con.execute('SELECT name,body FROM knowledge'):
                if json.loads(body)!=read(root/'learning'/name):die('Knowledge projection differs from SQLite; owner must reconcile')
    files=[root/'SKILL.md',*(root/'scripts').glob('*.py'),*(root/'references').glob('*.md'),*(root/'learning').glob('*.json'),*(root/'starter/tools').glob('*.py'),* (root/'starter/quality').glob('*.json'),*(root/'starter/.github/workflows').glob('*.yml'),*(root/'starter').glob('*.gradle'),*(root/'starter/app').glob('*.gradle'),*(root/'templates').rglob('*.xml'),*(root/'starter/app/src').rglob('*.java'),*(root/'starter/app/src').rglob('*.xml'),*(root/'.github/workflows').glob('*.yml'),root/'skill.py']
    for f in sorted(files):h.update(str(f.relative_to(root)).encode()+b'\0'+f.read_bytes()+b'\0')
    return h.hexdigest()
def receipt():return L/'policy-receipt.json' 
def journal(): return read(L/'journal.json') if (L/'journal.json').exists() else {'sessions':[],'runs':[],'issues':[]}
def latest(): return (journal()['sessions'] or [{}])[-1]
def learn(*args,quiet=False):
    q=subprocess.run([sys.executable,str(skill()/'scripts/learn.py'),'--project',str(P),*args],cwd=P,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
    if not quiet or q.returncode: print(q.stdout,end='',file=sys.stderr)
    return q

def start():
    if latest().get('status')!='active':
        if learn('start','--task','Agent change session').returncode: die('Could not open journal')

def gradle():
    spec=importlib.util.spec_from_file_location('trusted_toolchain',skill()/'starter/tools/toolchain.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    return m.command(P)
def required_gates():
    from requirements import needs_device
    return ('assemble','lint','aar','release','bundle','release-lint','coverage','mutation','test') + (('device',) if needs_device(P) or any((P/'app/src/androidTest').rglob('*.java')) else ())
def release_review():
    from requirements import check
    errors=check(P,True)
    if errors:die('; '.join(errors))
    f=L/'review.json'
    if not f.is_file():die('Review missing: complete quality/review-template.json into .skill-learning/review.json')
    d=read(f)
    if d.get('project_digest')!=current():die('Review describes stale project')
    subprocess.run([sys.executable,str(P/'tools/review.py'),str(f)],cwd=P,check=True)
    return hashlib.sha256(f.read_bytes()).hexdigest()
def run_gate(g):
    start()
    if g in ('test','device'):
        from test_evidence import clear,check
        started=clear(P,g)
        (L/('reports-'+g+'.json')).unlink(missing_ok=True)
    if g in ('coverage','mutation'):
        from test_quality import clear,check
        started=clear(P,g)
        (L/('reports-'+g+'.json')).unlink(missing_ok=True)
    rc=learn('run','--gate',g,'--',*gradle(),*gate_args(g)).returncode
    if not rc and g in ('test','device'):
        try:
            reports=check(P,g,started)
            (L/('reports-'+g+'.json')).write_text(json.dumps({'digest':current(),'run':journal()['runs'][-1]['id'],'reports':reports}))
        except (RuntimeError,ValueError,OSError) as e:
            learn('issue','--gate',g,'--summary',str(e));return 1
    if not rc and g in ('coverage','mutation'):
        try:
            result=check(P,g,started)
            (L/('reports-'+g+'.json')).write_text(json.dumps({'digest':current(),'run':journal()['runs'][-1]['id'],'reports':result}))
        except (RuntimeError,ValueError,OSError) as e:
            learn('issue','--gate',g,'--summary',str(e));return 1
    return rc

def check_complete():
    j=journal(); s=latest(); h=current()
    if s.get('status')!='complete' or s.get('final_digest')!=h: die('Completion missing or stale; run gates and finish')
    from release import inspect
    if not receipt().is_file() or read(receipt())!={'project':h,'policy':policy_digest(),'review':release_review(),'artifacts':inspect(P)}: die('Skill policy changed or verification receipt missing; finalize again')
    verified={x['id'] for x in read(skill()/'learning/lessons.json')['lessons'] if x['status']=='verified'}
    if any(e['status']!='resolved' or e.get('lesson') not in verified for e in j['issues']): die('Unclosed or unpromoted incident')
    static_run=next((x for x in reversed(j['runs']) if x['session']==s['id'] and x['gate']=='static'),None)
    if not static_run or static_run['exit'] or static_run['before']!=h or static_run['after']!=h or static_run['argv']!=[sys.executable,str(P/'tools/enforce.py'),'static']:die('Invalid/stale static gate')
    for g in required_gates():
        r=next((x for x in reversed(j['runs']) if x['session']==s['id'] and x['gate']==g),None)
        if not r or r['exit']!=0 or r['before']!=h or r['after']!=h or r['argv']!=gradle()+gate_args(g): die('Invalid/stale fixed gate: '+g)
        if g in ('test','device'):
            from test_evidence import check
            f=L/('reports-'+g+'.json')
            if not f.is_file() or read(f)!={'digest':h,'run':r['id'],'reports':check(P,g)}:die('Missing or modified test reports: '+g)
        if g in ('coverage','mutation'):
            from test_quality import check
            f=L/('reports-'+g+'.json')
            if not f.is_file() or read(f)!={'digest':h,'run':r['id'],'reports':check(P,g)}:die('Missing or modified quality report: '+g)

def static():
    import xml.etree.ElementTree as ET
    for f in (P/'app/src').rglob('*.xml'): ET.parse(f)
    if 'learning-enforcement.gradle' not in (P/'build.gradle').read_text(): die('Gradle enforcement integration missing')
    if not (P/'.github/workflows/learning-gate.yml').exists(): die('CI workflow missing')
    subprocess.run([sys.executable,str(P/'tools/quality.py'),'all'],cwd=P,check=True)
    subprocess.run([sys.executable,str(P/'tools/requirements.py'),'check'],cwd=P,check=True)
    subprocess.run([sys.executable,str(P/'tools/design_audit.py'),'--strict'],cwd=P,check=True)
    from test_quality import profile
    profile(P)
    if 'test-quality.gradle' not in (P/'app/build.gradle').read_text():die('Test quality integration missing')
    print('Static XML, design and regression checks passed')

def git(*args): return subprocess.run(['git',*args],cwd=P,capture_output=True,text=True,check=True).stdout.strip()
def clean_index():
    if git('diff','--name-only') or git('ls-files','--others','--exclude-standard'): die('Stage all source changes; checks must describe the committed tree')
def hook(event,agent):
    data=json.load(sys.stdin); key=hashlib.sha256(str(data.get('tool_use_id') or data.get('tool_call_id') or 'serial').encode()).hexdigest()[:24]; before=L/('hook-before-'+key+'.json')
    if event=='context':
        q=learn('show',quiet=True)
        if q.returncode: die('Learning context unavailable')
        memory=subprocess.run([sys.executable,str(skill()/'scripts/project_memory.py'),'--project',str(P),'show'],cwd=P,capture_output=True,text=True,encoding='utf-8')
        if memory.returncode:die('Project memory unavailable')
        msg='P0: apply active lessons and preferences; persist explicit preferences via learn.py prefer. Never store raw prompts.\n'+q.stdout+'\nProject memory (sanitized):\n'+memory.stdout
        if agent=='gemini': print(json.dumps({'hookSpecificOutput':{'additionalContext':msg}}))
        else: print(json.dumps({'hookSpecificOutput':{'hookEventName':data.get('hook_event_name','SessionStart'),'additionalContext':msg}}))
    elif event=='pre':
        # Snapshot observed tool boundaries. All tools, including shell tools, are covered when the host emits the event.
        before.parent.mkdir(exist_ok=True);before.write_text(json.dumps({'digest':current()}))
        if data.get('tool_name') in {'Edit','Write','apply_patch','write_file','replace'}: start()
    elif event=='post':
        if not before.exists(): die('Missing pre-tool fingerprint; verify current tree manually')
        old=read(before)['digest'];before.unlink()
        if old!=current():
            start()
            if learn('run','--gate','static','--',sys.executable,str(P/'tools/enforce.py'),'static').returncode: die('Static gate failed; incident recorded')
            if run_gate('compile'): die('Compile gate failed; incident recorded')
    elif event=='stop':
        s=latest()
        if s.get('status')=='blocked':
            print('P0: report blocked task explicitly; do not claim success.',file=sys.stderr);print('{}');return
        if not s: print('{}');return # read-only turn without a recorded edit
        check_complete()
    elif event=='end': pass # Never auto-close or claim success on session termination.
    if event!='context': print('{}')

def main():
    a=argparse.ArgumentParser();a.add_argument('action',choices=['static','build-entry','verify','run','finalize','pre-commit','pre-push','hook','fingerprint']);a.add_argument('value',nargs='?');a.add_argument('agent',nargs='?');x=a.parse_args()
    if x.action=='fingerprint': print(current());return
    if x.action=='static': static();return
    if x.action=='build-entry':
        if os.getenv('SKILL_CI')=='1': static();return
        if latest().get('status')!='active': die('Start learning session before Gradle; use tools/enforce.py run assemble')
    elif x.action=='run':
        if x.value not in TASKS: die('Unknown fixed gate')
        if run_gate(x.value): die('Gate failed; see journal')
    elif x.action=='finalize':
        start(); before_policy=policy_digest()
        if learn('run','--gate','static','--',sys.executable,str(P/'tools/enforce.py'),'static').returncode: die('Static quality gate failed')
        review_hash=release_review()
        head=subprocess.run(['git','rev-parse','--verify','HEAD'],cwd=P,capture_output=True,text=True)
        if head.returncode==0:
            from anti_regression import compare
            issues=compare(P,head.stdout.strip())
            if issues:die('; '.join(issues))
        for g in required_gates():
            if run_gate(g): die('Gate failed; resolve and promote incident before retry')
        from release import inspect
        release_artifacts=inspect(P)
        if learn('finish','--required',','.join(('static',)+required_gates())).returncode: die('Learning closure failed')
        if before_policy!=policy_digest(): die('Skill policy changed during gates')
        receipt().write_text(json.dumps({'project':current(),'policy':policy_digest(),'review':review_hash,'artifacts':release_artifacts}))
        check_complete()
    elif x.action=='verify': check_complete()
    elif x.action=='pre-commit': clean_index();check_complete()
    elif x.action=='pre-push':
        clean_index()
        if git('diff','--cached','--name-only'): die('Uncommitted staged changes')
        head=git('rev-parse','HEAD')
        for line in sys.stdin:
            fields=line.split()
            if len(fields)!=4 or fields[1]!=head: die('Only verified HEAD may be pushed; verify other refs separately')
        check_complete()
    elif x.action=='hook': hook(x.value,x.agent)
if __name__=='__main__':
    try: main()
    except (RuntimeError,OSError,ValueError,KeyError,subprocess.SubprocessError) as e:
        print('P0 BLOCKED: '+str(e),file=sys.stderr);sys.exit(2)
