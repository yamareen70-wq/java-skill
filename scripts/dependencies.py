#!/usr/bin/env python3
"""Offline baseline check or explicit read-only query of official Google Maven metadata."""
import argparse, re, json, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
S=Path(__file__).resolve().parents[1];a=argparse.ArgumentParser();a.add_argument('--project',type=Path,default=S/'starter');a.add_argument('--online',action='store_true');x=a.parse_args();p=x.project
app=(p/'app/build.gradle').read_text();root=(p/'build.gradle').read_text();wrapper=(p/'gradle/wrapper/gradle-wrapper.properties').read_text();pins={'material':re.search(r'com.google.android.material:material:([^\'"\s]+)',app)[1],'agp':re.search(r"com.android.application['\"]\s+version\s+['\"]([^'\"]+)",root)[1],'gradle':re.search(r'gradle-([\d.]+)-bin.zip',wrapper)[1],'compileSdk':int(re.search(r'compileSdk\s+(\d+)',app)[1])};print(json.dumps(pins,indent=2));expected={'material':'1.14.0','agp':'8.7.3','gradle':'8.9','compileSdk':35}
if pins!=expected:raise SystemExit('Unreviewed toolchain change; verify AAR metadata and actual build; update baseline only after independent review.')
if x.online:
    url='https://dl.google.com/dl/android/maven2/com/google/android/material/material/maven-metadata.xml'
    with urllib.request.urlopen(url,timeout=15) as r: t=ET.fromstring(r.read(2_000_000))
    versions=[v.text for v in t.findall('.//version')];stable=[v for v in versions if re.fullmatch(r'\d+\.\d+\.\d+',v or '')];print('Latest published stable:',max(stable,key=lambda v:tuple(map(int,v.split('.')))));print('All recent versions:',versions[-10:]);print('Discovery only; no compatibility claim or automatic upgrade.')
