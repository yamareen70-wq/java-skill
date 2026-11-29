"""Inspect fresh build artifacts and draft a changelog; no publishing or secret access."""
import argparse,json,hashlib,re,subprocess,zipfile
from pathlib import Path
P=Path(__file__).resolve().parents[1]
def inspect(p):
    out=[]
    for kind,folder in [('apk','apk/release'),('aab','bundle/release')]:
        files=list((p/'app/build/outputs'/folder).glob('*.'+kind))
        if not files:raise RuntimeError('Missing release '+kind)
        for f in sorted(files):
            with zipfile.ZipFile(f) as z:
                required='AndroidManifest.xml' if kind=='apk' else 'base/manifest/AndroidManifest.xml'
                if required not in z.namelist() or z.testzip() is not None:raise RuntimeError('Invalid archive '+str(f))
            out.append({'file':f.relative_to(p).as_posix(),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'signing':'not verified'})
    return out
def main():
    a=argparse.ArgumentParser();a.add_argument('action',choices=['inspect','changelog','version','signing']);a.add_argument('--base');a.add_argument('--apksigner',type=Path);a.add_argument('--jarsigner',type=Path);a.add_argument('--project',type=Path,default=P);x=a.parse_args();p=x.project.resolve()
    if x.action=='inspect':print(json.dumps(inspect(p),indent=2));return
    if x.action=='signing':
        if not x.apksigner or not x.jarsigner:a.error('Specify trusted --apksigner and --jarsigner executables')
        for artifact in inspect(p):
            path=p/artifact['file'];cmd=[str(x.apksigner.resolve()),'verify','--verbose','--print-certs',str(path)] if path.suffix=='.apk' else [str(x.jarsigner.resolve()),'-verify','-strict','-verbose','-certs',str(path)]
            subprocess.run(cmd,check=True)
        print('Signature checks completed. Compare certificate fingerprint to owner-approved key separately.');return
    if x.action=='version':
        s=(p/'app/build.gradle').read_text();m=re.search(r"versionName\s+['\"](\d+\.\d+\.\d+)['\"]",s);c=re.search(r'versionCode\s+(\d+)',s)
        if not m or not c:raise RuntimeError('Explicit SemVer and versionCode required')
        print(json.dumps({'version':m[1],'versionCode':int(c[1])}));return
    if not x.base or not re.fullmatch(r'[0-9a-f]{7,40}',x.base):a.error('--base commit SHA required')
    print(subprocess.run(['git','log','--format=%h %s',x.base+'..HEAD'],cwd=p,check=True,capture_output=True,text=True).stdout)
if __name__=='__main__':main()
