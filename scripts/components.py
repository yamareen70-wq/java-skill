#!/usr/bin/env python3
"""Install selected opt-in component snippets; refuses conflicts and never activates demo screens."""
import argparse,shutil
from pathlib import Path
S=Path(__file__).resolve().parents[1]/'templates/components';a=argparse.ArgumentParser();a.add_argument('--project',type=Path);a.add_argument('--list',action='store_true');a.add_argument('components',nargs='*');x=a.parse_args();available={f.stem.removeprefix('kit_'):f for f in (S/'layout').glob('kit_*.xml')}
if x.list:print('\n'.join(sorted(available)));raise SystemExit
if not x.project or not x.components or any(n not in available for n in x.components):a.error('Provide --project and valid component names; use --list')
res=x.project.resolve()/'app/src/main/res'
if not res.is_dir():a.error('Missing app resources')
files=[available[n] for n in dict.fromkeys(x.components)]+list((S/'values').glob('*.xml'))+list((S/'values-ar').glob('*.xml'))+list((S/'drawable').glob('*.xml'))
if set(x.components)&{'navigation_bar','navigation_rail'}:files+=list((S/'menu').glob('*.xml'))
for f in files:
    dst=res/f.relative_to(S)
    if not dst.resolve().is_relative_to(res.resolve()) or dst.is_symlink() or (dst.exists() and dst.read_bytes()!=f.read_bytes()):a.error('Resource conflict '+str(dst))
for f in files:
    dst=res/f.relative_to(S);dst.parent.mkdir(exist_ok=True,parents=True)
    if not dst.exists():
        with dst.open('xb') as out:out.write(f.read_bytes())
print('Installed inactive snippets; connect actual handlers, state and tests before claiming implementation.')
