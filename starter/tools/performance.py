"""Read-only adb measurements for a selected, already installed application. No device setting changes."""
import argparse,json,subprocess,re
from pathlib import Path
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--serial',required=True);a.add_argument('--package',required=True);a.add_argument('--output',type=Path,required=True);x=a.parse_args()
    if not re.fullmatch(r'[A-Za-z_][\w]*(?:\.[A-Za-z_][\w]*)+',x.package):a.error('Invalid Android package')
    data={}
    for service,extra in [('meminfo',[]),('gfxinfo',['framestats'])]:
        q=subprocess.run(['adb','-s',x.serial,'shell','dumpsys',service,x.package,*extra],text=True,capture_output=True,timeout=30,check=True)
        if not q.stdout.strip() or 'No process found' in q.stdout:raise RuntimeError('App must be running for '+service)
        data[service]=q.stdout
    x.output.parent.mkdir(parents=True,exist_ok=True)
    with x.output.open('x',encoding='utf-8') as f:json.dump(data,f,indent=2)
    print('Captured raw device metrics; controlled baseline/repeated runs needed before claims about improvements.')
