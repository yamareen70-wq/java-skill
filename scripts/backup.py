#!/usr/bin/env python3
"""Encrypted backup of shared learning JSON. AES-GCM + scrypt; password never CLI argument."""
import argparse,base64,getpass,json,os,sys
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
S=Path(__file__).resolve().parents[1];NAMES=('lessons.json','preferences.json');AAD=b'android-learning-backup-v1'
def key(password,salt):return Scrypt(salt=salt,length=32,n=2**15,r=8,p=1).derive(password.encode())
def encode(data,password):
    salt=os.urandom(16);nonce=os.urandom(12);return b'ALB1'+salt+nonce+AESGCM(key(password,salt)).encrypt(nonce,json.dumps(data,ensure_ascii=False).encode(),AAD)
def decode(raw,password):
    if raw[:4]!=b'ALB1' or len(raw)<48:raise ValueError('Invalid backup format')
    d=json.loads(AESGCM(key(password,raw[4:20])).decrypt(raw[20:32],raw[32:],AAD));
    if set(d)!=set(NAMES) or not all(isinstance(d[n],dict) for n in NAMES):raise ValueError('Unexpected contents')
    return d
def main():
    a=argparse.ArgumentParser();a.add_argument('action',choices=['export','restore']);a.add_argument('file',type=Path);a.add_argument('--output',type=Path);x=a.parse_args();pw=getpass.getpass('Backup password: ')
    if len(pw)<12:raise ValueError('Use at least 12 characters')
    if x.action=='export':
        if pw!=getpass.getpass('Confirm password: '):raise ValueError('Password mismatch')
        import sqlite3
        d={n:json.loads((S/'learning'/n).read_text()) for n in NAMES};db=S/'learning/knowledge.sqlite3'
        if db.exists():
            with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as con:
                for n,b in con.execute('select name,body from knowledge'):
                    if n in NAMES:d[n]=json.loads(b)
        fd=os.open(x.file,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'wb') as f:f.write(encode(d,pw))
    else:
        if not x.output:raise ValueError('--output must be new folder')
        d=decode(x.file.read_bytes(),pw);x.output.mkdir(mode=0o700,parents=False,exist_ok=False)
        for n,v in d.items():
            fd=os.open(x.output/n,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
            with os.fdopen(fd,'w') as f:json.dump(v,f,ensure_ascii=False,indent=2)
        print('Restored to separate folder; owner must reconcile conflicts and SQLite before adoption')
if __name__=='__main__':
    try:main()
    except Exception as e:sys.exit('Backup failed: '+type(e).__name__+' '+str(e))
