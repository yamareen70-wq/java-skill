# V3.1 — Real quality report generation and JVM API declarations

## Quality generators (P0)
The generated app applies the Gradle JaCoCo plugin (0.8.12) and a PIT CLI configuration (1.17.4), retaining Gradle 8.9 / AGP 8.7.3 / JDK 17. Run from project root after installation:

```
python tools/enforce.py run coverage
python tools/enforce.py run mutation
```

Equivalent tasks: `:app:skillVerifyCoverage` and `:app:skillVerifyMutation`. Both run `testDebugUnitTest`; fixed gates disable build cache and rerun tasks. The report files are `app/build/reports/skill/jacoco/jacoco.xml` (HTML in `jacoco/html`) and `app/build/reports/skill/pit/mutations.xml` (HTML in `pit`). The completion gate and CI delete prior report folders, check freshness and verify scope/threshold; local completion receipts bind report hashes and profile hash to the current source digest. The final JUnit gate runs after the quality generators, because both can regenerate unit-test XML. The Git baseline rejects lowered thresholds and removal of prior PIT target patterns. These are local integrity checks, not independent attestation. Protect policy and CI from modification by the coding agent.

JaCoCo measures local JVM unit-test coverage of compiled app Java, excluding generated R, BuildConfig and Manifest. Default minimum is 0.0 (report-only baseline, not an adequate coverage target); set a reviewed project minimum after measuring the baseline, and never lower it to bypass failures. It does not measure device tests. Do not simultaneously enable AGP unit-test JaCoCo instrumentation without reviewing duplicate instrumentation.

PIT runs against original javac output and the Android unit-test classpath. `quality/test-quality.json` sets explicit target production classes and test classes. The starter scope is AppPalette/AppPaletteTest, minimum 0.6 (60%); adapt it to the actual domain logic when replacing the starter. It is NOT a mutation score for the entire Android UI or application. Use JVM-testable Java logic with JUnit 4. Prefer separating Android framework-dependent code from domain logic. Device instrumentation cannot be mutated by this CLI. No-mutation reports, out-of-scope reports, execution errors and missing reports fail the gate. Review equivalent mutants rather than hiding them. Keep report generation pinned and reproducible; validate with real Gradle/SDK before claiming success.

## API index
`python tools/enforce.py run aar` indexes actual resolved debug/release AAR/JAR and Android bootclasspath JARs. `python tools/api_index.py index path/to/library.aar --output index.json` indexes an individual archive. This is schema 2; regenerate legacy indexes.

```
python tools/api_index.py methods --owner com.google.android.material.button.MaterialButton --query setIcon
python tools/api_index.py methods --owner com.google.android.material.button.MaterialButton --query setIcon --descriptor '(Landroid/graphics/drawable/Drawable;)V'
python tools/api_index.py methods --owner com.google.android.material.button.MaterialButton --query setEnabled --inherited
python tools/api_index.py methods --owner com.google.android.material.button.MaterialButton --visibility all
```

The index reads class declarations directly from class-file bytes, without reflection or executing untrusted code. It preserves owner, JVM name, complete erased descriptor, parameter types, return type, modifiers, declared exceptions, generic Signature attribute (raw JVM grammar), MethodParameters names when actually present, constructors, class initializers, superclass, interfaces, artifact SHA and origin. No names are guessed. Public/protected non-synthetic declarations are shown by default; `--visibility all` includes private and synthetic methods. `--inherited` lists ancestor candidates and reports missing or ambiguous ancestors; it does not resolve overrides or Java accessibility. Base class entries only (multi-release variants excluded). Generic signatures are preserved, not converted into source-level type inference. SDK runtime availability, restrictions, annotations, overload resolution, actual XML compatibility and method behavior still require compiler/documentation/device checks.

References: https://docs.gradle.org/8.9/userguide/jacoco_plugin.html ; https://pitest.org/quickstart/commandline/ ; https://docs.oracle.com/javase/specs/jvms/se17/html/jvms-4.html .
