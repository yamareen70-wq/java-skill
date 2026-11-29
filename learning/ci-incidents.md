# CI incident log

## CI-001 — sdkmanager not found
- Observed: 2026-11-29, [GitHub Actions run 46273602540](https://github.com/yamareen70-wq/java-skill/actions/runs/46273602540), revision `2c5af296b071f4526bb9b66f6f2e7d10c02ef3b4`.
- Error: `sdkmanager: command not found` (exit 127). Skill checker passed; Android gates were skipped.
- Root cause: both workflows assumed Android SDK command-line tools were on the runner PATH without provisioning them.
- Fix: pinned android-actions/setup-android action before sdkmanager, explicit license acceptance, explicit SDK 35 installation and executable/file checks in both workflows.
- Prevention: scripts/check-ci-sdk.py, invoked by scripts/check-skill.py, rejects missing, reordered, unpinned or license-disabled setup. Do not weaken this check.
- Status: fix implemented; runtime verification pending. Do not promote as a verified lesson until the original SDK installation gate succeeds on CI. Subsequent Android build gates must be evaluated separately.
