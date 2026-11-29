# P0 — Cross-project learning closure

**Mandatory for every edit, every task, every agent, every repository; including remote GitHub API writes, UI corrections, skill maintenance, and small changes.** Current explicit instructions and safety take precedence. Never let a successful build override an open learning incident.

## Before and during work
- Load shared preferences, applicable lessons, and project incident history. Review pending lessons as risks, not verified fixes. Record explicit requirements and a baseline.
- For every distinct failure, warning requiring action, or user-reported mismatch, record cause, affected scope, proposed fix, verification gate, regression fixture (positive and negative where applicable), and promotion status. A source edit is not verification.
- Promote verified portable lessons to the shared skill, not only the app. Use learn.py resolve/promote for local journals; remote maintenance requires a versioned shared catalog entry with real evidence and a reviewed executable prevention or test. Private project data must not enter shared rules. If upstream is unavailable, retain the open promotion and block completion.
- Keep project-only lessons in project-local scope, with a specific reason and versioned regression test. Never classify a reusable failure as private merely to bypass promotion. Record a new incident if a previously closed defect recurs. Preserve earlier records.

## Remote repository handoff
Generated repositories contain quality/learning-handoff.json, initially **blocked**. CI's separate learning-closure job verifies it even when an API writer bypasses all local hooks. Set the exact Git SHA of the maintained skill revision that contains the promoted lessons. Use `python tools/learning_handoff.py fingerprint` after staging all source changes; put the hash in source_digest. This hashes tracked and nonignored files except the handoff itself; stage all new source, do not put secrets in Git. The handoff must be updated for every source change. Do not use a fake hash or mark pending evidence verified.

Each known incident is recorded with id, scope (portable/project), status, cause, fix, evidence, regression_path, and, for portable incidents, lesson_id from the verified upstream catalog. An empty incident list requires an explicit reason. Reference-driven changes require visual.required=true, a list of all requested states, state-specific evidence and review verdicts; a missing/failed state blocks closure. The independent owner reviews the reference and actual screenshots. Never label a visual task not-required to evade review. No screenshot content is automatically uploaded by the checker.

The CI job checks out the exact upstream skill revision and invokes its checker, not an app-controlled copy. The checker rejects stale fingerprints, unresolved incidents, unknown or pending portable lessons, missing regression files, removed incident history relative to the supplied Git base, and incomplete reference review. This is a closure gate, not a restriction on committing work-in-progress to an unprotected development branch. Never claim completion while the gate fails. Local learn.py/finalize and fixed Android tests are still mandatory when supported.

## Owner protection and limits
Require both android-verification and learning-closure in protected GitHub branches, PR review by a person independent of the agent, no agent bypass, and protected workflow/policy files. A project-supplied revision selector and source records can be falsified by an agent with unrestricted write rights; the owner must approve the pinned revision and protect the check definitions. Do not give the agent permission to disable rules. Neither static checks nor the handoff can detect every unreported defect, certify subjective visual similarity, or prove a human review occurred. No absolute guarantee is possible on an unprotected repository. Report incomplete installation, untrusted hooks, missing owner protection and unavailable tests explicitly.

## Preventive lessons
- PdfDocument is not AutoCloseable: explicit finishPage and close finally, check actual Android declarations and compiler.
- Async RecyclerView binding: generation identity, main-thread position check and stale bitmap cleanup; test same-page/different-page rebind and recycle.
- Text cards: adaptive height and minimum tokens; test larger fonts; never disable strict design audit.
- Vectors: use compatible path features or versioned/support-library configuration; AAPT/Lint and minimum-API device testing remain authoritative.
- Visual reference: inventory every requested state, capture actual emulator/device PNG and compare manually with originals. Use tools/visual_evidence.py on capture artifacts before upload. A valid PNG is necessary, not sufficient for fidelity. Capture data must survive the test runner's lifecycle; verify the real transport, not only filenames or exit status.
- Synthetic report freshness: deterministic positive fixtures only, never modify real reports' timestamps to obtain success.
