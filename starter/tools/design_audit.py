"""Evaluate resource-backed color role contrast and flag known layout risks; not a rendering engine."""
import argparse,json,xml.etree.ElementTree as ET,re
from pathlib import Path
P=Path(__file__).resolve().parents[1];A='{http://schemas.android.com/apk/res/android}'
def rgb(v):
    if re.fullmatch(r'#[0-9a-fA-F]{6}',v):return [int(v[i:i+2],16)/255 for i in (1,3,5)]
    if re.fullmatch(r'#[0-9a-fA-F]{8}',v) and v[1:3].lower()=='ff':return [int(v[i:i+2],16)/255 for i in (3,5,7)]
    return None
def contrast(x,y):
    def lum(v):return sum(w*(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c,w in zip(v,[.2126,.7152,.0722]))
    a,b=sorted((lum(x),lum(y)));return (b+.05)/(a+.05)
def audit(p):
    res=p/'app/src/main/res';colors={};out=[];checked=0
    for f in (res/'values').glob('*.xml'):
        for n in ET.parse(f).getroot():
            if n.tag=='color' and n.text:colors[n.get('name')]=n.text.strip()
    for name,value in colors.items():
        if not name.startswith('role_') or '_color_on_' not in name:continue
        bg=name.replace('_color_on_','_color_',1)
        x,y=rgb(value),rgb(colors.get(bg,''))
        if x is None or y is None:continue
        checked+=1;c=contrast(x,y)
        if c<4.5:out.append({'kind':'contrast','role':name,'ratio':round(c,2)})
    for f in res.glob('layout*/*.xml'):
        for n in ET.parse(f).iter():
            if n.tag.endswith(('MaterialButton','MaterialTextView','TextInputEditText')) and n.get(A+'layout_height') not in ('wrap_content','match_parent','0dp',None):out.append({'kind':'fixed-height-text-risk','file':f.relative_to(p).as_posix(),'id':n.get(A+'id')})
    return {'opaque_pairs_checked':checked,'findings':out,'scope':'base resources only; alpha, state lists, actual overlap, font scaling and runtime contrast need device review'}
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--project',type=Path,default=P);a.add_argument('--strict',action='store_true');x=a.parse_args();r=audit(x.project);print(json.dumps(r,indent=2));raise SystemExit(int(x.strict and bool(r['findings'])))
