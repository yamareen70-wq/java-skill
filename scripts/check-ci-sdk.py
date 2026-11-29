#!/usr/bin/env python3
"""CI-001: prevent invoking sdkmanager before explicit SDK provisioning."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ('.github/workflows/skill-smoke.yml',
             'starter/.github/workflows/learning-gate.yml')

def check(source):
    # Workflows use ordinary step mappings. Strip comments and split on steps
    # so a mention in documentation or an action name is not enough.
    steps = re.split(r'(?m)^      - ', source)
    ready = False
    installed = False
    for step in steps[1:]:
        if re.search(r'(?m)^[ \t]*(?:uses:|\s*uses:)\s*android-actions/setup-android@[0-9a-f]{40}(?:\s|$)', step):
            if not re.search(r"(?m)^\s+accept-android-sdk-licenses:\s*['\"]?true['\"]?\s*$", step):
                raise ValueError('SDK licenses must be accepted explicitly')
            ready = True
        if re.search(r'(?m)^\s*(?:run:\s*)?sdkmanager(?:\s|$)', step):
            if not ready:
                raise ValueError('sdkmanager invoked before pinned Android SDK setup')
            if "platforms;android-35" in step and "build-tools;35.0.0" in step:
                if 'command -v sdkmanager' not in step or 'sdkmanager --version' not in step:
                    raise ValueError('SDK command availability must be verified')
                if 'platforms/android-35/android.jar' not in step or 'build-tools/35.0.0/aapt2' not in step:
                    raise ValueError('SDK installation must be verified')
                installed = True
    if not ready or not installed:
        raise ValueError('Missing Android SDK setup or installation')

for path in WORKFLOWS:
    source = (ROOT / path).read_text(encoding='utf-8')
    check(source)
    # Reproduce the old mistake, and exercise order and SHA enforcement.
    setup = re.search(r'(?ms)^      - name: Set up Android SDK command-line tools\n.*?(?=^      - )', source)
    if not setup:
        raise AssertionError('Cannot find SDK setup fixture: ' + path)
    broken = [source[:setup.start()] + source[setup.end():],
              source[:setup.start()] + source[setup.end():] + '\n' + setup.group(),
              re.sub(r'(android-actions/setup-android@)[0-9a-f]{40}', r'\g<1>v3', source),
              source.replace("accept-android-sdk-licenses: 'true'", "accept-android-sdk-licenses: 'false'")]
    for fixture in broken:
        try:
            check(fixture)
        except ValueError:
            continue
        raise AssertionError('Accepted invalid SDK initialization: ' + path)
print('PASS CI-001: both workflows provision SDK before sdkmanager; negative fixtures rejected.')
