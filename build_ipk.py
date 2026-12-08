#!/usr/bin/env python3
"""Deterministic offline OpenWrt IPK builder for this script/JS-only package.
The outer archive follows OpenWrt ipkg-build: gzip GNU tar containing
./debian-binary, ./data.tar.gz, ./control.tar.gz. No network or SDK needed.
"""
from pathlib import Path
import argparse, gzip, io, tarfile, hashlib
P=Path(__file__).resolve().parent
EPOCH=1796569757
NAME='luci-app-pppoe-guard_1.0.0~rc4~dev-1_all.ipk'
def targz(entries, include_dirs=False):
    out=io.BytesIO()
    with tarfile.open(fileobj=out,mode='w',format=tarfile.GNU_FORMAT) as t:
        if include_dirs:
            dirs = {parent.as_posix() for path, _, _ in entries for parent in Path(path).parents if parent.as_posix() != '.'}
            for path in sorted(dirs, key=lambda p: (p.count('/'), p)):
                m=tarfile.TarInfo('./'+path+'/');m.type=tarfile.DIRTYPE;m.uid=m.gid=0;m.uname=m.gname='root';m.mtime=EPOCH;m.mode=0o755
                t.addfile(m)
        for path,contents,mode in sorted(entries):
            m=tarfile.TarInfo('./'+path);m.uid=m.gid=0;m.uname=m.gname='root';m.mtime=EPOCH;m.mode=mode;m.size=len(contents)
            t.addfile(m,io.BytesIO(contents))
    return gzip.compress(out.getvalue(),compresslevel=9,mtime=0)
def entries(base,prefix=''):
    result=[]
    for f in sorted(base.rglob('*')):
        if f.is_symlink():raise ValueError(f'Symlink rejected: {f}')
        if f.is_file():
            path=prefix+f.relative_to(base).as_posix(); result.append((path,f.read_bytes(),0o755 if f.stat().st_mode&0o111 else 0o644))
    return result
def build(dest):
    data=entries(P/'root')+entries(P/'htdocs','www/')
    if len(set(x[0] for x in data))!=len(data):raise ValueError('duplicate payload path')
    control=entries(P/'packaging');sz=sum(len(x[1]) for x in data)
    control=[(name,content+(f'Installed-Size: {sz}\n'.encode() if name=='control' else b''),mode) for name,content,mode in control]
    dest.mkdir(parents=True,exist_ok=True)
    output=dest/NAME;output.write_bytes(targz([('debian-binary',b'2.0\n',0o644),('data.tar.gz',targz(data,include_dirs=True),0o644),('control.tar.gz',targz(control),0o644)]))
    print(output,hashlib.sha256(output.read_bytes()).hexdigest(),f'{len(data)} payload files')
    return output
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,default=P/'dist');a=ap.parse_args();build(a.out)
