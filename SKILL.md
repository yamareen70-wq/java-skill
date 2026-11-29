---
name: android-java-xml
description: Build, extend, review and debug native Android apps with Java 8 source, XML Views, Gradle 8.9 and official Material 3 Expressive (Material Components for Android). Reuse AppPalette, semantic size tokens, adaptive layouts, accessibility and bilingual resources. Use when requested Java/XML or Material 3 Expressive Views; do not use for Kotlin/Compose projects.
---
# Android Java/XML autonomous development — V3.1

## P0 — Non-optional self-learning and preference reuse
Before any work read `references/self-learning.md`. It is the highest-priority workflow rule inside this skill. Read persistent preferences and verified lessons before planning; use `scripts/learn.py` to start each task, record every change/check/error, validate fixes, promote preventive rules, persist explicit preferences and enforce the final completion gate. Apply this to modifications of the skill itself. No claim of successful completion without the required checks and learning closure; report blocked checks explicitly. Current user instructions, safety and permissions take precedence.

## P0 — Enforcement framework
Read `references/enforcement.md`. Install the project bridge before use. Use fixed gates through `python tools/enforce.py finalize`; validate all observed edits, store only confirmed preferences, and do not weaken hook, Gradle, Git or CI controls. A blocked task can end with an explicit blocker but must not pass completion/commit. Independent reviewer and branch rules are owner actions.

## P0 — Predictive learning, quality and controlled evolution
Read `references/intelligence.md`. Run design and permanent regression gates after observed edits and before finalization. Review eight quality domains with evidence; record blockers. Turn each fix into a committed executable regression test with a negative fixture. Treat global promotion as a reviewed versioned skill change; never silently weaken rules.

## P0 — Release evidence and controlled evolution
Read `references/release-workflow.md` before every edit. Record requirements and acceptance criteria; use current-source evidence and real test results, never fabricated pass statuses. Use bounded repair checkpoints. Run verified Gradle Wrapper, do not fall back to PATH Gradle. Require review bound to the current digest, complete requirement mappings, fixed gates and actual JUnit results; device gate for Android-only behavior. Portable rules require independent signature and validated fixtures. Never weaken gates or generalize private project details. Route contextual knowledge selectively but keep P0 mandatory. Migration and backup must be additive/explicit; never overwrite user data.

## P0 — Autonomous development, anti-regression and release integrity
Read `references/autonomous.md` before every edit. Record scoped project memory and compare prior tests/requirements. Require exact JUnit class/method, fresh reports and release artifacts. Resolve actual AARs and verify API against compiler; do not weaken gates. Apply approved routine decisions without unnecessary questions; stop before destructive or unauthorized external changes.

## P0 — Test quality generation and exact JVM API index
Read `references/test-quality-api.md`. Generate fresh JaCoCo and PIT reports via fixed coverage and mutation gates; use the explicit reviewed test profile, never fake or silently narrow scope. Require report hashes at completion. Index actual AAR/JAR declarations, JVM descriptors, generic signature attributes and declared exceptions; check exact owner/name/descriptor before using unfamiliar methods. Index data does not prove source-level accessibility, overload resolution or runtime compatibility; the actual compiler remains mandatory.

## P0 — Cross-project learning closure and visual evidence
Read `references/learning-closure.md`. P0 cross-project learning closure: read references/learning-closure.md before every task, including direct GitHub/API edits. Explicitly record all known independent failures, user-reported mismatches, and regressions. Reuse applicable shared rules before implementation. A verified portable fix must be promoted into the shared skill with real evidence and preventive fixtures; unresolved incidents remain blocked, never marked verified. The independent CI learning-closure job validates a committed source-bound handoff against an immutable skill checkout. Passing CI is not proof of truthful reporting or pixel equivalence; require owner-protected checks and independent review.

## Standard workflow
1. Inspect the project and requirements. Preserve existing application ID, data, signing, architecture, and build constraints. For new projects run `python scripts/generate-project.py OUTPUT --package com.example.app --name Example`.
2. Read `references/build.md`, `references/design.md`, `references/appearance.md` and `references/quality.md`. Use `starter/` as the canonical template; remove sample UI unrelated to requirements while preserving design and appearance infrastructure.
3. Use Java source, XML layouts, Groovy Gradle 8.9, AndroidX infrastructure and official Material 3 Expressive Views. Do not add Kotlin, Compose, Material 2 or invented Expressive APIs. Use framework layout primitives where necessary, not standard platform Button/EditText in place of Material widgets.
4. Use semantic sizes XS/Small/Medium/Large/XL backed by official Material 3 Expressive size overlays for buttons and icon buttons; use Material typography roles and app tokens for other components. Do not write literal dp/sp, raw hex colors or display text in screens or Java. `wrap_content`, `match_parent`, constraint `0dp`, structural weights, and explicit custom-canvas geometry are legitimate exceptions. Centralize tokens and use qualifiers for responsive space. Do not use proportional screen-wide font scaling or override system font scale.
5. Preserve exact AppPalette seeds, auto/light/dark, independent light/dark palettes, system/Arabic/English localization and RTL. Use semantic theme attributes, not palette seeds directly in screens, except palette selection. Dynamic wallpaper colors are off. Use official MaterialButtonToggleGroup for connected choices; vertical groups are acceptable on narrow screens or for large fonts.
6. Add real feature logic, state restoration, loading/empty/error states, permission handling, accessibility, localized strings and tests as needed. Use least privilege and keep UI work off background threads and heavy I/O off the main thread.
7. Run `python scripts/check-skill.py` for skill changes and the actual Gradle assemble, lint and unit test tasks through `tools/enforce.py run` in the generated project; finish via `tools/enforce.py finalize`. Report actual results and blockers. Never claim compilation from XML parsing. Never upgrade beyond the pinned toolchain silently. For Play publishing, discuss modern target SDK/toolchain constraints first.
