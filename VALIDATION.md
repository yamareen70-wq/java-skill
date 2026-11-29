# Current verified GitHub CI status — 2026-11-29

Skill run 46298981380 passed all Android gates for revision 8cbafd0673e26b9e11b3601104d9bf5be8a8242f. This revision integrates the downstream portable lessons and new learning-closure safeguards; fresh CI is required. Reference comparison and actual screenshot transport are explicitly unresolved (downstream run 46300612175 failed).

The previously local-only reports below are historical. [Run 46290462196](https://github.com/yamareen70-wq/java-skill/actions/runs/46290462196), commit `be156c13922758aa02275470db44c9d93a77d6dd`, completed successfully. All fixed CI gates passed: skill suites, SDK 35 provisioning, real AAR/bootclasspath audit (58 archives, 114,946 declared JVM methods/constructors/initializers), Debug APK, Debug Lint, Release APK/AAB, Release Lint, JaCoCo report generation/verification, PIT (4/4 mutations killed; 19/19 lines in mutated classes only), final JUnit, release archive inspection, KVM acceleration, emulator API 35 and 1/1 instrumentation test. This validates the starter smoke project, not all future projects, all API levels, release signing or all optional snippets.

Full Lint reports from [run 46284249123](https://github.com/yamareen70-wq/java-skill/actions/runs/46284249123/artifacts/15319503024) show 0 errors and 104 warnings in both variants: 46 color tokens, 17 dimensions, 39 styles intentionally reusable; one missing app icon and one backup configuration warning. Keep reusable resources and Lint enabled. This revision adds a template launcher icon and explicit backup exclusions; those changes need fresh CI verification. See learning/ci-incidents.md for verified lessons and pending review. Actual host hooks and comprehensive device/visual testing remain unverified.


## Follow-up CI evidence

[Run 46291437905](https://github.com/yamareen70-wq/java-skill/actions/runs/46291437905), commit `f3f553b243bcb1fd57d503c53e776c46e56f8a93`, passed all gates including the Android 15 instrumentation test. [Full Lint reports](https://github.com/yamareen70-wq/java-skill/actions/runs/46291437905/artifacts/15322127194) were inspected: both Debug and Release contain 0 errors and 103 warnings (102 reusable resources, 1 legacy backup rule warning). The icon warning disappeared. A legacy backup XML rule and preventive checker are now added; fresh CI is required before confirming this change. No warning suppression, SDK upgrades or resource deletions. Real backup/restore and all API-level device testing remain outside the current smoke evidence.

---

## Historical local validation (superseded for gates verified above)

# V3.1 validation — observed versus pending

## Changes and checks for this revision
- Added Gradle JaCoCo 0.8.12 and PIT CLI 1.17.4 report tasks; added fixed coverage/mutation gates in CI, local enforcement, and ledger command validation. Reports are generated from JVM unit tests when the Android build runs; the local receipt binds source, profile and report hashes. Test scope is explicitly configured. Coverage defaults to a report-only 0% floor until a measured baseline exists; PIT defaults to 60% for the starter AppPalette only. No measured score is claimed.
- API schema 2 indexes actual class-file method and constructor declarations, erased descriptors, parameter/return types, generic signature attributes, declared exceptions, access flags, parameter names if emitted, hierarchy and archive provenance. It reads AAR nested JARs, ordinary JARs, and the Android bootclasspath on a real build. Ancestor results are candidates rather than full Java resolution.
- `test-quality-api.py` passed on actual javac-compiled Java 8 class fixtures (compiled with the available JDK 21). Verified overloaded methods, arrays, generic signatures, exceptions, varargs, access, constructors, class initialization, inheritance candidates, AAR reading, exact CLI lookup, malformed class rejection, report freshness, scope, threshold and tamper fixtures.
- `test-autonomous.py` passed after final edits, including rejection of lowered mutation threshold. `test-intelligence.py` and `test-release.py` passed during this revision; `test-enforcement.py` passed with a simulated Gradle runner and real Git, including report regeneration and hash tampering. The first combined `check-skill.py` invocation timed out after the learning test passed. The remaining suites were executed individually; final static inventory and project relocation passed. The enforcement fixture ran before the final small Gradle classpath-file and baseline comparison edits, so a full final end-to-end suite is still pending.
- Final static check: 41 Python, 10 JSON, 44 XML, 2 YAML files; generated project with relocated PIT targets; smoke requirement registry and static gate passed. Gradle Groovy configuration has been reviewed against documented APIs, not executed.

## Preventive changes learned in this revision
- Quality report tasks rerun unit tests. Place the final JUnit gate after both quality gates so a fresh JUnit receipt cannot be invalidated by report generation. The simulated Gradle test now regenerates JUnit XML on both quality tasks to exercise that dependency.
- Test scopes and minimum thresholds cannot silently shrink against the prior Git baseline. Preserve exact report hashes and reject missing, stale or out-of-scope reports. A failed or timed-out mutation is not a successful kill.
- AAR test fixtures must contain actual class bytes rather than placeholder strings when the parser validates JVM declarations; use javac fixtures.
- PIT CLI uses an explicit classpath file to reduce Windows command line length; source/output paths still have restrictions and this is not a verified Windows runtime test.

## Still blocked
JDK 17, Gradle 8.9 distribution/wrapper binary, Android SDK 35 and remote Maven access are not available here (DNS lookup for Maven failed). No real Gradle configuration, JaCoCo/PIT generation, Android dependency resolution, APK/AAB build, device run or GitHub Actions execution occurred. Existing V3 limitations remain unless explicitly addressed above. The API index does not infer source parameter names, generic types beyond the emitted JVM signature, method semantics, actual runtime API levels or overload resolution. The compiler and device tests remain authoritative.

---

## Historical V3 report (before V3.1; superseded where indicated)

# V3 validation — observed vs pending

Baseline retained: Java 8 source, XML, Gradle 8.9, AGP 8.7.3, JDK 17, Material Components 1.14.0, compile SDK 35, min SDK 23, 12 original palettes and 45 original component styles. Target SDK is now 35 with explicit window-inset handling in the new starter. Existing apps are not silently migrated.

## Observed local checks
- V3 adversarial tests (`scripts/test-autonomous.py`): exact class/method identity, rejection of missing/stale/skipped reports, report-hash change detection, Git preservation of prior tests and requirement records, actual ZIP metadata parser against synthetic AAR and incompatible metadata, 144 opaque role pair contrast checks, scoped project memory revisions and secret-pattern rejection, coverage/mutation XML parsing, rejected invalid wrapper hash, APK/AAB archive inspection against fixture ZIPs, stale review references. These are fixture tests, not compiled apps.
- Generated template with relocated main, unit and instrumentation Java packages; prepared two template-only smoke requirements. `requirements.py complete` and `enforce.py static` passed. Design check measured 144 opaque pairs with zero findings. Does not prove rendered contrast or actual widget behavior.
- Existing V2 release test first failed because the new source set already existed (`FileExistsError`). Fixed fixture directory creation with `exist_ok=True`; reran successfully: requirement evidence, skipped/missing report rejection, bounded rollback, migration conflicts, 24 XML snippets, missing wrapper failure, signed bundle/tamper and authenticated encrypted backup tests. Preventive practice: fixture setup must accommodate the existing generated source set; test actual generation rather than assume an empty source root.
- GitHub Action pins resolved through the GitHub API for the specified major tags and recorded as full commit SHAs; CI workflows have not been run. No workflow deployment or external repository mutation.

## Blocked / incomplete
- Environment has Java 21, no Android SDK/platform 35, sdkmanager or adb, no installed Gradle. Network resolution failed for raw GitHub and Google Maven, and direct wrapper download failed. No wrapper binary or real AAR/APK/AAB is bundled. Custom launchers and SHA-verified bootstrap provided. No actual Android build, actual resolved AAR compatibility, release signing, or real device test executed.
- Host lifecycle hooks tested via simulated event payloads, not actual agent sessions. Local enforcement uses an isolated Gradle fixture for integration tests, not real Android compilation. Local receipts, hashes and agent-claimed reviewer identities are not security attestations; owner-controlled CI/branch restrictions still needed.
- JaCoCo/PIT report parsers provided; generators are not configured automatically, no real coverage/mutation score measured. Performance tool collects read-only adb metrics; startup/battery/network/leak improvements require profiling and actual app workloads. Advanced design static checks cover opaque base resources and fixed height risks, not layout rendering. Device smoke tests are not a complete UI/accessibility test matrix.
- 24 optional XML snippets and one optional Java state binder; not an exhaustive or compiled Material library. API archive index knows classes and resource symbols, not every Java method signature, documentation release history or API deprecations. Owner must validate compiler APIs. Version/changelog/artifact inspection and optional signing checks do not publish or automatically downgrade/migrate user data.
- Project memory is explicitly recorded and automatically loaded at supported context hooks. There is no autonomous inference of all project decisions, automatic global approval, or full protection against an actor who can rewrite all tools and CI. `update` refuses unsafe automatic replacement. No cross-device knowledge synchronization added beyond prior signed exports/encrypted backups.

- Second full-suite run exposed a concurrent SQLite startup race (`database is locked` at `PRAGMA journal_mode=WAL`). Fixed by preserving journal mode, setting a busy timeout and serializing schema creation inside `BEGIN IMMEDIATE`; applied the same approach to the project memory DB. Repeated `test-intelligence.py` three times successfully, then passed `test-autonomous.py` again. The concurrency test uses four simultaneous independent writers to a fresh store and verifies all writes survive.

Additional static inventory: parsed all 39 Python, 9 JSON, 44 XML and 2 YAML source files and verified that all direct `uses:` action references have 40-character commit SHAs. Local doctor confirms the environment blockers. Test evidence checks every declared requirement test identity and every reported failure/skip, but does not prove every unlisted source test was discovered by Gradle. The Git baseline protects existing test files and declared mappings; independently review test discovery and build policy. The central learning ledger serializes its operations, so long-running Gradle subprocesses may block another writer; a concurrent writer can hit the busy timeout. Parallel builds across independently managed projects need separate scheduling or a later ledger redesign.

## Final full local suite
After both fixes, `python scripts/check-skill.py` completed all five suites without an observed failure: learning, enforcement, intelligence, release, and autonomous V3 tests. The final log is included as `TEST-RESULTS.txt` with temporary directory names redacted. These tests intentionally use fixture Gradle/JUnit/AAR/APK/AAB and synthetic screenshots; they are not an Android build.
