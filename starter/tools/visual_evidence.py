#!/usr/bin/env python3
"""Check actual RGB/RGBA PNG screenshot integrity, not subjective design match."""
import argparse,hashlib,struct,zlib
from pathlib import Path
SIGNATURE=b"\x89PNG\r\n\x1a\n"

def validate(data):
    if not data.startswith(SIGNATURE):raise ValueError("Not a PNG")
    p=8;dimensions=None;blocks=[];end=False
    while p<len(data):
        if p+12>len(data):raise ValueError("Truncated PNG chunk")
        size,kind=struct.unpack_from(">I4s",data,p);finish=p+12+size
        if finish>len(data):raise ValueError("Truncated PNG payload")
        payload=data[p+8:p+8+size];crc,=struct.unpack_from(">I",data,p+8+size)
        if zlib.crc32(kind+payload)&0xffffffff!=crc:raise ValueError("PNG CRC mismatch")
        if dimensions is None and kind!=b"IHDR":raise ValueError("Missing first IHDR")
        if kind==b"IHDR":
            if dimensions is not None or size!=13:raise ValueError("Invalid IHDR")
            w,h,depth,color,compression,filtering,interlace=struct.unpack(">IIBBBBB",payload)
            if not (200<=w<=4096 and 200<=h<=4096):raise ValueError("Unexpected dimensions")
            if depth!=8 or color not in (2,6) or any((compression,filtering,interlace)):raise ValueError("Unsupported PNG encoding")
            dimensions=(w,h,3 if color==2 else 4)
        elif kind==b"IDAT":blocks.append(payload)
        elif kind==b"IEND":
            if size or finish!=len(data):raise ValueError("Invalid IEND")
            end=True
        p=finish
    if not dimensions or not blocks or not end:raise ValueError("Incomplete PNG")
    w,h,channels=dimensions;stride=1+w*channels
    stream=zlib.decompressobj();raw=stream.decompress(b"".join(blocks),stride*h+1)
    if len(raw)!=stride*h or not stream.eof or stream.unused_data or stream.unconsumed_tail:raise ValueError("Invalid PNG image data")
    # Reconstruct actual pixels, so differing PNG filter encodings cannot hide duplicates.
    pixels=bytearray();previous=bytearray(stride-1)
    for y in range(h):
        row=bytearray(raw[y*stride+1:(y+1)*stride]);f=raw[y*stride]
        if f>4:raise ValueError("Invalid PNG row filter")
        if f:
            for i in range(len(row)):
                left=row[i-channels] if i>=channels else 0;up=previous[i];corner=previous[i-channels] if i>=channels else 0
                pred=left+up-corner;pa,pb,pc=abs(pred-left),abs(pred-up),abs(pred-corner)
                delta=left if f==1 else up if f==2 else (left+up)//2 if f==3 else left if pa<=pb and pa<=pc else up if pb<=pc else corner
                row[i]=(row[i]+delta)&255
        pixels.extend(row);previous=row
    return w,h,hashlib.sha256(struct.pack(">III",w,h,channels)+pixels).hexdigest()

def check_files(files):
    seen=set()
    for file in files:
        w,h,digest=validate(file.read_bytes())
        if digest in seen:raise ValueError("Duplicate screenshot pixels: "+str(file))
        seen.add(digest);print(f"PASS {file.name}: {w}x{h}")
    if not seen:raise ValueError("No screenshots")
    return len(seen)

if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("screens",nargs="+",type=Path);x=a.parse_args()
    try:
        print(f"Validated {check_files(x.screens)} distinct PNGs; actual reference comparison remains separate.")
    except (OSError,ValueError,zlib.error) as e:raise SystemExit("P0 BLOCKED: "+str(e))
