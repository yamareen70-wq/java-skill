#!/usr/bin/env python3
"""Local, single-writer learning ledger. No network or shell execution."""
import sqlite3
import argparse, datetime, hashlib, json, os, re, subprocess, sys, tempfile, uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def clean(s):
    s=str(s)
    s=re.sub(r'-----BEGIN [^-]+-----[\s\S]*?-----END [^-]+-----','[REDACTED KEY]',s)
    s=re.sub(r'(?i)\b(password|passwd|token|secret|api[_-]?key|authorization|storePassword|keyPassword)(\s*[:=]\s*)(?:Bearer\s+)?[^\s,;]+',r'\1\2[REDACTED]',s)
    s=re.sub(r'(?i)\b(?:gh[pousr]_[A-Za-z0-9_]+|github_pat_[A-Za-z0-9_]+|sk-[A-Za-z0-9_-]+)\b','[REDACTED]',s)
    s=re.sub(r'(?i)(https?://)[^/\s@]+@',r'\1[REDACTED]@',s)
    return s

DB=None
SHARED={'lessons.json','preferences.json'}
def shared(p): return p.parent==ROOT/'learning' and p.name in SHARED
def load(p, default):
    if DB is not None and shared(p):
        row=DB.execute('SELECT body FROM knowledge WHERE name=?',(p.name,)).fetchone()
        if row: return json.loads(row[0])
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else default

def save(p,v):
    if DB is not None and shared(p):
        body=json.dumps(v,ensure_ascii=False,sort_keys=True)
        DB.execute('INSERT INTO knowledge VALUES (?,?) ON CONFLICT(name) DO UPDATE SET body=excluded.body',(p.name,body))
        DB.execute('INSERT INTO audit(name,at,digest) VALUES (?,?,?)',(p.name,now(),hashlib.sha256(body.encode()).hexdigest()))
    p.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=p.parent,delete=False) as f:
        json.dump(v,f,ensure_ascii=False,indent=2); f.write('\n'); tmp=Path(f.name)
    try: os.replace(tmp,p)
    finally: tmp.unlink(missing_ok=True)

def digest(p):
    h=hashlib.sha256(); count=0
    skip={'.git','.gradle','.idea','.skill-learning','build','__pycache__','.venv','node_modules','learning','local-captures'}
    for base,dirs,files in os.walk(p):
        dirs[:]=sorted(d for d in dirs if d not in skip and not (Path(base)/d).is_symlink())
        for n in sorted(files):
            f=Path(base)/n
            if f.is_symlink() or n in {'local.properties','keystore.properties','.env'} or n.startswith('.env.') or f.suffix.lower() in {'.jks','.keystore','.p12','.pem','.key'}: continue
            h.update(str(f.relative_to(p)).encode()); h.update(b'\0')
            with f.open('rb') as inp:
                for b in iter(lambda:inp.read(65536),b''): h.update(b)
            h.update(b'\0'); count+=1
    return h.hexdigest(),count

def fail(s): raise SystemExit('BLOCKED: '+s)
def add(sub,n,opts):
    p=sub.add_parser(n)
    for arg,kw in opts: p.add_argument(arg,**kw)
    return p

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--project',type=Path,required=True); sub=p.add_subparsers(dest='action',required=True)
    req=lambda a:(a,{'required':True})
    sub.add_parser('show'); search=add(sub,'search',[req('--query')]); search.add_argument('--version',default='');add(sub,'start',[req('--task')]); run=add(sub,'run',[req('--gate')]);run.add_argument('command',nargs=argparse.REMAINDER)
    add(sub,'issue',[req('--gate'),req('--summary')]);add(sub,'resolve',[req('--id'),req('--cause'),req('--fix'),req('--regression')]);add(sub,'promote',[req('--id'),req('--rule'),req('--scope'),req('--versions')]);
    pr=add(sub,'prefer',[req('--key'),req('--value'),req('--source')]);pr.add_argument('--scope',choices=['skill','project'],required=True);pr.add_argument('--candidate',action='store_true');pr.add_argument('--category',choices=['global','language','design','architecture','project','component','forbidden'],default='global')
    fr=add(sub,'forget',[req('--key')]);fr.add_argument('--scope',choices=['skill','project'],required=True)
    add(sub,'blocked',[req('--reason')]);add(sub,'finish',[('--required',{'default':'assemble,lint,test'})]);a=p.parse_args()
    project=a.project.resolve();
    if not project.is_dir(): fail('Project directory not found')
    local=project/'.skill-learning'; journal=local/'journal.json'; prefs=ROOT/'learning/preferences.json'; lessons=ROOT/'learning/lessons.json'
    j=load(journal,{'schema':1,'project_id':uuid.uuid4().hex,'sessions':[],'runs':[],'issues':[]}); action=a.action
    def write():save(journal,j)
    def active():
        if not j['sessions'] or j['sessions'][-1]['status']!='active':fail('Start a session first')
        return j['sessions'][-1]
    def issue(gate,summary,run_id=None):
        session=active(); e={'id':'E%04d'%(len(j['issues'])+1),'session':session['id'],'gate':gate,'summary':clean(summary),'run':run_id,'created':now(),'after_run':len(j['runs']),'status':'open','fingerprint':hashlib.sha256((gate+'\0'+re.sub(r'\b\d+\b','#',clean(summary))).encode()).hexdigest()[:20]};j['issues'].append(e);return e
    def get_issue():
        e=next((e for e in j['issues'] if e['id']==a.id),None)
        if not e:fail('Unknown issue')
        return e
    if action=='search':
        words=set(re.findall(r'\w+',a.query.lower())); lessons_data=load(lessons,{'lessons':[]})['lessons']; hits=[]
        for e in lessons_data:
            if e['status']!='verified':continue
            if a.version and a.version not in e['versions']:continue
            score=len(words & set(re.findall(r'\w+', (e['rule']+' '+e['scope']).lower())))
            if score:hits.append((score,e))
        groups={}
        for e in j['issues']:
            key=e.get('fingerprint',e['id']);groups.setdefault(key,[]).append(e['id'])
        print(json.dumps({'matching_lessons':[e for _,e in sorted(hits,key=lambda x:-x[0])], 'incident_groups':groups},ensure_ascii=False,indent=2));return
    if action=='show':
        shared=load(prefs,{'preferences':[]}); specific=load(local/'preferences.json',{'preferences':[]})
        effective={e['key']:e for d in (shared,specific) for e in d['preferences'] if e['status']=='active'}
        print(json.dumps({'effective_preferences':effective,'skill_preferences':shared, 'project_preferences':specific, 'lessons':load(lessons,{'lessons':[]}), 'open_issues':[e for e in j['issues'] if e['status']=='open'],'last_session':j['sessions'][-1] if j['sessions'] else None},ensure_ascii=False,indent=2));return
    if action in ('prefer','forget'):
        dest=prefs if a.scope=='skill' else local/'preferences.json'; d=load(dest,{'schema':1,'preferences':[]})
        if action=='forget': d['preferences']=[x for x in d['preferences'] if x['key']!=a.key];save(dest,d);return
        if not re.fullmatch(r'[a-zA-Z0-9_.-]+',a.key):fail('Invalid preference key')
        value=clean(a.value);source=clean(a.source)
        if not a.candidate:
            for e in d['preferences']:
                if e['key']==a.key and e['status']=='active':e['status']='superseded'
        d['preferences'].append({'key':a.key,'value':value,'scope':a.scope,'category':a.category,'source':source,'status':'candidate' if a.candidate else 'active','created':now()});save(dest,d);print('Preference recorded');return
    if action=='start':
        if j['sessions'] and j['sessions'][-1]['status']=='active':fail('Existing active session; continue it or mark blocked')
        sid='S%04d'%(len(j['sessions'])+1);j['sessions'].append({'id':sid,'task':clean(a.task),'status':'active','started':now(),'initial_digest':digest(project)[0]});write();print(sid);return
    session=active()
    if action=='run':
        cmd=a.command[1:] if a.command and a.command[0]=='--' else a.command
        if not cmd:fail('No command supplied after --')
        if (project/'tools/enforce.py').is_file() and a.gate in {'assemble','lint','test','compile','device','release','bundle','release-lint','aar','coverage','mutation'}:
            import importlib.util
            spec=importlib.util.spec_from_file_location('trusted_toolchain',ROOT/'starter/tools/toolchain.py'); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
            prefix=m.command(project)
            spec2=importlib.util.spec_from_file_location('trusted_gates',ROOT/'starter/tools/gates.py'); gates=importlib.util.module_from_spec(spec2);spec2.loader.exec_module(gates)
            if cmd!=prefix+gates.args(a.gate):fail('Reserved gate requires verified Gradle wrapper task via tools/enforce.py')
        before,count=digest(project); start=now(); excerpt=''
        try:
            proc=subprocess.run(cmd,cwd=project,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',shell=False)
            rc=proc.returncode; output=clean(proc.stdout)
        except OSError as e:rc=127;output=clean(str(e))
        # Retain only a bounded redacted excerpt; the full output is not saved.
        lines=output.splitlines(); diagnostic=[l for l in lines if re.search(r'error|exception|failed|warning|fatal|could not|cannot',l,re.I)]
        excerpt='\n'.join((diagnostic[-40:] if diagnostic else lines[-25:]))[-12000:]
        after,_=digest(project); runid='R%05d'%(len(j['runs'])+1)
        record={'id':runid,'session':session['id'],'gate':a.gate,'argv':[clean(x) for x in cmd],'started':start,'ended':now(),'exit':rc,'before':before,'after':after,'file_count':count,'diagnostics':excerpt}
        j['runs'].append(record)
        if rc!=0 or before!=after:
            e=issue(a.gate,excerpt or ('Source changed during gate' if before!=after else 'Nonzero exit'),runid); print('Incident '+e['id'])
        write();print(output);print(f'{runid}: exit={rc}, source_unchanged={before==after}');sys.exit(rc if rc else (1 if before!=after else 0))
    if action=='issue':print(issue(a.gate,a.summary)['id']);write();return
    if action=='resolve':
        e=get_issue()
        if e['status']!='open':fail('Issue is not open')
        current=digest(project)[0]
        eligible=[r for r in j['runs'][e['after_run']:] if r['session']==session['id'] and r['exit']==0 and r['before']==r['after']==current]
        def last(gate):return next((r for r in reversed(eligible) if r['gate']==gate),None)
        original=next((r for r in j['runs'] if r['id']==e['run']),None)
        gate=next((r for r in reversed(eligible) if r['gate']==e['gate'] and (original is None or r['argv']==original['argv'])),None);reg=last(a.regression)
        if not gate or not reg or gate['id']==reg['id']:fail('Need separate passing original gate and regression on current source, after incident')
        e.update(status='resolved',cause=clean(a.cause),fix=clean(a.fix),verification=gate['id'],regression=reg['id'],resolved=now());write();print('Resolved '+e['id']);return
    if action=='promote':
        e=get_issue()
        if e['status']!='resolved':fail('Only verified resolved incidents can be promoted')
        d=load(lessons,{'schema':1,'lessons':[]}); key=hashlib.sha256((a.rule+'\0'+a.scope+'\0'+a.versions).encode()).hexdigest()[:16]
        # No raw diagnostics, project paths, command arguments or user identity in shared rules.
        entry=next((x for x in d['lessons'] if x['id']==key),None)
        evidence={'ref':hashlib.sha256((j['project_id']+e['id']).encode()).hexdigest()[:16],'verified_at':e['resolved'],'gate':e['gate'],'regression_gate':next(r['gate'] for r in j['runs'] if r['id']==e['regression'])}
        if entry:
            if evidence not in entry['evidence']:entry['evidence'].append(evidence)
        else:d['lessons'].append({'id':key,'status':'verified','rule':clean(a.rule),'scope':clean(a.scope),'versions':clean(a.versions),'evidence':[evidence]})
        save(lessons,d);e['lesson']=key;write();print('Promoted '+key);return
    if action=='blocked':session.update(status='blocked',reason=clean(a.reason),ended=now());write();print('Task blocked');return
    if action=='finish':
        required=[x.strip() for x in a.required.split(',') if x.strip()]
        if not required:fail('Empty required gate list')
        if not {'assemble','lint','test'}.issubset(required):
            if not ((project/'SKILL.md').is_file() and (project/'scripts/check-skill.py').is_file() and {'skill-check','learning-tests'}.issubset(required)):
                fail('Android completion requires assemble, lint and test; only skill-only tasks may use skill gates')
        current=digest(project)[0];missing=[]
        for gate in required:
            r=next((x for x in reversed(j['runs']) if x['session']==session['id'] and x['gate']==gate),None)
            if not r or r['exit']!=0 or r['before']!=current or r['after']!=current:missing.append(gate)
        verified={l['id'] for l in load(lessons,{'lessons':[]})['lessons'] if l['status']=='verified'}
        pending=[e['id'] for e in j['issues'] if e['status']=='open' or e.get('lesson') not in verified]
        if missing or pending:fail(f'Missing/stale gates: {missing}; unclosed/unpromoted incidents: {pending}')
        session.update(status='complete',ended=now(),final_digest=current,required=required);write();print('Completion gate passed (recorded checks only)');return
def serialized_main():
    global DB
    path=ROOT/'learning/knowledge.sqlite3';path.parent.mkdir(exist_ok=True)
    DB=sqlite3.connect(path,timeout=120,isolation_level=None)
    # Do not change journal mode at concurrent startup; existing databases retain their mode.
    # Serialize schema initialization and writes using the same transaction.
    DB.execute('PRAGMA busy_timeout=120000')
    DB.execute('BEGIN IMMEDIATE')
    try:
        DB.execute('CREATE TABLE IF NOT EXISTS knowledge(name TEXT PRIMARY KEY, body TEXT NOT NULL)')
        DB.execute('CREATE TABLE IF NOT EXISTS audit(seq INTEGER PRIMARY KEY, name TEXT, at TEXT, digest TEXT)')
        for name in SHARED:
            p=ROOT/'learning'/name
            if p.exists(): DB.execute('INSERT OR IGNORE INTO knowledge VALUES (?,?)',(name,json.dumps(json.loads(p.read_text(encoding='utf-8')),ensure_ascii=False)))
        try:main()
        except SystemExit: DB.commit();raise
        else:DB.commit()
    except BaseException:
        if DB.in_transaction:DB.rollback()
        raise
    finally:DB.close();DB=None
if __name__=='__main__': serialized_main()
