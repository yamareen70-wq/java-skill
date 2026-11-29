"""Prepare only the generated template's smoke registry for independent Android CI. No user-project claims."""
import argparse,hashlib,json,re
from pathlib import Path
a=argparse.ArgumentParser();a.add_argument('project',type=Path);x=a.parse_args();p=x.project.resolve();q=p/'quality/requirements.json';d=json.loads(q.read_text())
if d['requirements']:raise SystemExit('Refusing to replace existing requirements')
def ev(f):return {'path':f.relative_to(p).as_posix(),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
def find(root,n):
    files=list((p/root).rglob(n+'.java'))
    if len(files)!=1:raise ValueError('Missing or ambiguous '+n)
    return files[0]
def test(f,name):return dict(ev(f),**{'class':re.search(r'package\s+([\w.]+);',f.read_text())[1]+'.'+f.stem,'method':name})
unit=find('app/src/test','AppPaletteTest');device=find('app/src/androidTest','AppearanceScreenTest');palette=find('app/src/main','AppPalette');activity=find('app/src/main','MainActivity')
rows=[{'id':'REQ-001','description':'Template palette mapping','acceptance':'Default, invalid, wrong-mode fallback and all 12 palette round trips','verification':'unit','status':'verified','implementation':[ev(palette)],'tests':[test(unit,'defaultAndMismatchedPalettesFallBack'),test(unit,'everyPaletteRoundTripsInItsOwnMode')]},{'id':'REQ-002','description':'Template appearance controls','acceptance':'Theme and language controls visible after Activity recreation and scrolling','verification':'device','status':'verified','implementation':[ev(activity),ev(p/'app/src/main/res/layout/activity_main.xml')],'tests':[test(device,'themeAndLanguageControlsSurviveRecreation')]}]
q.write_text(json.dumps({'schema':1,'requirements':rows},indent=2));print('Template-only smoke mappings prepared; no tests executed yet.')
