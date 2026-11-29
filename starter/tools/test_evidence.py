"""Exact JUnit identities, fresh runs, and report integrity. Local receipts are not attestation."""
import xml.etree.ElementTree as ET,json,hashlib,re,shutil,time
from pathlib import Path

def base(p,gate):
    return p/('app/build/test-results/testDebugUnitTest' if gate=='test' else 'app/build/outputs/androidTest-results/connected')
def clear(p,gate):
    path=base(p,gate)
    if not path.resolve().is_relative_to(p.resolve()) or path.is_symlink():raise RuntimeError('Unsafe report path')
    if path.exists():shutil.rmtree(path)
    return time.time_ns()
def identity(p,item):
    f=p/item['path']; text=f.read_text(encoding='utf-8'); m=re.search(r'(?m)^\s*package\s+([\w.]+)\s*;',text)
    expected=(m.group(1)+'.' if m else '')+f.stem
    cls=item.get('class'); method=item.get('method')
    if cls!=expected or not isinstance(method,str) or not re.fullmatch(r'[A-Za-z_$][\w$]*',method):raise ValueError('Exact class and method required: '+item['path'])
    if not re.search(r'\b'+re.escape(method)+r'\s*\(',text):raise ValueError('Declared method not found: '+method)
    return cls,method
def check(p,gate,started_ns=None):
    mode='unit' if gate=='test' else 'device'; tests=set()
    for r in json.loads((p/'quality/requirements.json').read_text())['requirements']:
        if r['verification']!=mode:continue
        marker='/src/test/' if mode=='unit' else '/src/androidTest/'
        tests.update(identity(p,t) for t in r['tests'] if marker in t['path'])
    found=set();failed=set();skipped=set(); hashes={}
    for f in sorted(base(p,gate).rglob('TEST-*.xml')):
        if f.is_symlink() or not f.resolve().is_relative_to(p.resolve()):raise RuntimeError('Unsafe report file')
        if started_ns is not None and f.stat().st_mtime_ns<started_ns:raise RuntimeError('Stale test report '+str(f))
        blob=f.read_bytes();hashes[f.relative_to(p).as_posix()]=hashlib.sha256(blob).hexdigest()
        for n in ET.fromstring(blob).iter('testcase'):
            key=(n.get('classname'),n.get('name'))
            if n.find('failure') is not None or n.find('error') is not None:failed.add(key)
            elif n.find('skipped') is not None:skipped.add(key)
            else:found.add(key)
    if failed or skipped or tests-found or not found:raise RuntimeError('JUnit missing/failing/skipped: '+str(sorted((tests-found)|failed|skipped,key=str)))
    return hashes
