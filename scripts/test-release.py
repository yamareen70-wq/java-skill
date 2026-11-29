#!/usr/bin/env python3
import hashlib,importlib.util,json,shutil,subprocess,sys,tempfile,xml.etree.ElementTree as ET
from pathlib import Path
S=Path(__file__).resolve().parents[1]
def run(*args,ok=True,cwd=None):
    q=subprocess.run([sys.executable,*map(str,args)],cwd=cwd,text=True,capture_output=True,timeout=45)
    assert (q.returncode==0)==ok,(args,q.stdout,q.stderr);return q
with tempfile.TemporaryDirectory() as td:
    t=Path(td);p=t/'app';shutil.copytree(S/'starter',p,ignore=shutil.ignore_patterns('__pycache__'));r=p/'tools/requirements.py';run(r,'check');run(r,'complete',ok=False)
    impl=p/'app/src/main/res/values/strings.xml';test=p/'app/src/test/java/Fixture.java';test.parent.mkdir(parents=True,exist_ok=True);test.write_text('package fixture; class Fixture { void test() {} }');ev=lambda f:{'path':f.relative_to(p).as_posix(),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()};row={'id':'REQ-001','description':'Fixture','acceptance':'Fixture','verification':'unit','status':'verified','implementation':[ev(impl)],'tests':[dict(ev(test), **{'class':'fixture.Fixture','method':'test'})]};reg=p/'quality/requirements.json';reg.write_text(json.dumps({'schema':1,'requirements':[row]}));run(r,'complete');old=impl.read_bytes();impl.write_bytes(old+b'\n');run(r,'complete',ok=False);impl.write_bytes(old)
    check=p/'tools/test_evidence.py';spec=importlib.util.spec_from_file_location('test_evidence',check);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    try:m.check(p,'test')
    except RuntimeError:pass
    else:raise AssertionError('Missing test report accepted')
    f=p/'app/build/test-results/testDebugUnitTest/TEST-Fixture.xml';f.parent.mkdir(parents=True);f.write_text('<testsuite><testcase classname="fixture.Fixture" name="test"/></testsuite>');m.check(p,'test');f.write_text('<testsuite><testcase classname="fixture.Fixture" name="test"><skipped/></testcase></testsuite>')
    try:m.check(p,'test')
    except RuntimeError:pass
    else:raise AssertionError('Skipped test accepted')
    h=p/'tools/heal.py';n=impl.relative_to(p).as_posix()
    for i in range(3):
        run(h,'begin','E0001',n);impl.write_bytes(old+b'\n');run(h,'seal','E0001');run(h,'rollback','E0001');assert impl.read_bytes()==old
    run(h,'begin','E0001',n,ok=False);run(h,'begin','E0002','build.gradle',ok=False);run(h,'begin','E0003',n);run(h,'seal','E0003');impl.write_bytes(old+b'\n');run(h,'rollback','E0003',ok=False);impl.write_bytes(old)
    q=t/'legacy';(q/'app').mkdir(parents=True);(q/'app/build.gradle').write_text('preserved');(q/'settings.gradle').write_text('old');migrate=S/'scripts/migrate.py';run(migrate,'plan','--project',q);assert not (q/'tools').exists();run(migrate,'apply','--project',q);assert (q/'app/build.gradle').read_text()=='preserved';run(migrate,'rollback','--project',q);assert not (q/'tools/enforce.py').exists();(q/'AGENTS.md').write_text('custom');run(migrate,'apply','--project',q,ok=False);assert not (q/'tools/enforce.py').exists()
    names=run(S/'scripts/components.py','--list').stdout.splitlines();assert len(names)==24;run(S/'scripts/components.py','--project',p,*names);run(p/'tools/quality.py','all');assert len(list((p/'app/src/main/res/layout').glob('kit_*.xml')))==24
    run(p/'tools/ci-build.py','assemble',ok=False) # missing verified wrapper
    # Verify detached signatures, isolated skill copy; never generate real owner key.
    if shutil.which('openssl'):
        sk=t/'skill';shutil.copytree(S,sk,ignore=shutil.ignore_patterns('__pycache__'));b=t/'bundle.json';sig=t/'bundle.sig';priv=t/'fixture.pem';pub=t/'fixture.pub'
        subprocess.run(['openssl','genpkey','-algorithm','RSA','-pkeyopt','rsa_keygen_bits:2048','-out',str(priv)],check=True,capture_output=True);subprocess.run(['openssl','pkey','-in',str(priv),'-pubout','-out',str(pub)],check=True,capture_output=True)
        run(sk/'scripts/portable.py','export','--project',p,'--bundle',b);subprocess.run(['openssl','dgst','-sha256','-sign',str(priv),'-out',str(sig),str(b)],check=True,capture_output=True);run(sk/'scripts/portable.py','approve','--bundle',b,'--signature',sig,'--public-key',pub);b.write_text(b.read_text()+' ');run(sk/'scripts/portable.py','approve','--bundle',b,'--signature',sig,'--public-key',pub,ok=False)
        print('PASS signed bundle and tamper rejection')
    try:import cryptography
    except ImportError:print('SKIP encrypted backup: cryptography missing')
    else:
        spec=importlib.util.spec_from_file_location('backup',S/'scripts/backup.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b);d={'lessons.json':{},'preferences.json':{}};blob=b.encode(d,'fixture-password');assert b.decode(blob,'fixture-password')==d
        try:b.decode(blob[:-1]+bytes([blob[-1]^1]),'fixture-password')
        except Exception:pass
        else:raise AssertionError('Tampered backup accepted')
        print('PASS authenticated encryption and tamper rejection')
print('PASS requirements/stale evidence, JUnit missing/skipped, bounded repair/rollback/concurrent rejection, migration conflicts, 24 XML snippets, missing-wrapper failure')
