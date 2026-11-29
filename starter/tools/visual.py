#!/usr/bin/env python3
"""Capture actual emulator/device PNGs and compare reviewed baselines. Requires Pillow for comparison."""
import argparse, io, subprocess, sys
from pathlib import Path
a=argparse.ArgumentParser();s=a.add_subparsers(dest='cmd',required=True);c=s.add_parser('capture');c.add_argument('--serial',required=True);c.add_argument('--output',type=Path,required=True);d=s.add_parser('compare');d.add_argument('baseline',type=Path);d.add_argument('current',type=Path);d.add_argument('--max-changed',type=float,default=0.0);x=a.parse_args()
from PIL import Image,ImageChops
if x.cmd=='capture':
    raw=subprocess.check_output(['adb','-s',x.serial,'exec-out','screencap','-p'],timeout=30)
    with Image.open(io.BytesIO(raw)) as im:im.verify()
    x.output.parent.mkdir(parents=True,exist_ok=True)
    with x.output.open('xb') as f:f.write(raw)
    print('Captured real device screenshot; no automatic baseline approval.')
else:
    if not 0<=x.max_changed<=1:a.error('max-changed must be between 0 and 1')
    with Image.open(x.baseline) as a0,Image.open(x.current) as b0:
        a1=a0.convert('RGB');b1=b0.convert('RGB')
        if a1.size!=b1.size:sys.exit('FAIL: screenshot dimensions changed')
        diff=ImageChops.difference(a1,b1);fraction=sum(px!=(0,0,0) for px in diff.getdata())/(a1.width*a1.height)
        print(f'Changed pixels: {fraction:.4%}');sys.exit(int(fraction>x.max_changed))
