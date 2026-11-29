#!/usr/bin/env python3
"""CI-002 targeted API resource fixtures."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'starter/tools'))
from quality import resource_api_errors, report
bad=ET.fromstring('<resources><style name="Sample"><item name="android:windowLightNavigationBar">true</item></style></resources>')
assert resource_api_errors(bad,'values',23)
assert resource_api_errors(bad,'values-night-v26',23)
assert not resource_api_errors(bad,'values-v27',23)
assert not resource_api_errors(bad,'values',27)
good=ET.fromstring('<resources><style name="Sample"><item name="android:windowLightStatusBar">true</item></style></resources>')
assert not resource_api_errors(good,'values',23)
assert not report(root/'starter')
print('PASS CI-002 static resource API guard and positive/negative fixtures (not Android Lint).')
