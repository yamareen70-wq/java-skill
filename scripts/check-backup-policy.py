#!/usr/bin/env python3
"""Verify the starter's opt-out backup policy without imposing it on generated apps."""
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1] / 'starter/app/src/main'
A = '{http://schemas.android.com/apk/res/android}'
DOMAINS = {'root', 'file', 'database', 'sharedpref', 'external', 'device_root',
           'device_file', 'device_database', 'device_sharedpref'}

def check(manifest, legacy, modern):
    app = ET.fromstring(manifest).find('application')
    if app is None or app.get(A+'allowBackup') != 'false':
        raise ValueError('Starter must retain explicit backup opt-out')
    if app.get(A+'fullBackupContent') != '@xml/backup_rules_legacy' or app.get(A+'dataExtractionRules') != '@xml/backup_rules':
        raise ValueError('Both API 23–30 and API 31+ backup configurations required')
    def exclusions(node):
        if node is None or any(x.tag != 'exclude' or x.get('path') != '.' for x in node):
            raise ValueError('Expected root exclusion for every domain')
        if {x.get('domain') for x in node} != DOMAINS or len(node) != len(DOMAINS):
            raise ValueError('Incomplete or duplicate domain exclusions')
    a = ET.fromstring(legacy)
    b = ET.fromstring(modern)
    if a.tag != 'full-backup-content' or b.tag != 'data-extraction-rules':
        raise ValueError('Wrong backup resource format')
    exclusions(a)
    exclusions(b.find('cloud-backup'))
    exclusions(b.find('device-transfer'))

manifest = (ROOT/'AndroidManifest.xml').read_text(encoding='utf-8')
legacy = (ROOT/'res/xml/backup_rules_legacy.xml').read_text(encoding='utf-8')
modern = (ROOT/'res/xml/backup_rules.xml').read_text(encoding='utf-8')
check(manifest, legacy, modern)
fixtures = [
    (manifest.replace(' android:fullBackupContent="@xml/backup_rules_legacy"', ''), legacy, modern),
    (manifest.replace('android:allowBackup="false"', 'android:allowBackup="true"'), legacy, modern),
    (manifest, legacy.replace('<exclude domain="root" path="."/>', ''), modern),
    (manifest, legacy, modern.replace('<exclude domain="root" path="."/>', '', 1)),
]
for fixture in fixtures:
    try:
        check(*fixture)
    except ValueError:
        continue
    raise AssertionError('Invalid backup policy accepted')
print('PASS CI-004: starter backup policy and negative fixtures (not device backup/restore).')
