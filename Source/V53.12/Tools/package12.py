from pathlib import Path
import json,hashlib,csv,zipfile,struct
R=Path(__file__).resolve().parents[1];A=R/'Audit';D=R/'Delivery'
def load(n):return json.loads((A/(n+'.json')).read_text('utf8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
db=load('readback');sub=load('substrain');refs=load('ref12')
assert len(db['blend'])==2
for d in [R/'Blender',R.parent/'V53.11/FoldStudy/Blender']:
 p=next(d.glob('*.blend'));assert sha(p)==db['blend'][p.name]
assert not load('Z1sub')['issues']and len(load('Y5sub')['issues'])==5
assert all(x==0 or (isinstance(x,dict) and all(v==0 or v=='True' for v in x.values())) for x in db['dif'].values())
assert (R/'Tools/field.npy').read_bytes()==(R/'Temp/tight3.npy').read_bytes()
obs={}
for tag in ('Y5','Z1'):
 rows=load('showLow'+tag)['frame_hits'];assert len(rows)==57
 oc=load('showOcc'+tag)
 assert len(oc['rows'])==172 and len(oc['directions'])==120
 obs[tag]=[sum(bool(r)for r in rows.values()),sum(map(len,rows.values())),max(len(z)for r in rows.values()for z in r.values())]
 assert len(load(tag+'sections')['sections']['160'])==20
assert obs=={'Y5':[43,157,7],'Z1':[37,74,4]},obs
preview={}
for file in sorted((R/'Mapping').glob('*.glb')):
 b=file.read_bytes();magic,ver,l,n=struct.unpack_from('<4I',b)
 assert magic==0x46546c67 and ver==2 and len(b)==l
 nodes=[x['name']for x in json.loads(b[20:20+n])['nodes']]
 assert len(nodes)==2 and 'Y5'in nodes[0]and 'Z1'in nodes[1]
 preview[file.name]=nodes
assert len(preview)==8
with open(A/'衣裙坐起-子帧.csv','w',encoding='utf-8-sig',newline='')as f:
 w=csv.writer(f);w.writerow(['版本','帧','衣片','纵向总长变化 %','横向总长变化 %','最大边长比','含短边峰值'])
 for s in ['Y5','Z1']:
  for fr,x in sub[s].items():
   for n,g in x.items():
    w.writerow([s,fr,dict(Dress='白裙',安全裤='安全裤').get(n,{'0940':'外衣','0973':'安全裤'}.get(n)),*[round(g[k]*100,5) if k in g else '' for k in ['V','H']],g['max'],g['all']])
with open(A/'参考与本轮-整帧.csv','w',encoding='utf-8-sig',newline='')as f:
 w=csv.writer(f);w.writerow(['对象','帧','纵向长度比','横向长度比','P95','P05','峰值','拉伸影响面积占比','面片面积比'])
 for s,a in refs.items():
  for fr in range(172):w.writerow([s,fr,*[a[key][fr]for key in ['V','H','p95','p05','peak','excess','area']]])
receipt={'version':'V53.12-Z1','control':'V53.11-Y5','state':'waiting for user review','motion':'project test, no native game action','engine':'Blender 5.3.1','baseline_and_z1':db['blend'],'comparison':db['dif'],'subframe_samples_per_variant':459,'Y5_flags':load('Y5sub')['issues'],'Z1_flags':[],'waist_low':obs,'MCP':preview,'review_sha256':sha(next(D.glob('*.html')))}
(A/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),'utf8')
note="""基石少女  V53.12   /   Y5 与 Z1 复核数据

本包供复查。可编辑工程与离线复核页单独提供。当前等待确认，未进入 V54。
Mapping 内的 8 份 GLB 仅为已摆姿静态对照，左 Y5，右 Z1。可用 Blender 直接导入，工程动画在独立的 .blend 内。
Audit/receipt.json 记录两份 Blender 文件的 SHA-256、回读差异、预览帧号与子帧检查。
衣裙坐起-子帧.csv 以 F000 为参考，F130 至 F171 每 1/8 帧采样。以 % 记总长变化，正值为伸长。裙片最大边长比主列统计初始边中点低于 1080 mm、长度大于 1 mm 的边。含短边峰值统计该高度范围内全部边。安全裤按全件全部边统计。
参考与本轮-整帧.csv 取初始三角面心高度 845–1075 mm、横向距中线小于 245 mm 的窄带。各项为比值。Di、Do、Ds 依次为女管理员内衫、外套和贴腿层，Xo、Xs 为小刻外摆和短裤。Y5、Z1 后缀 i、o、s 为白裙、外衣、安全裤。拉伸影响面积占比按初始面积加权，任一初长大于 1 mm 的边伸长超 20% 即计入。小刻短裤个别窄边有异常峰值，优先比较 P95 和面积。
Y5sub 与 Z1sub 记录指定碰撞对检测，0610 与 0727 的数组表示应当保持连接的夹件接触。showOcc 为整帧可见性，showLow 为腰腹 57 时刻的低位补查。几何射线未模拟透明贴图或座椅遮挡。
四份 sections 为髋心相对坐标的实际切线段，单位 mm。x 为纵剖，z 为横剖。F144、150、157、160、165、170 各有 20 个切面，其他帧保留主剖面。
Tools 为本机项目的姿态修正数据、工程装配与校核源文件，依赖本机 D 盘先前版本目录及原始缓存。离线阅图和打开独立工程均不需要运行这些脚本。"""
files=[*sorted(A.glob('*.json')),*sorted(A.glob('*.csv')),*sorted((R/'Mapping').glob('*.glb'))]
files+=[R/'Tools'/k for k in 'b12.py master12.py poses12.py field.npy shorts.npy shorts.py readback.py eval12.py inspect12.py substrain.py gl12.py live12.py section12.py showLow.py showOcc.py ref12.py showFilm.py heat12.py heat12.txt profile12.py show12.py ui12.txt board.py'.split()]
out=D/'基石少女-V53.12-校核数据与MCP预览.zip'
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
 z.writestr('说明.txt',note.encode('utf-8-sig'))
 for f in files:z.write(f,f.relative_to(R).as_posix())
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 print(len(z.namelist()),out.stat().st_size,sha(out))

