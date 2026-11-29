#!/usr/bin/env python3
import subprocess,sys
from pathlib import Path
from toolchain import command
from gates import TASKS,args
from test_evidence import check,clear
P=Path(__file__).resolve().parents[1]
if len(sys.argv)<2 or any(x not in TASKS for x in sys.argv[1:]):sys.exit('Fixed gates only')
for gate in sys.argv[1:]:
    started=clear(P,gate) if gate in ('test','device') else None
    if gate in ('coverage','mutation'):
        from test_quality import clear as clear_quality,check as check_quality
        quality_started=clear_quality(P,gate)
    subprocess.run(command(P)+args(gate),cwd=P,check=True)
    if started is not None:check(P,gate,started)
    if gate in ('coverage','mutation'):check_quality(P,gate,quality_started)
