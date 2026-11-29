#!/usr/bin/env python3
"""Download the immutable Gradle 8.9 wrapper JAR, accepting only the official checksum."""
import argparse,hashlib,os,tempfile,urllib.request
from pathlib import Path
from toolchain import JAR,command
URL='https://raw.githubusercontent.com/gradle/gradle/v8.9.0/gradle/wrapper/gradle-wrapper.jar'
P=Path(__file__).resolve().parents[1]
def install(p,source=None):
    target=p/'gradle/wrapper/gradle-wrapper.jar'
    if target.is_symlink() or not target.resolve().is_relative_to(p.resolve()):raise RuntimeError('Unsafe wrapper destination')
    if target.exists():command(p);return
    if source is None:
        with urllib.request.urlopen(URL,timeout=30) as response:data=response.read(1024*1024+1)
    else:data=source.read_bytes()
    if hashlib.sha256(data).hexdigest()!=JAR:raise RuntimeError('Wrapper checksum mismatch; no file installed')
    target.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=target.parent,delete=False) as out:out.write(data);tmp=Path(out.name)
    try:os.replace(tmp,target);command(p)
    finally:tmp.unlink(missing_ok=True)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--project',type=Path,default=P);a.add_argument('--source',type=Path);x=a.parse_args();install(x.project.resolve(),x.source);print('Verified wrapper JAR installed or already present')
