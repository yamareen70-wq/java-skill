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
- Status: VERIFIED. [Run 46290462196](https://github.com/yamareen70-wq/java-skill/actions/runs/46290462196) passed CI-003 negative fixtures, KVM acceleration check (KVM version 12 usable), emulator boot, and 1/1 instrumentation tests on API 35. If another runner lacks KVM hardware, select a supported environment; permissions alone cannot create virtualisation support.

## Lint warning review — CI-004 (pending verification)
- Full Debug and Release Lint reports from run 46284249123, artifact 15319503024: each reports 0 errors and 104 warnings (102 UnusedResources, 1 MissingApplicationIcon, 1 DataExtractionRules).
- Retain the 46 palette/color, 17 dimension, and 39 component style tokens intentionally provided for reuse in generated apps. Do not disable UnusedResources or globally suppress warnings; consuming projects may review/remove unused resources when requirements permit.
- Add a neutral template launcher icon, explicit no-backup policy for Android 12+ cloud and device transfer, retain allowBackup=false for older systems. Keep a full report on successful CI as well. These changes are not yet verified by a fresh Android build; backup behaviour on manufacturer devices requires independent verification.

- Follow-up evidence: [run 46291437905](https://github.com/yamareen70-wq/java-skill/actions/runs/46291437905), commit `f3f553b243bcb1fd57d503c53e776c46e56f8a93`, passed every CI gate including the API 35 emulator. Both XML Lint reports (artifact 15322127194) record 0 errors, 103 warnings: 102 intentional UnusedResources and 1 DataExtractionRules. MissingApplicationIcon is resolved. The remaining warning specifically requests android:fullBackupContent for API 23–30.
- Follow-up fix: declare legacy full-backup-content XML excluding all nine domains, alongside Android 12+ extraction rules and allowBackup=false. Add a starter-only policy check covering both resource formats and negative fixtures. Do not impose opt-out on apps whose explicit requirements permit backup; review both API formats if policy changes.
- Status: legacy fix pending fresh CI; actual backup/restore behaviour on older and manufacturer devices remains untested.

## CI-005 — quality test fixture timestamp race
- Observed in [PDF Reader run 46298684942](https://github.com/yamareen70-wq/Alaram-gpt/actions/runs/46298684942), pinned skill 744b8cd673ba50732ccda52f0156af616c4a2431: test-quality-api.py failed with Stale report for a freshly generated synthetic JaCoCo XML fixture.
- Immediate file writes can have a filesystem mtime earlier than a nanosecond wall-clock sample. Make positive fixture timestamps deterministic using explicit os.utime after gate start for coverage and mutation. Preserve negative stale-file test and production check exactly; do not apply artificial timestamps to real Gradle reports.
- Status: correction committed; pending actual skill CI and downstream verification.

## Shared learning promotion audit — downstream incidents
- CI-004: full starter CI 46292344547 passed after legacy backup rules; device backup/restore not claimed. CI-005: full skill CI 46298981380 and downstream skill check passed with deterministic synthetic timestamps.
- Portable lessons promoted: PdfDocument lifecycle and asynchronous RecyclerView binding (run 46297032745 passed), adaptive text heights and themed vector fallback (run 46299846270 passed). Their bounded evidence is in lessons.json. Android API23 device rendering and enlarged-font visual review remain outside verified scope.
- Reference fidelity and screenshot transport are open: screenshot artifact 15326190133 was invalid despite successful CI, and run 46300612175 failed at the replacement capture. Keep both lessons pending and enforce the prevention policy now; do not invent a successful comparison. New executable PNG validation and handoff fixtures require fresh skill CI. No private document content is promoted.
