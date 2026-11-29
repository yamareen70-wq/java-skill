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
- Status: VERIFIED for the Lint defect. [Run 46284249123](https://github.com/yamareen70-wq/java-skill/actions/runs/46284249123) passed CI-002 fixtures, Debug and Release Lint, Debug/Release APK, AAB, JaCoCo, PIT and JUnit. Device appearance verification remains separate and was blocked by emulator startup.

## CI-003 — Emulator hardware acceleration unavailable
- Observed: [run 46284249123](https://github.com/yamareen70-wq/java-skill/actions/runs/46284249123), emulator action detected no readable/writable /dev/kvm and automatically passed -accel off; emulator rejected software CPU emulation and ADB could not connect. The precise reason for inaccessible KVM (permissions or missing hardware/device) was not established by the original log.
- Fix: on ephemeral GitHub-hosted Linux runners enable KVM permissions using the pinned emulator action's documented udev setup, verify the character device and access, install the emulator and check acceleration, explicitly require hardware acceleration, and set a bounded 900-second boot timeout. Missing hardware fails immediately rather than waiting for a dead emulator. No test gate skipped; no paid runner selected.
- Prevention: scripts/check-ci-emulator.py validates both workflows and rejects missing, late, or software-only acceleration settings.
- Status: fix committed, awaiting actual accelerated boot and instrumentation tests. If KVM hardware is unavailable, runner choice must be revisited; permission changes cannot create virtualisation support.
