# android-java-xml
Independent agent skill for Java/XML/Gradle 8.9/Material 3 Expressive. Not a migration of the previous Kotlin skill. Install by copying this whole directory into the agent's skills location (e.g. project `.agents/skills/android-java-xml/` for Codex or `.claude/skills/android-java-xml/` for Claude Code). Invoke by name when the agent supports skill invocation. Do not install only SKILL.md; it references starter and scripts.

## New project
```
python scripts/check-skill.py
python scripts/generate-project.py ./MyApp --package com.example.myapp --name MyApp
cd MyApp
python ../scripts/wrapper.py --project . --bootstrap
```
Use installed JDK 17, SDK platform 35 and Gradle 8.9. After installing enforcement below, run `python tools/enforce.py finalize` from the project directory (uses checksum-verified Gradle Wrapper). Verified custom launchers are bundled; the wrapper JAR must be downloaded/verified via tools/bootstrap_wrapper.py first. On Android IDEs verify they support the pinned AGP/JDK; this is not a confirmed AIDE build.

Starter includes a Material 3 Expressive appearance example, 12 palettes, connected theme/language groups, five semantic sizes for button/card variants, icon buttons and design dimensions, Material typography, bilingual resources and responsive spacing. Replace the sample screen with app features. Static validation is not a successful Android build.

## Mandatory continuous learning
See [P0 workflow](references/self-learning.md). The `learning/` directory belongs to the installed skill and is reused across projects. Generated projects contain `AGENTS.md` and a Git-ignored `.skill-learning/` journal created on first use. Install the full directory and keep it writable for persistence. Run `python scripts/learn.py --help` and `python scripts/test-learning.py`. This is agent-driven, not Android app telemetry or background monitoring.

## Enable strict enforcement (generated project)
From the installed skill directory:
```sh
python scripts/generate-project.py ./MyApp --package com.example.myapp --name MyApp
git -C MyApp init
python scripts/install.py --project ./MyApp --owner @YOUR_REVIEWER
```
Replace the owner placeholder with an authorized independent reviewer (or omit `--owner`). Launch your agent at the project root and approve the project hooks. In the project run `python tools/enforce.py finalize` before staging/committing. Use verified Gradle 8.9 wrapper, JDK 17, SDK 35, and Python 3.10+. Bootstrap the verified Gradle Wrapper before any Android gate. Direct Gradle preBuild requires an active learning session. For details, limitations, recovery and required GitHub rules see [enforcement](references/enforcement.md).

## Intelligent development extensions
- `python scripts/test-intelligence.py` tests SQLite concurrent writes, deterministic regression fixtures, design lint, toolchain pins, incomplete review rejection and synthetic screenshot comparisons.
- `python scripts/learn.py --project MyApp search --query "XML resource" --version 1.14.0` searches verified lessons and groups local incidents.
- `python scripts/knowledge.py propose --project MyApp --rule rule.json` adds a permanent local rule only if the fixed project and good/bad fixtures behave correctly. See [intelligence](references/intelligence.md) for schema and review.
- `python MyApp/tools/quality.py all` checks XML/resource rules and permanent regression registry. CI runs the same check via `enforce.py static`.
- Copy `MyApp/quality/review-template.json` to a private report, record real evidence and validate with `python MyApp/tools/review.py REPORT`. This is a structural checklist, not independent certification; its current fingerprint and report hash are mandatory local completion/Git evidence.
- `python MyApp/tools/visual.py capture --serial SERIAL --output quality/local-captures/screen.png` from the appropriate working directory, and `compare BASELINE CURRENT`. Install Pillow in your trusted Python environment for these commands. Real UI review requires an emulator/device.
- `python scripts/dependencies.py --online` queries official Google Maven (optional network); pins are not automatically updated. `python scripts/wrapper.py --project MyApp --bootstrap` requires trusted installed Gradle 8.9; checks official SHA-256.
- SQLite central store is initialized lazily; existing JSON seeds are preserved. The audit trail is digest-only. Protect DB and policy files through owner permissions and independent review.

## Release workflow v2
Read `references/release-workflow.md` for exact requirement, review, wrapper and repair commands. Existing generated apps need manual migration; do not overwrite existing files. `scripts/migrate.py plan --project APP` is read-only. Optional 24 XML examples: `scripts/components.py --list`. `scripts/portable.py` handles signed portable regression bundles, `scripts/backup.py` encrypted owner backups, `scripts/context.py` selective knowledge, `scripts/metrics.py` measured counts. See `VALIDATION.md` for limitations. Real Android build requires JDK 17, SDK 35, verified Gradle 8.9 wrapper. The wrapper JAR is not bundled because download failed. Install `cryptography` only for encrypted backup, Pillow for image compare, OpenSSL for signature verification.

## V3 autonomous workflow
Read [autonomous](references/autonomous.md). Windows: `python skill.py doctor` (or `skill.cmd doctor`); Linux/macOS: `./skill doctor`.

```sh
python skill.py create MyApp --package com.example.myapp
git -C MyApp init
python skill.py install --project MyApp
python MyApp/tools/bootstrap_wrapper.py
python skill.py memory --project MyApp show
python skill.py finalize --project MyApp
```

Before finalization record verified requirements and exact test identifiers; complete evidence-backed review. Real Android SDK, JDK 17 and available emulator are mandatory for generated starter. The baseline is compile/target SDK 35, min SDK 23, Java 8 source. This does not claim compliance with future Play target requirements. CI runs the real debug/release gates and emulator after GitHub setup. See VALIDATION.md for observed results.

The root `.github/workflows/skill-smoke.yml` generates an isolated demo, fills only its two smoke requirement records and runs Android build/lint/JUnit/device checks; it must actually run in a repository with Actions enabled to establish Android compatibility. `tools/release.py signing --apksigner PATH --jarsigner PATH` checks existing signed release files; it does not sign them or validate an expected owner certificate automatically. Coverage/PIT parsers require separately generated reports.

### V3.1: generated test reports and complete JVM descriptors
See [test-quality-api](references/test-quality-api.md). `python skill.py coverage --project MyApp` and `python skill.py mutation --project MyApp` run the fixed gates. Use `python skill.py api --project MyApp methods --owner CLASS --query METHOD` after the AAR gate. Review `quality/test-quality.json` when adapting the template; the coverage baseline is report-only, while the mutation gate defaults to 60% of scoped palette logic.
