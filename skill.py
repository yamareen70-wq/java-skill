#!/usr/bin/env python3
"""Single entry point for the Java/XML skill. Delegates to existing checked tools."""
import argparse,subprocess,sys,json,os,shutil
from pathlib import Path
S=Path(__file__).resolve().parent
SCRIPT={'create':'generate-project.py','install':'install.py','migrate':'migrate.py','learn':'learn.py','memory':'project_memory.py','backup':'backup.py','context':'context.py','metrics':'metrics.py','components':'components.py','dependencies':'dependencies.py','wrapper':'wrapper.py','knowledge':'knowledge.py','portable':'portable.py'}
PROJECT={'verify':('enforce.py',['verify']),'finalize':('enforce.py',['finalize']),'audit':('quality.py',['all']),'release':('release.py',['inspect']),'api':('api_index.py',[]),'performance':('performance.py',[]),'test-quality':('test_quality.py',[]),'design-audit':('design_audit.py',[]),'requirements':('requirements.py',[]),'coverage':('enforce.py',['run','coverage']),'mutation':('enforce.py',['run','mutation'])}
def run(path,argv,cwd=None):return subprocess.call([sys.executable,str(path),*argv],cwd=cwd)
def main():
    a=argparse.ArgumentParser(description=__doc__,epilog='Examples: skill.py create MyApp --package com.example.app; skill.py finalize --project MyApp');a.add_argument('action',choices=sorted(set(SCRIPT)|set(PROJECT)|{'doctor','test','preferences','restore','update'}));a.add_argument('args',nargs=argparse.REMAINDER);x=a.parse_args();args=x.args
    if x.action=='doctor':
        tools={n:shutil.which(n) for n in ('java','git','adb','sdkmanager','openssl')};sdk=os.getenv('ANDROID_HOME') or os.getenv('ANDROID_SDK_ROOT');print(json.dumps({'python':sys.version.split()[0],'tools':tools,'sdk':sdk,'platform35':bool(sdk and (Path(sdk)/'platforms/android-35/android.jar').is_file()),'note':'Presence is not a successful Android build'},indent=2));return
    if x.action=='test':return run(S/'scripts/check-skill.py',args)
    if x.action=='restore':return run(S/'scripts/backup.py',['restore',*args])
    if x.action=='update':
        print('No automatic overwrite. Verify a separately obtained skill revision, run its tests, then owner approves migration and rebind. Use migrate plan for existing projects.');return 2
    if x.action=='preferences':
        p=argparse.ArgumentParser();p.add_argument('--project',type=Path,required=True);p.add_argument('operation',choices=['show','prefer']);p.add_argument('options',nargs=argparse.REMAINDER);v=p.parse_args(args);return run(S/'scripts/learn.py',['--project',str(v.project),v.operation,*v.options])
    if x.action in SCRIPT:return run(S/'scripts'/SCRIPT[x.action],args)
    p=argparse.ArgumentParser();p.add_argument('--project',type=Path,default=Path.cwd());v,rest=p.parse_known_args(args);root=v.project.resolve();file,default=PROJECT[x.action];path=root/'tools'/file
    if not path.is_file():p.error('Project tool not installed: '+str(path))
    return run(path,default+rest,root)
if __name__=='__main__':sys.exit(main())
