"""Restore selected Git tags to new, editable directories. Requires Git, Git LFS and Python 3.12."""
from pathlib import Path,PurePosixPath
from contextlib import contextmanager
import argparse,sys,datetime,subprocess,json,hashlib,os,uuid,zlib,re,functools
ROOT=Path(__file__).resolve().parent
def require(ok,why):
    if not ok:raise RuntimeError(str(why))
def sha(b):return hashlib.sha256(b).hexdigest()
def filehash(f):
    with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def safe_name(name):
    q=PurePosixPath(name)
    require(q.as_posix()==name and not q.is_absolute() and name not in ('','.','..') and not re.search(r'[\x00-\x1f\\:<>?*|"]',name),name)
    for part in q.parts:
        require(part not in ('.','..') and part.lower()!='.git' and part[-1] not in ' .' and not Path(part).is_reserved(),name)
    return name
def git(repo,*args):
    return subprocess.check_output(['git','-C',str(repo),*args])
def lfsobj(repo,key):
    require(re.fullmatch('[0-9a-f]{64}',key),'LFS identifier')
    return repo/'.git/lfs/objects'/key[:2]/key[2:4]/key
def tags(repo):
    raw=git(repo,'tag','--list','V*').decode().splitlines()
    return sorted((v for v in raw if re.fullmatch(r'V\d+(?:\.\d+)?',v)),key=lambda v:tuple(map(int,v[1:].split('.'))))
@contextmanager
def blobs(repo):
    proc=subprocess.Popen(['git','-C',str(repo),'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    def read(oid):
        require(re.fullmatch(b'[a-f0-9]{40,64}',oid),'Git object identifier')
        proc.stdin.write(oid+b'\n');proc.stdin.flush()
        head=proc.stdout.readline().split()
        require(len(head)==3 and head[0]==oid and head[1]==b'blob','Git 数据不完整')
        raw=proc.stdout.read(int(head[2]));require(proc.stdout.read(1)==b'\n','Git 流不完整')
        return raw
    try:yield read
    finally:
        proc.stdin.close();proc.stdout.close();proc.wait()
def names(repo,tag):
    raw=git(repo,'ls-tree','-r','-z','refs/tags/'+tag)
    out={}
    for line in raw.rstrip(b'\0').split(b'\0'):
        attr,name=line.split(b'\t',1)
        mode,kind,key=attr.split()
        require(mode in (b'100644',b'100755') and kind==b'blob','不接受链接或子模块')
        out[safe_name(name.decode('utf8'))]=key
    return out
def pointer(b):
    m=re.fullmatch(rb'version https://git-lfs.github.com/spec/v1\noid sha256:([0-9a-f]{64})\nsize ([0-9]+)\n?',b)
    return (m[1].decode(),int(m[2])) if m else None
def version(repo,tag,reader):
    entries=names(repo,tag)
    if 'Archive.json' in entries:
        info=json.loads(reader(entries['Archive.json']))
        require(info['tag']==tag,'标签与清单不符')
        unpack=info['files']
        content={k:entries['Source/'+k] for k in (row['p'] for row in unpack if row.get('plain'))}
        pointers={}
        for k,oid in entries.items():
            if k.startswith('Objects/'):
                ptr=pointer(reader(oid));require(ptr and k=='Objects/'+ptr[0]+'.bin',k)
                pointers[ptr[0]]=ptr[1]
        needed={part[0] for row in unpack for part in row.get('pieces',[])}
        require(needed==set(pointers),'LFS 包引用与标签不一致')
    else:
        meta=json.loads(reader(entries['version.json']))
        require(meta['tag']==tag,'快照标签异常')
        info={'tag':tag,'status':'互动制作工程','entry':'README.md'}
        index=json.loads(reader(entries['files.json']))
        require(set(index)|{'files.json'}==set(entries),'网页清单有差异')
        unpack=[];content={};pointers={}
        for k,oid in entries.items():
            b=reader(oid);ptr=pointer(b)
            if ptr:
                h,n=ptr;pointers[h]=n
                unpack.append(dict(p=k,bytes=n,sha256=h,pieces=[[h,0,n,0]]))
            else:
                h=sha(b);content[k]=oid
                unpack.append(dict(p=k,bytes=len(b),sha256=h,plain=True))
            require(k=='files.json' or h==index[k],k)
    return info,unpack,content,pointers
def restore(repo,tag,target=None,fetch=False,models=False,checked=None,reader=None):
    if reader is None:
        with blobs(repo) as r:return restore(repo,tag,target,fetch,models,checked,r)
    info,items,content,pointers=version(repo,tag,reader)
    if models:
        items=[row for row in items if row['p'].lower().endswith('.blend')]
        require(items,'此标签只保留工序记录。请查看版本索引中的相邻模型。')
    ids={s[0] for item in items for s in item.get('pieces',[])}
    paths={oid:lfsobj(repo,oid) for oid in ids}
    if fetch and any(not f.is_file() for f in paths.values()):
        subprocess.run(['git','-C',str(repo),'lfs','fetch','origin','refs/tags/'+tag],check=True)
    if checked is None:checked=set()
    for oid,f in paths.items():
        if oid in checked:continue
        require(f.is_file(),'本机缺少大文件，请联网运行 git lfs fetch origin '+tag)
        require(f.stat().st_size==pointers[oid] and filehash(f)==oid,'LFS 文件损坏 '+oid)
        checked.add(oid)
    if target:target.mkdir(parents=True,exist_ok=False)
    total=0;seen=set();opened={};model_count=0
    try:
        for item in items:
            k=safe_name(item['p']);require(k.casefold() not in seen,'重复路径 '+k)
            seen.add(k.casefold())
            if k.endswith('.blend'):model_count+=1
            h=hashlib.sha256();n=0;out=None
            if target:
                path=target/k
                require(path.resolve().is_relative_to(target.resolve()),k)
                path.parent.mkdir(parents=True,exist_ok=True)
                out=path.open('xb')
            def accept(b):
                nonlocal n
                h.update(b);n+=len(b)
                if out:out.write(b)
            try:
                if item.get('plain'):accept(reader(content[k]))
                else:
                    for oid,offset,length,flag in item['pieces']:
                        require(0<=offset<=offset+length<=pointers[oid] and flag in (0,1),k)
                        if oid not in opened:opened[oid]=paths[oid].open('rb')
                        f=opened[oid];f.seek(offset)
                        if flag:accept(zlib.decompress(f.read(length)))
                        else:
                            while length:
                                b=f.read(min(length,2**20));require(b,oid)
                                accept(b);length-=len(b)
            finally:
                if out:out.close()
            require(item['bytes']==n and h.hexdigest()==item['sha256'],'文件校验失败 '+k)
            total+=n
    finally:
        for f in opened.values():f.close()
    return dict(tag=tag,status=info['status'],entry=info.get('entry',''),files=len(items),models=model_count,bytes=total,packs=len(ids))
def main():
    ap=argparse.ArgumentParser(description='在新目录中恢复版本。现有目录与分支保持不变。')
    ap.add_argument('tag',nargs='?')
    ap.add_argument('--verify',action='store_true',help='只检查，不写出文件')
    ap.add_argument('--models',action='store_true',help='只还原模型')
    ap.add_argument('--fetch',action='store_true',help='需要时从 origin 获取当前标签的大文件')
    ap.add_argument('--list',action='store_true')
    args=ap.parse_args();alltags=tags(ROOT)
    if args.list:print('  '.join(alltags));return
    label=args.tag
    if not label:
        print('  '.join(alltags))
        label=input('输入版本号，例如 39.5、54.1、71，回车退出  ').strip()
        if not label:return
    tag=label.upper();tag=tag if tag.startswith('V') else 'V'+tag
    require(tag in alltags,'未找到该标签')
    base=ROOT.parent/'Restored'
    require(not base.is_symlink() and not base.is_junction(),'恢复目录不能是链接')
    target=None if args.verify else base/(tag+'-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:5])
    result=restore(ROOT,tag,target,args.fetch,args.models)
    print(tag,result['status'],result['files'],'个文件，校验通过。')
    if target:
        print('独立目录',target)
        if not args.models:print('推荐入口',result['entry'] or '参考版本索引')
        if not args.tag and hasattr(os,'startfile'):os.startfile(target)
if __name__=='__main__':main()

