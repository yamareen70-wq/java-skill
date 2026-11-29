#!/usr/bin/env python3
"""Selective instructions + source index, with mandatory P0 references always loaded."""
import argparse,json,re,subprocess,sys
from pathlib import Path
S=Path(__file__).resolve().parents[1];a=argparse.ArgumentParser();a.add_argument('--project',type=Path,required=True);a.add_argument('--task',required=True);a.add_argument('--version',default='1.14.0');x=a.parse_args();p=x.project.resolve();task=x.task.lower()
refs=['self-learning.md','enforcement.md','intelligence.md','release-workflow.md','autonomous.md']; routes={'ui|design|theme|layout|واجهة|تصميم|ثيم':['design.md','appearance.md'],'gradle|build|dependency|بناء|مكتبة':['build.md'],'test|bug|error|اختبار|خطأ':['quality.md']}
for pattern,names in routes.items():
    if re.search(pattern,task):refs+=names
result=subprocess.run([sys.executable,str(S/'scripts/learn.py'),'--project',str(p),'search','--query',x.task,'--version',x.version],capture_output=True,text=True,check=True)
q=subprocess.run(['git','status','--short'],cwd=p,capture_output=True,text=True);changed=q.stdout.splitlines() if q.returncode==0 else []
memory=subprocess.run([sys.executable,str(S/'scripts/project_memory.py'),'--project',str(p),'show'],capture_output=True,text=True,check=True)
print(json.dumps({'project_memory':json.loads(memory.stdout),'mandatory':['SKILL.md'],'references':['references/'+n for n in dict.fromkeys(refs)],'matching_knowledge':json.loads(result.stdout),'changed_paths':changed,'note':'Read effective preferences via learn.py show; perform full gates before release.'},ensure_ascii=False,indent=2))
