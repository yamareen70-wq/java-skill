"""Run only the checksum-verified Gradle 8.9 wrapper JAR; no PATH Gradle fallback."""
from pathlib import Path
import os,hashlib,shutil,subprocess,re
JAR='498495120a03b9a6ab5d155f5de3c8f0d986a449153702fb80fc80e134484f17'
DIST='d725d707bfabd4dfdc958c624003b3c80accc03f7037b5122c4b1d0ef15cecab'
def command(p):
    jar=p/'gradle/wrapper/gradle-wrapper.jar'; prop=jar.with_suffix('.properties')
    if not jar.is_file() or jar.is_symlink() or hashlib.sha256(jar.read_bytes()).hexdigest()!=JAR:raise RuntimeError('Missing/unverified wrapper JAR; bootstrap using trusted Gradle 8.9')
    pairs={}
    for line in prop.read_text().splitlines():
        if not line.strip() or line.startswith('#'):continue
        k,sep,v=line.partition('=')
        if not sep or k in pairs:raise RuntimeError('Ambiguous wrapper properties')
        pairs[k]=v
    expected={'distributionBase':'GRADLE_USER_HOME','distributionPath':'wrapper/dists','distributionUrl':r'https\://services.gradle.org/distributions/gradle-8.9-bin.zip','zipStoreBase':'GRADLE_USER_HOME','zipStorePath':'wrapper/dists','distributionSha256Sum':DIST}
    if any(pairs.get(k)!=v for k,v in expected.items()) or set(pairs)-set(expected)-{'networkTimeout','validateDistributionUrl'}:raise RuntimeError('Wrapper properties differ from reviewed 8.9 baseline')
    java=str(Path(os.environ['JAVA_HOME'])/'bin'/('java.exe' if os.name=='nt' else 'java')) if os.environ.get('JAVA_HOME') else shutil.which('java')
    if not java or not Path(java).is_file():raise RuntimeError('JDK 17 required')
    version=subprocess.run([java,'-version'],capture_output=True,text=True,check=True,timeout=10)
    if not re.search(r'version\s+"17(?:[."-])',version.stderr+version.stdout):raise RuntimeError('Pinned toolchain requires JDK 17; set JAVA_HOME')
    return [java,'-Dorg.gradle.appname=gradlew','-classpath',str(jar),'org.gradle.wrapper.GradleWrapperMain','--no-daemon']
