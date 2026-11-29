"""Shared fixed task definitions for local enforcement, CI and journal validation."""
TASKS={'assemble':':app:assembleDebug','lint':':app:lintDebug','test':':app:testDebugUnitTest','compile':':app:assembleDebug','device':':app:connectedDebugAndroidTest','release':':app:assembleRelease','bundle':':app:bundleRelease','release-lint':':app:lintRelease','aar':':app:auditResolvedAars','coverage':':app:skillVerifyCoverage','mutation':':app:skillVerifyMutation'}
def args(gate):
    return [TASKS[gate]]+(['--rerun-tasks','--no-build-cache'] if gate in ('test','device','aar','release','bundle','release-lint','coverage','mutation') else [])
