#!/usr/bin/env python3
"""Isolated positive and adversarial fixtures; no claims of real emulator screenshots."""
import copy,hashlib,json,struct,subprocess,sys,tempfile,zlib
from pathlib import Path
S=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(S/'starter/tools'))
from learning_handoff import fingerprint,validate,AREAS,HANDOFF
from visual_evidence import validate as png,check_files,SIGNATURE
from quality import portable_java_errors,vector_fallback_errors
import xml.etree.ElementTree as ET

def rejects(fn):
    try:fn()
    except (ValueError,TypeError,KeyError,OSError,zlib.error):return
    raise AssertionError("Invalid learning evidence accepted")

with tempfile.TemporaryDirectory() as d:
    p=Path(d);subprocess.run(["git","init","-q",str(p)],check=True)
    f=p/"regression.py";f.write_text("# fixture")
    catalog={"schema":1,"lessons":[{"id":"verified-fixture","status":"verified","evidence":[{"ref":"synthetic"}]},{"id":"pending-fixture","status":"pending","evidence":[{"ref":"synthetic"}]}]}
    row={"id":"E-1","scope":"portable","status":"closed","cause":"fixture","fix":"fixture","evidence":"fixture only","regression_path":f.name,"regression_sha256":hashlib.sha256(f.read_bytes()).hexdigest(),"lesson_id":"verified-fixture"}
    handoff={"schema":1,"status":"ready","skill_revision":"a"*40,"source_digest":fingerprint(p),"task":"synthetic fixture","reviewed_areas":sorted(AREAS),"incidents":[row],"visual":{"required":False,"reason":"non-UI fixture"}}
    assert validate(p,handoff,catalog)==1
    for status in ("blocked","pending"):
        x=copy.deepcopy(handoff);x["status"]=status;rejects(lambda:validate(p,x,catalog))
    for status in ("open","pending"):
        x=copy.deepcopy(handoff);x["incidents"][0]["status"]=status;rejects(lambda:validate(p,x,catalog))
    for key in ("pending-fixture","unknown"):
        x=copy.deepcopy(handoff);x["incidents"][0]["lesson_id"]=key;rejects(lambda:validate(p,x,catalog))
    x=copy.deepcopy(handoff);x["incidents"]=[];rejects(lambda:validate(p,x,catalog))
    x["no_incidents_reason"]="fixture";assert validate(p,x,catalog)==0
    rejects(lambda:validate(p,x,catalog,handoff))
    x=copy.deepcopy(handoff);x["visual"]={"required":True,"states":[{"name":"home","verdict":"pending"}]};rejects(lambda:validate(p,x,catalog))
    x["visual"]["states"][0].update(verdict="accepted",reference="fixture",capture_evidence="fixture",reviewer="fixture",comparison="fixture")
    assert validate(p,x,catalog)==1
    rejects(lambda:validate(p,handoff,catalog,x))
    f.write_text("# changed");rejects(lambda:validate(p,handoff,catalog))
    x=copy.deepcopy(handoff);x["source_digest"]=fingerprint(p);rejects(lambda:validate(p,x,catalog))

    def chunk(kind,payload):
        return struct.pack(">I",len(payload))+kind+payload+struct.pack(">I",zlib.crc32(kind+payload)&0xffffffff)
    def make(pixel):
        w=h=200;raw=(b"\0"+bytes(pixel)*w)*h
        return SIGNATURE+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(raw))+chunk(b"IEND",b"")
    a,b=p/"a.png",p/"b.png";data=make((1,2,3));a.write_bytes(data);b.write_bytes(make((3,2,1)))
    assert check_files([a,b])==2
    for bad in (b"run-as: unknown package",data[:-1],data[:30]+bytes([data[30]^1])+data[31:]):
        rejects(lambda:png(bad))
    b.write_bytes(data);rejects(lambda:check_files([a,b]))

assert portable_java_errors("try (PdfDocument d = new PdfDocument()) {}")
assert portable_java_errors("try (android.graphics.pdf.PdfDocument d = new android.graphics.pdf.PdfDocument()) {}")
assert not portable_java_errors("PdfDocument d = new PdfDocument(); try {} finally { d.close(); }")
bad=ET.fromstring('<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="@dimen/icon"><path android:fillType="evenOdd" android:fillColor="?attr/colorPrimary"/></vector>')
assert vector_fallback_errors(bad,"drawable",23,"")
assert not vector_fallback_errors(bad,"drawable-v24",23,"")
assert not vector_fallback_errors(bad,"drawable",23,"vectorDrawables.useSupportLibrary = true")
assert not vector_fallback_errors(ET.fromstring("<vector/>"),"drawable",23,"")
print("PASS P0 closure: stale source, open/unpromoted/deleted incidents, visual review, PNG corruption/duplicates, PdfDocument and vector fallback fixtures. Synthetic only.")
