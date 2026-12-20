from pathlib import Path
import sys

def files(f):
    def read(pos,n):
        f.seek(pos)
        return f.read(n)
    def walk(rec,prefix):
        start=int.from_bytes(rec[2:6],'little')*2048
        size=int.from_bytes(rec[10:14],'little')
        if rec[25]&2:
            data=read(start,size)
            i=0
            while i<size:
                if not data[i]:
                    i=(i//2048+1)*2048
                    continue
                r=data[i:i+data[i]]
                i+=len(r)
                name=r[33:33+r[32]]
                if name not in (b'\0',b'\1'):
                    yield from walk(r,prefix+'/'+name.decode().split(';')[0])
        else:
            yield prefix[1:],(start,size)
    yield from walk(read(32768+156,34),'')

import struct, zlib

class Disc:
    def __init__(self,f):
        self.f=f
        self.base,size=dict(files(f))['DATA/DATA.ARC']
        self.end=self.base+size-2048
        f.seek(self.end)
        magic,version,sector,length,packed,count=struct.unpack('<4s5I',f.read(24))
        assert magic==b'ARC\0'
        self.index=self.base+sector*2048
        f.seek(self.index)
        self.table=bytearray(zlib.decompress(f.read(packed)))
        assert len(self.table)==length
        self.entries={}
        i=0
        for _ in range(count):
            tag,s,cap,n,c,flag,l=struct.unpack_from('<4s6I',self.table,i)
            assert tag==b'ARCH',i
            name=self.table[i+28:i+27+l].decode('latin1').replace('\\','/')
            self.entries[name]=(self.base+s*2048,cap*2048,n,c,flag,i)
            i+=28+l

    def read(self,name):
        pos,cap,n,c,flag,_=self.entries[name]
        self.f.seek(pos)
        b=self.f.read(c)
        data=zlib.decompress(b) if flag else b
        if len(data)!=n:
            raise ValueError(name)
        return data

import os
import re
import shutil
import tempfile

ROOT=Path(__file__).resolve().parent
MODS=ROOT/'mods'
OUTPUT=ROOT/'Outdoor-Mod.iso'
SHOP='SCRIPTS/REGISTERITEMS.LUA'

def build(g,source):
    patches={}
    for path in MODS.rglob('*'):
        if not path.is_file() or path.name.startswith('.'):
            continue
        name=path.relative_to(MODS).as_posix()
        if name not in g.entries:
            raise ValueError('Unknown asset '+name)
        data=path.read_bytes()
        if data==g.read(name):
            continue
        pos,cap,n,c,flag,i=g.entries[name]
        blob=zlib.compress(data,9) if flag else data
        if not blob or len(blob)>cap or pos+cap>g.index:
            raise ValueError('Replacement empty or too large for '+name)
        patches[name]=(pos,blob,data)
        struct.pack_into('<II',g.table,i+12,len(data),len(blob))
    if not patches:
        raise ValueError('No changed files in mods/')
    table=zlib.compress(g.table,9)
    if len(table)>g.end-g.index:
        raise ValueError('Index too large')
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        target=Path(tmp)/OUTPUT.name
        shutil.copyfile(source,target)
        with target.open('r+b') as out:
            for name,(pos,blob,data) in patches.items():
                print('Applying',name)
                out.seek(pos)
                out.write(blob)
            out.seek(g.index)
            out.write(table)
            out.seek(g.end+16)
            out.write(struct.pack('<I',len(table)))
            result=Disc(out)
            if result.entries.keys()!=g.entries.keys():
                raise ValueError('Directory mismatch')
            for name in g.entries:
                expected=patches[name][2] if name in patches else g.read(name)
                if result.read(name)!=expected:
                    raise ValueError('Verification failed '+name)
        os.replace(target,OUTPUT)
    print('Verified',len(g.entries),'assets in',OUTPUT)

def main(command='help',query=''):
    if command=='windows':
        source=Path(query).resolve()
        if source.suffix.lower()!='.iso' or source==OUTPUT.resolve():
            sys.exit('Drag the ORIGINAL USA ISO onto Build Mod.bat')
    else:
        source,=ROOT.glob('Cabela*/*.iso')
    with source.open('rb') as f:
        g=Disc(f)
        if command=='list':
            for name in g.entries:
                if query.upper() in name:
                    print(name)
        elif command=='example' or (command=='windows' and not (MODS/SHOP).exists()):
            data,count=re.subn(rb'(?m)^(\s*SetItem_Cost\()[1-9]\d*\)',rb'\g<1>1)',g.read(SHOP))
            path=MODS/SHOP
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as out:
                out.write(data)
            print(count,'price edits')
            if command=='windows':
                build(g,source)
        elif command=='extract':
            for name in g.entries:
                if query.upper() in name:
                    path=ROOT/'originals'/name
                    if not path.resolve().is_relative_to(ROOT/'originals'):
                        raise ValueError(name)
                    path.parent.mkdir(parents=True,exist_ok=True)
                    if not path.exists():
                        path.write_bytes(g.read(name))
        elif command in ('windows','build'):
            build(g,source)
        else:
            print('python3 mod.py list [substring] | extract [substring] | example | build')

if __name__=='__main__':
    main(*sys.argv[1:])
