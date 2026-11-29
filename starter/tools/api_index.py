"""Index actual JVM declarations, resource symbols and AAR metadata without class loading."""
import argparse,hashlib,json,zipfile,io,re
from pathlib import Path
from classfile import parse
P=Path(__file__).resolve().parents[1]
META='META-INF/com/android/build/gradle/aar-metadata.properties'
MAX_CLASS=16*1024*1024

def index(path):
    path=Path(path)
    if path.suffix.lower() not in ('.jar','.aar'):raise ValueError('Expected AAR or JAR: '+str(path))
    data={'schema':2,'artifact':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'metadata':{},'classes':[],'symbols':[],'declarations':[]}
    seen=set()
    def classes(j,origin):
        # Android uses base class entries; multi-release JVM overrides are not Android declarations.
        for entry in j.infolist():
            n=entry.filename
            if not n.endswith('.class') or n.startswith('META-INF/') or n=='module-info.class':continue
            if entry.file_size>MAX_CLASS:raise ValueError('Unexpected class size: '+n)
            try:d=parse(j.read(entry))
            except (ValueError,UnicodeError) as e:raise ValueError(f'{path.name}:{origin}:{n}: {e}') from e
            if d['name']!=n[:-6].replace('/','.'):raise ValueError('Class entry/name mismatch: '+n)
            if d['name'] in seen:raise ValueError('Duplicate class inside archive: '+d['name'])
            seen.add(d['name']);d['origin']=origin;data['declarations'].append(d)
    with zipfile.ZipFile(path) as z:
        if META in z.namelist():
            for line in z.read(META).decode().splitlines():
                k,sep,v=line.partition('=')
                if sep:data['metadata'][k.strip()]=v.strip()
        if 'R.txt' in z.namelist():
            for line in z.read('R.txt').decode().splitlines():
                a=line.split()
                if len(a)>2:data['symbols'].append(a[1]+'/'+a[2])
        if path.suffix.lower()=='.jar':classes(z,path.name)
        else:
            for n in z.namelist():
                if n=='classes.jar' or (n.startswith('libs/') and n.endswith('.jar')):
                    if z.getinfo(n).file_size>100*1024*1024:raise ValueError('Unexpected nested archive size')
                    with zipfile.ZipFile(io.BytesIO(z.read(n))) as j:classes(j,n)
    data['classes']=sorted(seen);data['symbols']=sorted(set(data['symbols']));data['declarations'].sort(key=lambda d:d['name'])
    return data

def version(v):return tuple(int(x) for x in re.findall(r'\d+',v)[:3])
def audit(paths,compile_sdk=35,agp='8.7.3'):
    result=[index(p) for p in paths];errors=[]
    if not result:errors.append('No resolved artifacts')
    for r in result:
        m=r['metadata']
        if int(m.get('minCompileSdk','0'))>compile_sdk:errors.append(r['artifact']+': minCompileSdk '+m['minCompileSdk'])
        if int(m.get('minCompileSdkExtension','0'))>0:errors.append(r['artifact']+': SDK extension requires explicit review')
        if m.get('minAndroidGradlePluginVersion') and version(m['minAndroidGradlePluginVersion'])>version(agp):errors.append(r['artifact']+': min AGP '+m['minAndroidGradlePluginVersion'])
    if errors:raise ValueError('; '.join(errors))
    return result

def lookup(data,query,owner=None,descriptor=None,visibility='api',inherited=False,limit=100):
    if any(r.get('schema')!=2 for r in data):raise ValueError('Old class-only index; regenerate it')
    if inherited and not owner:raise ValueError('--inherited requires --owner')
    owners={}
    for r in data:
        for d in r['declarations']:owners.setdefault(d['name'],[]).append(d)
    selected={owner} if owner else set(owners)
    missing=set();ambiguous=set()
    if inherited:
        pending=[owner]
        while pending:
            name=pending.pop();defs=owners.get(name,[])
            if not defs:missing.add(name);continue
            if len(defs)>1:ambiguous.add(name)
            for d in defs:
                for ancestor in [d['superclass'],*d['interfaces']]:
                    if ancestor and ancestor not in selected:selected.add(ancestor);pending.append(ancestor)
    q=query.casefold();result=[];total=0
    for r in data:
        for d in r['declarations']:
            if d['name'] not in selected:continue
            for m in d['methods']:
                if visibility=='api' and (m['visibility'] not in ('public','protected') or 'synthetic' in m['modifiers']):continue
                if inherited and d['name']!=owner and m['kind']!='method':continue
                if inherited and d['name']!=owner and m['visibility']=='private':continue
                if descriptor is not None and m['descriptor']!=descriptor:continue
                if q not in (m['display']+' '+m['descriptor']+' '+str(m['generic_signature'])).casefold():continue
                total+=1
                if len(result)<limit:result.append(dict(m,artifact=r['artifact'],origin=d['origin'],inherited_from=d['name'] if owner and owner!=d['name'] else None))
    return {'total':total,'matches':result,'truncated':total>limit,'missing_ancestors':sorted(missing),'ambiguous_ancestors':sorted(ambiguous),'note':'Declared JVM signatures; inherited candidates are not Java overload/accessibility resolution. Compiler is authoritative.'}

def main():
    a=argparse.ArgumentParser();a.add_argument('action',choices=['audit','index','lookup','methods']);a.add_argument('paths',nargs='*',type=Path);a.add_argument('--list',type=Path);a.add_argument('--output',type=Path,default=P/'app/build/reports/skill/api-index.json');a.add_argument('--query',default='');a.add_argument('--owner');a.add_argument('--descriptor');a.add_argument('--visibility',choices=['api','all'],default='api');a.add_argument('--inherited',action='store_true');a.add_argument('--limit',type=int,default=100);x=a.parse_args()
    if not 1<=x.limit<=10000:a.error('limit must be 1..10000')
    if x.action in ('lookup','methods'):
        if not x.query and not x.owner:a.error('--query or --owner required')
        data=json.loads(x.output.read_text());matches=lookup(data,x.query,x.owner,x.descriptor,x.visibility,x.inherited,x.limit)
        if x.action=='lookup':
            matches['resources_and_classes']=[{'artifact':r['artifact'],'classes':[v for v in r['classes'] if x.query.lower() in v.lower()][:x.limit],'symbols':[v for v in r['symbols'] if x.query.lower() in v.lower()][:x.limit]} for r in data if x.query and any(x.query.lower() in v.lower() for v in r['classes']+r['symbols'])]
        print(json.dumps(matches,indent=2,ensure_ascii=True));return
    paths=x.paths+([Path(s) for s in x.list.read_text().splitlines() if s] if x.list else [])
    if not paths:a.error('No archives')
    d=audit(paths) if x.action=='audit' else [index(p) for p in paths];x.output.parent.mkdir(parents=True,exist_ok=True);x.output.write_text(json.dumps(d,separators=(',',':'),ensure_ascii=True));print(f'Indexed {len(d)} archives, {sum(len(c["methods"]) for r in d for c in r["declarations"])} declared JVM methods/constructors/initializers')
if __name__=='__main__':main()
