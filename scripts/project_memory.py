"""Private per-project decision/progress memory with append-only revisions."""
import argparse,json,sqlite3,uuid,datetime,re,sys
from pathlib import Path
S=Path(__file__).resolve().parents[1]; CATEGORIES=('architecture','requirements','decisions','progress','known-issues','history')
def record(db,project,category,key,value):
    if category not in CATEGORIES or not re.fullmatch(r'[a-zA-Z0-9_.-]{1,100}',key):raise ValueError('Invalid category/key')
    if not value.strip() or len(value)>4000 or re.search(r'(?i)(?:password|api[_ -]?key|secret|token)\s*[:=]|-----BEGIN .*PRIVATE KEY|ghp_[A-Za-z0-9]+',value):raise ValueError('Empty/oversized or possible secret; keep summaries only')
    with db:db.execute('INSERT INTO memory(project,category,key,value,at) VALUES (?,?,?,?,?)',(project,category,key,value,datetime.datetime.now(datetime.timezone.utc).isoformat()))
def connect(path):
    db=sqlite3.connect(path,timeout=20);db.execute('PRAGMA busy_timeout=20000');db.execute('BEGIN IMMEDIATE');db.execute('CREATE TABLE IF NOT EXISTS memory(seq INTEGER PRIMARY KEY,project TEXT,category TEXT,key TEXT,value TEXT,at TEXT)');db.commit();return db
def ident(project):
    d=project/'.skill-learning';d.mkdir(exist_ok=True);f=d/'project-memory-id'
    if not f.exists():
        try:
            with f.open('x') as w:w.write(str(uuid.uuid4()))
        except FileExistsError:pass
    return str(uuid.UUID(f.read_text().strip()))
def main():
    a=argparse.ArgumentParser();a.add_argument('--project',type=Path,required=True);a.add_argument('action',choices=['record','show','history']);a.add_argument('--category',choices=CATEGORIES);a.add_argument('--key');a.add_argument('--value');x=a.parse_args();p=x.project.resolve()
    if not p.is_dir():a.error('Missing project')
    id=ident(p);db=connect(S/'learning/project-memory.sqlite3')
    if x.action=='record':
        if not all((x.category,x.key,x.value)):a.error('Record requires category, key and sanitized value')
        record(db,id,x.category,x.key,x.value);print('Saved scoped revision');return
    rows=db.execute('SELECT category,key,value,at FROM memory WHERE project=? ORDER BY seq DESC',(id,)).fetchall();result=[];seen=set()
    for c,k,v,t in rows:
        if x.category and c!=x.category:continue
        if x.action=='show' and (c,k) in seen:continue
        seen.add((c,k));result.append({'category':c,'key':k,'value':v,'at':t})
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
