#!/usr/bin/env python3
"""Verify Gradle 8.9 wrapper; bootstrap requires a trusted local Gradle installation."""
import argparse, hashlib, subprocess, shutil, os
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--project',type=Path,required=True);p.add_argument('--bootstrap',action='store_true');p.add_argument('--download',action='store_true');a=p.parse_args();root=a.project.resolve();jar=root/'gradle/wrapper/gradle-wrapper.jar';prop=root/'gradle/wrapper/gradle-wrapper.properties';JAR='498495120a03b9a6ab5d155f5de3c8f0d986a449153702fb80fc80e134484f17';DIST='d725d707bfabd4dfdc958c624003b3c80accc03f7037b5122c4b1d0ef15cecab'
if a.download:
    subprocess.run([__import__('sys').executable,str(root/'tools/bootstrap_wrapper.py'),'--project',str(root)],check=True)
if a.bootstrap:
    # Generate in isolated empty build to avoid executing the target project's build scripts.
    import tempfile
    g=shutil.which('gradle');
    if not g: p.error('Trusted Gradle is not installed')
    with tempfile.TemporaryDirectory() as t:
        q=Path(t);(q/'settings.gradle').write_text("rootProject.name='wrapper-bootstrap'\n")
        cmd=[g] if os.name!='nt' else [os.environ.get('COMSPEC','cmd.exe'),'/d','/c',g]
        for _ in range(2):subprocess.run(cmd+['wrapper','--gradle-version','8.9','--gradle-distribution-sha256-sum',DIST],cwd=q,check=True)
        generated=q/'gradle/wrapper/gradle-wrapper.jar'
        if hashlib.sha256(generated.read_bytes()).hexdigest()!=JAR:p.error('Wrapper JAR does not match official 8.9 hash; use trusted Gradle 8.9 for bootstrap')
        for n in ('gradlew','gradlew.bat','gradle/wrapper/gradle-wrapper.jar','gradle/wrapper/gradle-wrapper.properties'):
            dest=root/n;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(q/n,dest)
if not jar.is_file() or not (root/'gradlew').is_file() or not (root/'gradlew.bat').is_file():p.error('Wrapper incomplete; bootstrap with trusted Gradle 8.9')
if hashlib.sha256(jar.read_bytes()).hexdigest()!=JAR or ('distributionSha256Sum='+DIST) not in prop.read_text():p.error('Wrapper checksum mismatch')
print('PASS: Gradle 8.9 wrapper JAR and distribution hash pin; review scripts separately.')
