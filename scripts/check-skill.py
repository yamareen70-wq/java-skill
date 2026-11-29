#!/usr/bin/env python3
from pathlib import Path
import xml.etree.ElementTree as ET, re, tempfile, subprocess, sys
r=Path(__file__).resolve().parents[1]; s=r/'starter'; res=s/'app/src/main/res'
for f in s.rglob('*.xml'): ET.parse(f)
strings=lambda p:{x.attrib['name'] for x in ET.parse(p).getroot()}
assert strings(res/'values/strings.xml')==strings(res/'values-ar/strings.xml')
colors=ET.parse(res/'values/colors.xml').getroot(); assert len([x for x in colors if x.attrib['name'].startswith('palette_') and x.attrib['name'].endswith('_accent')])==12
styles=strings(res/'values/styles.xml'); assert len([x for x in styles if x.startswith("Widget.App.Button.")])==25; assert len(styles)==45
for node in ET.parse(res/'values/styles.xml').getroot():
    if node.get('name').startswith(('Widget.App.Button.','Widget.App.IconButton.')):
        assert node.get('parent').startswith('Widget.Material3Expressive.')
        assert node.find("item[@name='materialSizeOverlay']").text.startswith('@style/SizeOverlay.Material3Expressive.Button.')
assert 'Theme.Material3Expressive.DayNight.NoActionBar' in (res/'values/themes.xml').read_text()
assert 'gradle-8.9-bin.zip' in (s/'gradle/wrapper/gradle-wrapper.properties').read_text()
assert "8.7.3" in (s/'build.gradle').read_text()
assert 'material:1.14.0' in (s/'app/build.gradle').read_text()
for f in (res/'layout').glob('*.xml'):
    t=f.read_text(); assert not re.search(r'"#[0-9a-fA-F]{6,8}"',t); assert not re.search(r'"[1-9][0-9]*(dp|sp)"',t)
    for value in re.findall(r'android:text="([^"]+)"',t): assert value.startswith('@string/'), (f,value)
for path in re.findall(r'`(references/[^`]+)`',(r/'SKILL.md').read_text()): assert (r/path).is_file(),path
subprocess.run([sys.executable,str(r/'scripts/check-ci-sdk.py')],check=True)
subprocess.run([sys.executable,str(r/'scripts/test-resource-api.py')],check=True)
subprocess.run([sys.executable,str(r/'scripts/check-ci-emulator.py')],check=True)
subprocess.run([sys.executable,str(r/'scripts/check-backup-policy.py')],check=True)
with tempfile.TemporaryDirectory() as td:
    out=Path(td)/'demo'; subprocess.run([sys.executable,str(r/'scripts/generate-project.py'),str(out),'--package','com.example.relocated','--name','Example'],check=True)
    assert (out/'app/src/main/java/com/example/relocated/MainActivity.java').is_file()
    assert "namespace 'com.example.relocated'" in (out/'app/build.gradle').read_text()
    assert not (out/'app/src/main/java/skill/template').exists()
    assert (out/'AGENTS.md').is_file() and '/.skill-learning/' in (out/'.gitignore').read_text()
    assert not any('skill.template' in f.read_text() for f in out.rglob('*.java'))
assert (r/'learning/preferences.json').is_file() and (r/'learning/lessons.json').is_file()
subprocess.run([sys.executable,str(r/'scripts/test-learning.py')],check=True)
print('PASS: XML parsing, translation keys, palette count, 45 component styles, layout token policy, project relocation. Android build not performed by this check.')
subprocess.run([sys.executable,str(r/'scripts/test-enforcement.py')],check=True)

subprocess.run([sys.executable,str(r/"scripts/test-intelligence.py")],check=True)

subprocess.run([sys.executable,str(r/"scripts/test-release.py")],check=True)

subprocess.run([sys.executable,str(r/"scripts/test-autonomous.py")],check=True)

subprocess.run([sys.executable,str(r/"scripts/test-quality-api.py")],check=True)

subprocess.run([sys.executable,str(r/'scripts/test-learning-closure.py')],check=True)
