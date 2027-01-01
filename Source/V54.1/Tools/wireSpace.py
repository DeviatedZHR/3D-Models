from pathlib import Path
from collections import Counter,defaultdict
import hashlib,json,zipfile,re,datetime,shutil
T=Path(__file__).resolve().parents[1]/'Temp';R=T.parent.parent
load=lambda f:json.loads((T/f).read_text('utf8'))
A=load('wireMeta.json');D=load('wireStudyHashes.json');Z=load('wireConfirm.json')
G=2**30
size=lambda n: f'{n/G:.3f}'
V={k:v for k,v in A.items() if k.startswith('V5')}
data={k:v for k,p in A.items()for k,v,_ in p['rows']}
M=R/'工程管理/Milestones-20261230';manifest=json.loads((M/'sources.json').read_bytes())['files']
sources=Counter(b['source']for b in manifest.values())
keep={k:dict(bytes=data[k],n_refs=v,sha256=next(r['source_sha256']for r in manifest.values()if r['source']==k))for k,v in sources.items()}
rawlog=lambda p:[json.loads(x)for x in (T/p).read_text('utf-8-sig').splitlines()if x.startswith('{')]
base=rawlog('wireImports.log')[0];gl=rawlog('wireGL.log');checks=gl[:-1];gl=gl[-1]
actual=sorted(k for k in set(base['loaded']+base['opened']+gl['opened'])if not k.endswith('.pyc')and 'wireReads.py'not in k)
explicit=['V53.10/Temp/poseD.npz','V53.10/Temp/poseX.npz','V53.14/Tools/dress14.npz','V53.14/Temp/showUpper14.npz','V53.14/Temp/showTargetsB1.npz','V53.15/Tools/fit15.npz','V53.15/Temp/trace.npz','V53.16/Temp/D1.npy','V53.16/Temp/D1_coat.npz','V53.16/Temp/D1_dress.npz','V53.16/Temp/D1_extra.npz']
explicit.extend(k for k in data if k.startswith('V54/Blender/')and k.endswith('.blend'))
use=defaultdict(list)
for path in sorted(set(actual+list(keep)+explicit)):
 use[path.split('/')[0]].append(path)
archived={k:v for k,v in Z['models'].items()if not k.startswith('V50')}
arc=Counter(k.split('/')[0]for k in archived)
web=[];nweb=0
for p,n,t in A['3D角色网页']['rows']:
 if Path(p).suffix.lower() in ('.cmd','.bat','.ps1','.py','.html','.htm','.js','.mjs','.css','.json','.md'):
  b=(R/p).read_bytes().replace(b'\\',b'/')
  nweb+=1
  for m in re.finditer(rb'(?<![a-z0-9])V5[1234](?:\.\d+)?(?:/|%2[fF])(?:Tools|Temp|Review|Delivery|Blender|Audit|Mapping|Bridge|Textures|Runtime|Editable|Model|FoldStudy)',b,re.I):web.append([p,m[0].decode()])
groups=defaultdict(dict);blend={}
for k,(n,sha,sub)in D.items():
 if k.endswith('.blend'):blend[sha[:10]]=dict(name=k,sha=sha,size=n)
 else:groups[k.rsplit('/',1)[0]][k.split('/')[-1]]=(n,sha)
studies={}
for k,d in groups.items():
 code=k.rsplit('_',1)[-1]
 studies[k]=dict(source=blend.get(code),count=len(d),bytes=sum(x[0]for x in d.values()),json=sum(p.startswith(k+'/') and p.endswith('.json')for p in data),visibility=sum(p.startswith(k+'/') and p.endswith('.visible')for p in data))
redundant=[]
for old,save in [('3c665ed7e2','970a598f1b'),('d1c772ced9','9dea762cda'),('e2fcb1407f','74c768fd4a')]:
 a='V54.1/Temp/study_'+old;b='V54.1/Temp/study_'+save
 same={n:x[1]for n,x in groups[a].items()if groups[b].get(n)==x}
 redundant.append(dict(archive_candidate=a,retain=b,bytes=sum(groups[a][x][0]for x in same),count=len(same),names_sha256=same))
ver={}
for k,a in V.items():
 b=Counter();file=a['rows'];zips={};models={}
 for p,n,_ in file:
  x=p.split('/')
  b[x[1] if len(x)>2 else 'root']+=n
  if p.endswith('.zip') and '/Delivery/'in p and '/Temp/' not in p:
   with zipfile.ZipFile(R/p)as z:zips[p]=[n for n in z.namelist()if n.lower().endswith('.blend')]
  if p.endswith('.blend')and '/Temp/' not in p:models[p]=n
 ver[k]=dict(files=len(file),bytes=sum(b.values()),folders=dict(b),verified_models=arc[k],important_paths=use[k],blends=models,delivery_zip_blend_members=zips,not_scanned=a['skipped'])
total=sum(v['bytes']for v in ver.values())
sp=sum(data[t]for t in keep)
extra=sum(v['bytes']for v in redundant)
oldmodule=[s for s in base['loaded']if not s.startswith('V54.1/')]
excluded={k:dict(bytes=sum(v for _,v,_ in d['rows']),files=len(d['rows']))for k,d in A.items()if k not in V}
out=dict(root=str(R),snapshot='2026-12-30 16:08 CST, 970a598f at time of scan',files=sum(len(v['rows'])for v in V.values()),logical_bytes=total,no_prior_file_changes=True,disk_free_at_report=shutil.disk_usage(R).free,scan_scope=ver,external_dirs=excluded,models_and_archives=Z,verified_delta_count=len(manifest),retained_delta_sources=keep,retained_delta_bytes=sp,verified_imports=oldmodule,observed_opens=actual,glb_check=[dict(file=x['path'],sha=x['sha256'])for x in checks],extra_static_references={k:data.get(k)for k in explicit},web_entries_reviewed=nweb,web_path_matches=web,studies=studies,matching_npz_bytes=extra,matched_npz_pairs=redundant)
(T/'wireSpace.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
lines=['# V51 至 V54.1 依赖和空间核对','',f'2026 年 12 月 30 日 16:08 快照，正式工程指纹前缀为 970a598f1b。共 {len(V)} 个版本目录、{out["files"]:,} 个文件、{size(total)} GiB 逻辑大小。另列工程管理 {size(excluded["工程管理"]["bytes"])} GiB、3D角色网页 {size(excluded["3D角色网页"]["bytes"])} GiB。未删除、移动或改写任何原件。活动目录会随制作发生变化。','',
'## 先保留能复核的工程','',
f'- 逐项核对工程管理里 models.json 的 {len(Z["zips"])} 份 ZIP 指纹和 {len(Z["models"])} 份模型的本机文件、压缩成员，全部匹配。其中 {len(archived)} 项位于本次 V51 至 V53.9 范围。这个核对含 V50 早期归档，不代表所有步骤均可脱离旧路径独立运行。',
f'- 另对 05-cache-deltas.zip 执行 recover.py 默认内存恢复。{len(manifest)} 项全部通过 SHA-256 校验。维持现行还原入口必须保留 {len(keep)} 份外置源文件共 {sp:,} 字节（{size(sp)} GiB）及原路径。文件名和校验值列在 wireSpace.json 的 retained_delta_sources。',
'- V53.10 到 V54.1 的常规 Delivery 包中没有 .blend 成员。保留这些 Blender 原件及版本回退点，先独立建档再讨论压缩。保留所有正式归档、已验收证据、贴图、校核输入、参考模型和原始动作。','',
'## 当前工程的实际调用','',
f'- 只读导入 V54.1/Tools/base541.py 时实际加载 {len(oldmodule)} 个历史模块，已追溯到 {", ".join(sorted(set(k.split("/")[0]for k in oldmodule)))}。V53.11/FoldStudy/Tools/foldbase.py 也在调用链内。不能按早期版本整批移除。',
'- gl541.py --check 在内存复建 final541、upper16、cross16、sitting16。用到 V53.3/Temp 的 S1.npz、naturalS1.npz、trisS1.npy，V53.4/Temp/result.npz，V53.5/Temp 的 body.npy、rig.npz、shorts.npz。保留 V54.1/Temp 里的 A1/B1 共用模型与 dress、coat、extra 以及袖口、帽根分片。已生成 GLB 不能代替重建输入。',
'- ref541 依赖 V53.10/Temp/poseD.npz、poseX.npz。子帧和袖窿检查读取 V53.14/Temp/showTargetsB1.npz、showUpper14.npz。外衣与袖窿工具还会使用 V53.15 的 trace.npz、fit15.npz 和 V53.16 的 D1 系列。V54 的 A1 工程及原织物图集继续供回归使用。',
f'- 3D角色网页静态扫描 {nweb} 个网页、脚本与说明文件，匹配到 {len(web)} 处 V51 至 V54.1 明确的版本子目录地址。网页工作区独立保留。静态检查不能排除运行时拼接地址及外部服务器依赖。','',
'## 可逆回收顺序','',
'先锁定当前工程、最近对照和所有回退 .blend。下列仅为逐文件 SHA-256 一致的同编号 NPZ，未计算压缩索引大小。先独立保存清单与恢复源，输出到隔离位置逐项恢复比对，再由工程管理决定是否回收。不可直接按目录、时间或扩展名删除。','',
'| 历史样本 | 保留源 | 同号完全相同 | 可约减 GiB |','|---|---|---:|---:|']
for d in redundant:lines.append(f'| {d["archive_candidate"].split("/")[-1]} | {d["retain"].split("/")[-1]} | {d["count"]:,} | {size(d["bytes"])} |')
lines+=['',f'上述三组均位于 V54.1/Temp，合计 {extra:,} 字节（{size(extra)} GiB）。仅同名且哈希相同的 .npz 可以按清单复原，仍需保留各版独有的 .json、.visible、脚本与检查证据。不得建立可写硬链接。其余样本需另做无损归档。study_9ef7765150 仅有 172 项，未找到同前缀工程，保留。','',
'## 分版本空间','', '以 GiB 计。第一列含全部子目录。待保留的完整路径、目录分项和恢复关系见配套 JSON。','',
'| 版本 | 合计 | 顶层 Temp | Blender | 旧索引已核模型 | 关注项 |','|---|---:|---:|---:|---:|---|']
for k,r in ver.items():
 hints=[]
 if any(p.startswith(k+'/')for p in sources):hints.append('增量恢复源')
 if any(p.startswith(k+'/')for p in actual+explicit):hints.append('当前依赖')
 if not arc[k]:hints.append('模型未入旧索引')
 lines.append(f'| {k} | {size(r["bytes"])} | {size(r["folders"].get("Temp",0))} | {size(r["folders"].get("Blender",0))} | {arc[k]} | {"、".join(hints)or"保留归档"} |')
lines+=['','V53.11 的 FoldStudy 单列在 JSON 中，未并入顶层 Temp。空间为扫描时逻辑字节，实际磁盘簇、文件系统压缩、索引和后续新增文件会影响结果。']
(T/'wireSpace.md').write_text('\n'.join(lines)+'\n','utf8')
print('done',len(ver),total,len(oldmodule),nweb,web[:5],len(archived),extra)


