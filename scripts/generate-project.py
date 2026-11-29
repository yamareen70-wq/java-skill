#!/usr/bin/env python3
from pathlib import Path
import argparse, re, shutil
p=argparse.ArgumentParser(); p.add_argument('output',type=Path); p.add_argument('--package',required=True); p.add_argument('--name',default='JavaMaterialApp'); a=p.parse_args()
if not re.fullmatch(r'[a-zA-Z_][a-zA-Z_0-9]*(\.[a-zA-Z_][a-zA-Z_0-9]*)+',a.package): p.error('Invalid package')
if any(x in {'class','package','public','private','static','int','void','import','new','return','default','null','true','false','enum','interface','final','abstract','switch','case','if','else','try','catch','while','for','this','super','extends','implements','boolean','char','byte','short','long','float','double','break','continue','assert','const','goto','synchronized','volatile','transient','native','strictfp','throw','throws','do','finally','instanceof'} for x in a.package.split('.')): p.error('Reserved Java keyword in package')
if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9 _-]*',a.name): p.error('Project name must use letters, digits, spaces, underscore or hyphen')
if a.output.exists(): p.error('Output already exists; refusing overwrite')
source=Path(__file__).resolve().parents[1]/'starter'; shutil.copytree(source,a.output,ignore=shutil.ignore_patterns("__pycache__","*.pyc",".skill-learning","local-captures"))
for f in a.output.rglob('*'):
    if f.is_file() and f.suffix in ('.java','.gradle','.xml'):
        t=f.read_text(encoding='utf-8').replace('skill.template',a.package).replace('JavaMaterialApp',a.name)
        if f.name=='strings.xml' and f.parent.name=='values': t=t.replace('>Appearance</string>','>'+a.name+'</string>')
        f.write_text(t,encoding='utf-8')
profile=a.output/'quality/test-quality.json'
profile.write_text(profile.read_text(encoding='utf-8').replace('skill.template',a.package),encoding='utf-8')
for source_set in ('main','test','androidTest'):
    base=a.output/'app/src'/source_set/'java'; old=base/'skill/template'; dest=base.joinpath(*a.package.split('.'))
    if old.exists() and old!=dest:
        temp=base/'_relocation_tmp'; old.rename(temp)
        if (base/'skill').exists() and not any((base/'skill').iterdir()): (base/'skill').rmdir()
        dest.parent.mkdir(parents=True,exist_ok=True); temp.rename(dest)
print(a.output.resolve())
