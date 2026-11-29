#!/usr/bin/env python3
"""Offline adversarial tests for V3 logic; synthetic reports/archives are not Android evidence."""
import sys,tempfile,json,hashlib,subprocess,shutil,zipfile,io,time,os,importlib.util
from pathlib import Path
S=Path(__file__).resolve().parents[1];sys.path.insert(0,str(S/'starter/tools'));sys.path.insert(0,str(S/'scripts'))
from test_evidence import clear,check
from api_index import audit,index
from anti_regression import compare
from design_audit import audit as design
from test_quality import coverage,mutation
from project_memory import connect,record,ident
from release import inspect
from bootstrap_wrapper import install
from review import check as review

def fails(fn):
    try:fn()
    except (RuntimeError,ValueError,OSError):return
    raise AssertionError('Invalid fixture accepted')

def write(p,s):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s);return p

def git(p,*args):return subprocess.run(['git',*args],cwd=p,check=True,capture_output=True,text=True).stdout.strip()
with tempfile.TemporaryDirectory() as td:
    t=Path(td);p=t/'app';shutil.copytree(S/'starter',p,ignore=shutil.ignore_patterns('__pycache__'));tf=write(p/'app/src/test/java/com/example/FooTest.java','package com.example; public class FooTest { public void rejectsBad() {} }');impl=p/'app/src/main/res/values/strings.xml';ev=lambda f:{'path':f.relative_to(p).as_posix(),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
    registry=p/'quality/requirements.json';row={'id':'REQ-001','description':'fixture','acceptance':'reject bad input','verification':'unit','status':'verified','implementation':[ev(impl)],'tests':[dict(ev(tf), **{'class':'com.example.FooTest','method':'rejectsBad'})]};registry.write_text(json.dumps({'schema':1,'requirements':[row]}));f=p/'app/build/test-results/testDebugUnitTest/TEST-fixture.xml';good='<testsuite><testcase classname="com.example.FooTest" name="rejectsBad"/></testsuite>'
    write(f,good);start=clear(p,'test');assert not f.exists();fails(lambda:check(p,'test',start));write(f,good.replace('com.example','wrong.package'));fails(lambda:check(p,'test',start));write(f,good.replace('rejectsBad','other'));fails(lambda:check(p,'test',start));write(f,good);os.utime(f,ns=(1,1));fails(lambda:check(p,'test',start));write(f,good);r=check(p,'test',start);write(f,good+'\n');assert r!=check(p,'test',start);write(f,good.replace('/>','><skipped/></testcase>'));fails(lambda:check(p,'test',start))
    git(p,'init');git(p,'config','user.email','test@example.invalid');git(p,'config','user.name','Fixture');git(p,'add','.');git(p,'commit','-m','baseline');base=git(p,'rev-parse','HEAD');assert not compare(p,base);tf.write_text(tf.read_text()+'\n');assert compare(p,base);tf.write_text('package com.example; public class FooTest { public void rejectsBad() {} }');assert not compare(p,base);registry.write_text(json.dumps({'schema':1,'requirements':[]}));assert compare(p,base);registry.write_text(json.dumps({'schema':1,'requirements':[row]}))
    profile=p/'quality/test-quality.json';prior=profile.read_text();cfg=json.loads(prior);cfg['mutation']['minimum']=0.1;profile.write_text(json.dumps(cfg));assert any('Lowered quality threshold' in v for v in compare(p,base));profile.write_text(prior)
    aar=t/'fixture.aar';j=io.BytesIO()
    src=write(t/'Test.java','package com.example; public class Test { public int value() { return 1; } }')
    subprocess.run(['javac','--release','8','-d',str(t),str(src)],check=True)
    with zipfile.ZipFile(j,'w') as z:z.write(t/'com/example/Test.class','com/example/Test.class')
    with zipfile.ZipFile(aar,'w') as z:z.writestr('META-INF/com/android/build/gradle/aar-metadata.properties','minCompileSdk=35\nminAndroidGradlePluginVersion=8.7.3');z.writestr('R.txt','int attr materialSizeOverlay 0x7f00');z.writestr('classes.jar',j.getvalue())
    d=audit([aar])[0];assert 'com.example.Test' in d['classes'] and 'attr/materialSizeOverlay' in d['symbols'];fails(lambda:audit([aar],compile_sdk=34));fails(lambda:audit([aar],agp='8.6.0'))
    assert design(p)['opaque_pairs_checked']==144 and not design(p)['findings'];report=p/'app/src/main/res/values/color_roles.xml';raw=report.read_text();report.write_text(raw.replace('#FF4A76BF','#FF000000',1));assert design(p)['findings'];report.write_text(raw)
    db=connect(t/'project.db');a=ident(p);q=t/'other';q.mkdir();b=ident(q);assert a!=b;record(db,a,'decisions','id','first');record(db,a,'decisions','id','second');assert db.execute('select count(*) from memory where project=?',(a,)).fetchone()[0]==2;assert db.execute('select count(*) from memory where project=?',(b,)).fetchone()[0]==0;fails(lambda:record(db,a,'decisions','id','password=notallowed'))
    c=write(t/'cov.xml','<report><counter type="LINE" missed="2" covered="8"/></report>');assert coverage(c)==.8;m=write(t/'mut.xml','<mutations><mutation status="KILLED"/><mutation status="SURVIVED"/></mutations>');assert mutation(m)==.5
    fake=write(t/'wrapper.jar','fake');fails(lambda:install(p,fake));assert not (p/'gradle/wrapper/gradle-wrapper.jar').exists()
    fails(lambda:inspect(p))
    for suffix,folder,manifest in [('apk','apk/release','AndroidManifest.xml'),('aab','bundle/release','base/manifest/AndroidManifest.xml')]:
        out=p/'app/build/outputs'/folder/('app.'+suffix);out.parent.mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(out,'w') as z:z.writestr(manifest,'fixture')
    assert len(inspect(p))==2
    d=json.loads((p/'quality/review-template.json').read_text());
    for v in d.values():v.update(status='pass',evidence='fixture',artifacts=[ev(impl)])
    assert not review(d,p);impl.write_text(impl.read_text()+'\n');assert review(d,p)
print('PASS: exact JUnit identity, stale/missing/skipped/tampered evidence, Git regression baseline, AAR metadata, role contrast, scoped project memory, coverage/mutation parsing, bad wrapper rejection, release archives and review artifacts (fixtures only)')
