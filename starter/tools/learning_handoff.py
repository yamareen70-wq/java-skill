#!/usr/bin/env python3
"""Fail-closed remote learning handoff; structural checks are not human attestation."""
import argparse, hashlib, json, re, subprocess, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
HANDOFF="quality/learning-handoff.json"
AREAS={"prior-lessons","requirements","failures","regressions","promotion","preferences"}
SHA=re.compile(r"[0-9a-f]{40}")
ID=re.compile(r"[A-Za-z0-9_.-]{1,100}")

def git(p,*args):
    return subprocess.check_output(["git","-C",str(p),*args])

def read(p):
    return json.loads(p.read_text(encoding="utf-8"))

def require(condition,message):
    if not condition:raise ValueError(message)

def nonempty(value):
    return isinstance(value,str) and bool(value.strip())

def source_file(p,name):
    require(nonempty(name),"Missing regression path")
    rel=Path(name)
    require(not rel.is_absolute() and ".." not in rel.parts and "\\" not in name,"Unsafe evidence path")
    f=p/rel
    require(f.is_file() and not f.is_symlink() and f.resolve().is_relative_to(p.resolve()),"Missing/unsafe regression: "+name)
    return f

def fingerprint(p):
    h=hashlib.sha256()
    names=set(git(p,"ls-files","--cached","--others","--exclude-standard","-z").decode("utf-8").split("\0"))-{""}
    require(bool(names),"No Git source inventory")
    for name in sorted(names-{HANDOFF}):
        f=source_file(p,name)
        h.update(name.encode()+b"\0")
        with f.open("rb") as stream:
            for block in iter(lambda:stream.read(65536),b""):h.update(block)
        h.update(b"\0")
    return h.hexdigest()

def revision(d):
    rev=d.get("skill_revision")
    require(isinstance(rev,str) and SHA.fullmatch(rev),"Exact 40-character skill revision required")
    return rev

def validate(p,d,catalog,previous=None):
    require(d.get("schema")==1 and d.get("status")=="ready","P0 learning handoff missing or blocked")
    revision(d)
    require(d.get("source_digest")==fingerprint(p),"P0 handoff source fingerprint is stale")
    require(nonempty(d.get("task")),"Missing task summary")
    require(isinstance(d.get("reviewed_areas"),list) and set(d["reviewed_areas"])==AREAS,"Incomplete P0 review areas")
    require(catalog.get("schema")==1,"Unknown shared catalog")
    lessons={x["id"]:x for x in catalog["lessons"] if x.get("status")=="verified" and x.get("evidence")}
    rows=d.get("incidents")
    require(isinstance(rows,list),"Missing incident inventory")
    if not rows:require(nonempty(d.get("no_incidents_reason")),"Explicit no-known-incidents reason required")
    ids=set()
    for row in rows:
        key=row.get("id")
        require(isinstance(key,str) and ID.fullmatch(key) and key not in ids,"Invalid or duplicate incident ID")
        ids.add(key)
        require(row.get("status")=="closed","Open incident: "+key)
        require(all(nonempty(row.get(k)) for k in ("cause","fix","evidence")),"Missing incident evidence: "+key)
        f=source_file(p,row.get("regression_path"))
        require(f.relative_to(p).as_posix()!=HANDOFF,"Handoff is not a regression test")
        require(row.get("regression_sha256")==hashlib.sha256(f.read_bytes()).hexdigest(),"Stale regression evidence: "+key)
        if row.get("scope")=="portable":
            require(row.get("lesson_id") in lessons,"Unpromoted/unverified shared lesson: "+key)
        else:
            require(row.get("scope")=="project" and nonempty(row.get("scope_reason")),"Project-only scope needs justification: "+key)
    if previous is not None:
        prior={x["id"] for x in previous.get("incidents",[])}
        require(prior<=ids,"Previous incidents removed: "+", ".join(sorted(prior-ids)))
    visual=d.get("visual")
    require(isinstance(visual,dict) and type(visual.get("required")) is bool,"Visual scope declaration missing")
    if visual["required"]:
        states=visual.get("states")
        require(isinstance(states,list) and states,"No reference screen inventory")
        names=set()
        for state in states:
            name=state.get("name")
            require(nonempty(name) and name not in names,"Missing/duplicate visual state")
            names.add(name)
            require(state.get("verdict")=="accepted" and all(nonempty(state.get(k)) for k in ("reference","capture_evidence","reviewer","comparison")),"Unreviewed reference state: "+name)
        if previous and previous.get("visual",{}).get("required"):
            require({x["name"] for x in previous["visual"].get("states",[])}<=names,"Prior visual states removed")
    else:
        require(nonempty(visual.get("reason")),"Explain why reference review is not applicable")
        require(not previous or not previous.get("visual",{}).get("required"),"Prior reference review cannot be silently removed")
    return len(rows)

def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("action",choices=["fingerprint","revision","check"]);a.add_argument("--project",type=Path,default=ROOT);a.add_argument("--skill",type=Path);a.add_argument("--base",default="");x=a.parse_args()
    p=x.project.resolve()
    if x.action=="fingerprint":print(fingerprint(p));return
    d=read(p/HANDOFF)
    if x.action=="revision":print(revision(d));return
    require(x.skill is not None,"Immutable shared skill checkout required")
    skill=x.skill.resolve()
    require(git(skill,"rev-parse","HEAD").decode().strip()==revision(d),"Wrong shared skill revision")
    require(not git(skill,"status","--porcelain","--untracked-files=no").strip(),"Modified shared skill checkout")
    previous=None
    if x.base and x.base!="0"*40:
        require(SHA.fullmatch(x.base),"Invalid Git base")
        git(p,"cat-file","-e",x.base+"^{commit}")
        if git(p,"ls-tree",x.base,"--",HANDOFF).strip():
            previous=json.loads(git(p,"show",x.base+":"+HANDOFF))
    count=validate(p,d,read(skill/"learning/lessons.json"),previous)
    print(f"PASS P0 learning handoff: {count} declared incidents; source-bound shared promotion checked. Review truth and visual fidelity are not machine-attested.")

if __name__=="__main__":
    try:main()
    except (ValueError,KeyError,TypeError,OSError,subprocess.SubprocessError) as e:sys.exit("P0 BLOCKED: "+str(e))
