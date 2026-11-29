# CI incident log

## CI-001 — sdkmanager not found
- Observed: 2026-11-29, [GitHub Actions run 46273602540](https://github.com/yamareen70-wq/java-skill/actions/runs/46273602540), revision `2c5af296b071f4526bb9b66f6f2e7d10c02ef3b4`.
- Error: `sdkmanager: command not found` (exit 127). Skill checker passed; Android gates were skipped.
- Root cause: both workflows assumed Android SDK command-line tools were on the runner PATH without provisioning them.
- Fix: pinned android-actions/setup-android action before sdkmanager, explicit license acceptance, explicit SDK 35 installation and executable/file checks in both workflows.
- Prevention: scripts/check-ci-sdk.py, invoked by scripts/check-skill.py, rejects missing, reordered, unpinned or license-disabled setup. Do not weaken this check.
- Status: VERIFIED. Run [46274038091](https://github.com/yamareen70-wq/java-skill/actions/runs/46274038091) passed CI-001 fixtures and both SDK setup/install steps, then real AAR audit and Debug APK assembly. Independent Lint failure is tracked below.

## CI-002 — Android navigation bar attribute below minimum API
- Observed: [run 46274038091](https://github.com/yamareen70-wq/java-skill/actions/runs/46274038091), lintDebug: 12 errors and 104 warnings. The console exposes only the first error, `android:windowLightNavigationBar` requires API 27 while minSdk is 23. Inspection found 12 occurrences in unqualified palette styles; other diagnostics remain unconfirmed.
- Fix: remove redundant API-27 XML item; existing WindowInsetsControllerCompat handles icon appearance, with a dark navigation bar fallback on API 23–25 in light mode. Preserve palette seeds and minSdk 23.
- Prevention: resource API guard in tools/quality.py; test-resource-api.py checks rejection of unqualified API-27 attributes and acceptance of v27-qualified resources. Full Lint text on failure and diagnostic artifact retention added to both workflows.
- Status: fix implemented, pending actual Lint and device verification. Do not close CI-002 or claim all 12 errors fixed until the gate passes.
