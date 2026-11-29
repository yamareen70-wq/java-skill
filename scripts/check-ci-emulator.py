#!/usr/bin/env python3
"""CI-003: prevent unsupported software-emulation fallback."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ('.github/workflows/skill-smoke.yml',
             'starter/.github/workflows/learning-gate.yml')

def check(source):
    steps = re.split(r'(?m)^      - ', source)[1:]
    ready = False
    found = False
    for step in steps:
        if step.startswith('name: Enable and verify KVM acceleration\n'):
            for token in ('[ ! -c /dev/kvm ]', 'sudo udevadm control --reload-rules',
                          'sudo udevadm trigger --name-match=kvm',
                          'test -r /dev/kvm && test -w /dev/kvm',
                          "sdkmanager 'emulator'", 'emulator" -accel-check'):
                if token not in step:
                    raise ValueError('Missing acceleration prerequisite: '+token)
            ready = True
        if re.search(r'reactivecircus/android-emulator-runner@[0-9a-f]{40}', step):
            if not ready:
                raise ValueError('Emulator must follow KVM verification')
            if not re.search(r"(?m)^\s+disable-linux-hw-accel:\s*['\"]?false['\"]?\s*$", step):
                raise ValueError('Hardware acceleration must be required')
            if '-accel off' in step or 'continue-on-error:' in step:
                raise ValueError('Do not bypass emulator execution or acceleration')
            found = True
    if not ready or not found:
        raise ValueError('Missing KVM verification or pinned emulator step')

for path in WORKFLOWS:
    source = (ROOT / path).read_text(encoding='utf-8')
    check(source)
    setup = re.search(r'(?ms)^      - name: Enable and verify KVM acceleration\n.*?(?=^      - )', source)
    if not setup:
        raise AssertionError('Missing KVM setup fixture')
    removed = source[:setup.start()] + source[setup.end():]
    for bad in (removed, removed+'\n'+setup.group(),
                source.replace("disable-linux-hw-accel: 'false'", "disable-linux-hw-accel: 'auto'"),
                source.replace('emulator" -accel-check', 'emulator" -version')):
        try:
            check(bad)
        except ValueError:
            continue
        raise AssertionError('Invalid emulator workflow accepted: '+path)
print('PASS CI-003: KVM prerequisites and negative fixtures (not emulator boot).')
