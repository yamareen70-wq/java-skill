#!/usr/bin/env python3
"""Compile real Java declarations and exercise report gates with isolated XML fixtures."""
import sys,tempfile,subprocess,zipfile,json,os
from pathlib import Path
S=Path(__file__).resolve().parents[1];sys.path.insert(0,str(S/'starter/tools'))
from api_index import index,lookup,audit
from classfile import method_descriptor
from test_quality import check,clear,profile,path

def rejects(fn):
    try:fn()
    except (ValueError,OSError,RuntimeError):return
    raise AssertionError('Invalid fixture accepted')
with tempfile.TemporaryDirectory() as d:
    p=Path(d);src=p/'Demo.java';src.write_text('''package demo;
import java.io.IOException;
import java.util.List;
interface Contract { int count(); }
class Parent { protected long value(int x) { return x; } }
public class Demo<T> extends Parent implements Contract {
    private Demo(int x) {} public Demo() {} public static void main(String[] a) {}
    public int count() { return 1; }
    public int calc(int x) { return x; }
    public String calc(String[] x, int[][] y) { return x[0]; }
    public <U extends Number> List<U> generic(U x) throws IOException { return null; }
    public void join(String... a) {} private boolean hidden() { return true; }
    static { System.setProperty("fixture", "not executed"); }
}
''')
    subprocess.run(['javac','--release','8','-parameters','-d',str(p/'out'),str(src)],check=True)
    jar=p/'lib.jar'
    with zipfile.ZipFile(jar,'w') as z:
        for f in (p/'out').rglob('*.class'):z.write(f,f.relative_to(p/'out').as_posix())
    data=index(jar);assert data['schema']==2
    assert lookup([data],'calc','demo.Demo')['total']==2
    m=lookup([data],'calc','demo.Demo','([Ljava/lang/String;[[I)Ljava/lang/String;')['matches'][0];assert m['parameter_types']==['java.lang.String[]','int[][]'] and m['return_type']=='java.lang.String' and m['parameter_names']==['x','y']
    m=lookup([data],'generic','demo.Demo')['matches'][0];assert m['generic_signature'].startswith('<U:') and m['exceptions']==['java.io.IOException'];assert m['descriptor']=='(Ljava/lang/Number;)Ljava/util/List;'
    assert 'varargs' in lookup([data],'join','demo.Demo')['matches'][0]['modifiers']
    assert lookup([data],'hidden','demo.Demo')['total']==0 and lookup([data],'hidden','demo.Demo',visibility='all')['total']==1
    assert lookup([data],'<init>','demo.Demo',visibility='all')['total']==2
    assert lookup([data],'<clinit>','demo.Demo',visibility='all')['total']==1
    r=lookup([data],'value','demo.Demo',inherited=True);assert r['matches'][0]['inherited_from']=='demo.Parent' and 'java.lang.Object' in r['missing_ancestors']
    assert lookup([data],'count','demo.Demo',inherited=True)['total']==2
    aar=p/'demo.aar'
    with zipfile.ZipFile(aar,'w') as z:z.write(jar,'classes.jar');z.writestr('R.txt','int attr demo 0x7f0');z.writestr('META-INF/com/android/build/gradle/aar-metadata.properties','minCompileSdk=35')
    assert audit([aar])[0]['declarations'][0]['origin']=='classes.jar';assert 'attr/demo' in index(aar)['symbols'];rejects(lambda:audit([aar],34))
    broken=p/'bad.jar'
    with zipfile.ZipFile(broken,'w') as z:z.writestr('demo/Demo.class',b'bad')
    rejects(lambda:index(broken));rejects(lambda:method_descriptor('(V)V'));rejects(lambda:method_descriptor('([V)V'));rejects(lambda:lookup([{'classes':[]}],'Demo'))
    output=p/'index.json';tool=S/'starter/tools/api_index.py'
    subprocess.run([sys.executable,str(tool),'index',str(aar),'--output',str(output)],check=True)
    answer=json.loads(subprocess.check_output([sys.executable,str(tool),'methods','--output',str(output),'--owner','demo.Demo','--query','calc']));assert answer['total']==2
    q=p/'quality/test-quality.json';q.parent.mkdir();cfg={'schema':1,'coverage':{'minimum':.8},'mutation':{'minimum':.6,'target_classes':['demo.Demo'],'target_tests':['demo.DemoTest']}};q.write_text(json.dumps(cfg));assert profile(p)==cfg
    def write(kind,xml):
        f=path(p,kind);f.parent.mkdir(parents=True,exist_ok=True);f.write_text(xml);return f
    # Synthetic positive fixtures use an explicit timestamp newer than the gate start.
    # Filesystem clock granularity can otherwise make an immediate write appear stale.
    # Keep the deliberately stale negative fixture and production freshness gate unchanged.
    cov='<report><counter type="LINE" missed="2" covered="8"/></report>';start=clear(p,'coverage');rejects(lambda:check(p,'coverage',start));f=write('coverage',cov);os.utime(f,ns=(start+1000000000,start+1000000000));r=check(p,'coverage',start);assert r['score']==.8
    f.write_text(cov+'\n');assert check(p,'coverage')['sha256']!=r['sha256'];os.utime(f,ns=(1,1));rejects(lambda:check(p,'coverage',start));write('coverage',cov.replace('covered="8"','covered="1"'));rejects(lambda:check(p,'coverage'))
    def mut(status,cls='demo.Demo'):return '<mutation status="'+status+'"><mutatedClass>'+cls+'</mutatedClass></mutation>'
    def report(*rows):return '<mutations>'+''.join(rows)+'</mutations>'
    start=clear(p,'mutation');f=write('mutation',report(mut('KILLED'),mut('KILLED'),mut('SURVIVED')));os.utime(f,ns=(start+1000000000,start+1000000000));assert check(p,'mutation',start)['score']==2/3
    for rows in [(),(mut('SURVIVED'),),(mut('KILLED','wrong.Demo'),),(mut('KILLED'),mut('TIMED_OUT'))]:
        write('mutation',report(*rows));rejects(lambda:check(p,'mutation'))
    cfg['coverage']['minimum']=-1;q.write_text(json.dumps(cfg));rejects(lambda:profile(p))
print('PASS: real javac class declarations, overloads, arrays, generics, exceptions, constructors, visibility, inheritance candidates, AAR/CLI; fresh report, scope, threshold, error and tamper fixtures. No Gradle report generation tested.')
