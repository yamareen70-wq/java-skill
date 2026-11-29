#!/usr/bin/env python3
"""Deterministic, offline quality and declarative regression checks. No exec of learned text."""
import argparse, hashlib, json, re, sys, xml.etree.ElementTree as ET
from pathlib import Path
P=Path(__file__).resolve().parents[1]
A='{http://schemas.android.com/apk/res/android}'
TOOLS='{http://schemas.android.com/tools}'
HEX=re.compile(r'^#[0-9a-fA-F]{3,8}$')
SIZE=re.compile(r'^-?(?:\d+(?:\.\d+)?|\.\d+)(dp|sp|dip|px|pt|mm|in)$')
LEGACY={'Button','EditText','CheckBox','RadioButton','Switch','ToggleButton','Spinner','ImageButton','TextView','android.widget.Button','android.widget.EditText','android.widget.CheckBox','android.widget.RadioButton','android.widget.Switch','android.widget.TextView','androidx.appcompat.widget.AppCompatButton','androidx.appcompat.widget.AppCompatEditText'}
def resource_api_errors(root, folder, min_sdk):
    """Known framework attributes; Android Lint remains the full API authority."""
    version = re.search(r'(?:^|-)v(\d+)(?:-|$)', folder)
    api = max(min_sdk, int(version.group(1)) if version else 0)
    required = {'android:windowLightNavigationBar': 27, 'android:windowLightStatusBar': 23}
    errors = []
    for node in root.iter():
        name = node.get('name') if node.tag == 'item' else None
        if name in required and api < required[name]:
            errors.append(f'{name} requires API {required[name]} (resource API {api})')
        for attr, level in required.items():
            if A+attr.split(':',1)[1] in node.attrib and api < level:
                errors.append(f'{attr} requires API {level} (resource API {api})')
    return errors

def portable_java_errors(text):
    """Narrow guard for a known platform type. Compiler is still authoritative."""
    return ['PdfDocument is not AutoCloseable; finish pages and close in finally'] if re.search(r'\\btry\\s*\\(\\s*(?:final\\s+)?(?:android\\.graphics\\.pdf\\.)?PdfDocument\\s+\\w+\\s*=', text) else []

def vector_fallback_errors(root, folder, min_sdk, gradle):
    version=re.search(r'(?:^|-)v(\\d+)(?:-|$)',folder)
    if root.tag!='vector' or max(min_sdk,int(version.group(1)) if version else 0)>=24:return []
    has_even_odd=any(n.get(A+'fillType')=='evenOdd' for n in root.iter())
    if not has_even_odd:return []
    dynamic=any(v.startswith(('@dimen/','?attr/','?android:attr/')) for n in root.iter() for v in n.attrib.values())
    support=re.search(r'vectorDrawables\\.useSupportLibrary\\s*(?:=\\s*)?true\\b',gradle)
    return ['API<24 vector evenOdd with theme/dimension references risks unsupported raster fallback; use compatible paths, qualified resources or verified support-library vector configuration'] if dynamic and not support else []

def report(p):
    errors=[]
    def err(f,msg): errors.append(f'{f.relative_to(p)}: {msg}')
    for res in sorted(p.glob('**/src/main/res')):
        if any(x in {'build','.gradle'} for x in res.parts):continue
        module = res.parents[2]
        gradle = module/'build.gradle'
        build_text = gradle.read_text(encoding='utf-8') if gradle.is_file() else ''
        match = re.search(r'\bminSdk(?:Version)?\s*(?:=\s*)?(\d+)\b', build_text)
        min_sdk = int(match.group(1)) if match else 23
        for f in res.rglob('*.xml'):
            try:root=ET.parse(f).getroot()
            except ET.ParseError as e:err(f,str(e));continue
            for message in resource_api_errors(root, f.parent.name, min_sdk)+vector_fallback_errors(root,f.parent.name,min_sdk,build_text):err(f,message)
            if not f.parent.name.startswith('layout'):continue
            for n in root.iter():
                if n.tag in LEGACY:err(f,'legacy widget '+n.tag)
                for k,v in n.attrib.items():
                    if k.startswith(TOOLS):continue
                    name=k.split('}')[-1]
                    if HEX.fullmatch(v):err(f,'literal color '+name)
                    if SIZE.fullmatch(v) and float(re.match(r'^-?[\d.]+',v)[0])!=0:err(f,'literal dimension '+name)
                    if k in {A+'text',A+'hint',A+'contentDescription',A+'tooltipText'} and v and not v.startswith(('@','?')):err(f,'literal display text '+name)
                if n.tag.endswith(('ImageButton','MaterialButton')) and n.get(A+'text') is None and any(k.endswith('}icon') or k==A+'src' for k in n.attrib) and not n.get(A+'contentDescription'):err(f,'icon-only control missing contentDescription')
        def strings(folder):
            out={}
            for f in folder.glob('*.xml'):
                try:
                    for n in ET.parse(f).getroot():
                        if n.tag in ('string','plurals','string-array') and n.get('name') and n.get('translatable')!='false':out[n.get('name')]=n.tag
                except ET.ParseError:pass
            return out
        base=strings(res/'values'); ar=strings(res/'values-ar')
        for k in sorted(base.keys()-ar.keys()):err(res,'missing Arabic resource '+k)
        for k in sorted(ar.keys()&base.keys()):
            if ar[k]!=base[k]:err(res,'resource type mismatch '+k)
    for f in p.glob('**/src/main/java/**/*.java'):
        if 'build' in f.parts:continue
        t=f.read_text(encoding='utf-8')
        if 'import android.graphics.pdf.PdfDocument;' in t or 'android.graphics.pdf.PdfDocument' in t:
            for message in portable_java_errors(t):err(f,message)
        for m in re.finditer(r'\b(?:setText|setHint|setContentDescription|setTitle|setMessage)\s*\(\s*"(?:[^"\\]|\\.)+"',t):err(f,'probable literal display text at line '+str(t.count('\n',0,m.start())+1))
        for m in re.finditer(r'\bColor\.parseColor\s*\(\s*"#',t):err(f,'literal Java color at line '+str(t.count('\n',0,m.start())+1))
    return errors

def passes(rule,text):
    kind=rule['kind']; pattern=rule.get('pattern','')
    if kind=='xml-valid':
        try:ET.fromstring(text);return True
        except ET.ParseError:return False
    if kind=='forbid-literal':return pattern not in text
    if kind=='require-literal':return pattern in text
    raise ValueError('Unknown rule kind '+kind)
def validate(rule):
    if not re.fullmatch(r'[A-Za-z0-9_.-]{1,80}',rule['id']):raise ValueError('Invalid rule id')
    g=rule['glob'];path=Path(g)
    if path.is_absolute() or '..' in path.parts or not g or '\\' in g:raise ValueError('Unsafe rule glob')
    if rule['kind']!='xml-valid' and not rule.get('pattern'):raise ValueError('Missing pattern')
    if not passes(rule,rule['good']) or passes(rule,rule['bad']):raise ValueError('Regression fixtures must pass good and reject bad')
    return rule

def regressions(p):
    f=p/'quality/regressions.json'; rules=json.loads(f.read_text(encoding='utf-8'))['rules']; errors=[];ids=set()
    for r in rules:
        validate(r)
        if r['id'] in ids:raise ValueError('Duplicate rule '+r['id'])
        ids.add(r['id']);files=[x for x in p.glob(r['glob']) if x.is_file() and not x.is_symlink() and x.resolve().is_relative_to(p.resolve()) and 'build' not in x.parts]
        if not files:errors.append(r['id']+': no matching files');continue
        for x in files:
            if not passes(r,x.read_text(encoding='utf-8')):errors.append(r['id']+': '+str(x.relative_to(p)))
    return errors

def main():
    a=argparse.ArgumentParser();a.add_argument('action',choices=['design','regression','all']);a.add_argument('--project',type=Path,default=P);x=a.parse_args();p=x.project.resolve()
    errors=(report(p) if x.action in ('design','all') else [])+(regressions(p) if x.action in ('regression','all') else [])
    if errors:print('\n'.join(errors),file=sys.stderr);return 1
    print('PASS: '+x.action+' static checks (not rendered UI)');return 0
if __name__=='__main__':sys.exit(main())
