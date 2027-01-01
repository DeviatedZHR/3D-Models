from pathlib import Path
import json,hashlib,csv,io,zipfile,struct,numpy as np
R=Path(__file__).resolve().parents[1];D=R/'Delivery';A=R/'Audit';T=R/'Tools'
def get(k):return json.loads((A/(k+'.json')).read_text('utf8'))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
log=(R/'Temp/checkglfinal.log').read_bytes()
gl=[json.loads(l) for l in log.decode('utf16' if log[:2]==b'\xff\xfe'else'utf8').splitlines()]
assert len(gl)==12 and len(set(x['path'] for x in gl))==12
for q in gl:
 f=Path(q['path']);assert f.resolve().parent==(R/'Mapping').resolve() and sha(f)==q['sha256']
 assert [m['source']for m in q['nodes']]==['Z1','A1']
 assert q['nodes'][0]['frame']==q['nodes'][1]['frame']
 q['path']=f.relative_to(R).as_posix()
(A/'glb13.json').write_text(json.dumps(gl,ensure_ascii=False,indent=1),'utf8')
ck=get('readback')
for name,h in ck['blend'].items():
 f=(R if '53.13' in name else R.parent/'V53.12')/'Blender'/name
 assert sha(f)==h
assert ck['dif']['body']==ck['dif']['control']==0
assert all(v in (0,'True')for a in ck['dif'].values() if type(a)==dict for v in a.values())
assert not get('A1')['issues'] and not get('Z1sub')['issues']
samp=[]
for n in ['A1sub','A1arm']:
 d=get(n);assert not d['issues'];samp+=d['rows']
assert len(set(x['frame']for x in samp))==len(samp)==522
assert min(min(x['zDress'],x['z0940'])for x in samp)>515
for n in ['Z1','A1','D','X']:
 s=get(n+'sections')['sections'];assert len(s)==27 and all(len(t)==20 for t in s.values())
stat=[['版本','帧','衣层','后幅平均折角_deg','后幅折角P95_deg','大于45度的共边长度占比','后幅边长比P95','后幅边长比峰值','后幅拉伸超20%面积占比','后幅最低点距座面_mm']]
for k,d in get('rear').items():
 for n,lab in [('Dress','白裙'),('0940','蓝外衣')]:
  for f,row in d[n].items():stat.append([k,f,lab]+[round(row[t],6)for t in ['creaseMean','crease95','sharp','p95','peak','excess','zmin']])
seat=[['版本','帧','白裙最低点_mm','外衣最低点_mm','≤1mm_cm²','≤2mm_cm²','≤3mm_cm²','≤5mm_cm²','≤10mm_cm²']]
for k,qs in get('seatframes').items():
 for q in qs:seat.append([k,q['frame'],*[round(h,6)for h in q['min']],*q['areas']])
oc=[['版本','采样','帧','仰看20°可见方位数','仰看35°可见方位数','仰看50°可见方位数','腰腹可见点峰值']]
for k in ['Z1','A1']:
 for n,m in [('showLow','坐起加密'),('showOcc','整帧')]:
  d=get(n+k);y=0
  for f,rows in d['rows'].items():
   a=np.array(rows)[-72:];b=(a if n=='showLow' else a[:,[1,6]]).sum(1)
   c=(b>0).reshape(3,24).sum(1);oc.append([k,m,f,*c,b.max()]);y+=sum(c)
  assert y==(0 if k=='A1' else (979 if n=='showLow' else 458))
sub=[['版本','帧','层','纵向总长偏差','横向总长偏差','有效边最大边长比','含短边最大边长比']]
for k,d in get('substrain').items():
 assert len(d)==329
 for f,row in d.items():
  for n,lab in [('Dress','白裙'),('0940','蓝外衣'),('0973','安全裤')]:
   m=row[n];sub.append([k,f,lab,m.get('V',''),m.get('H',''),m['max'],m['all']])
for name,rows in [('后幅折角与拉伸',stat),('落座逐子帧',seat),('腰腹遮挡',oc),('布面长度',sub)]:
 with (A/(name+'.csv')).open('w',encoding='utf-8-sig',newline='')as stream:csv.writer(stream).writerows(rows)
readme="""基石少女  /  V53.13  /  A1 待确认

对照为 V53.12-Z1。原工程与本次工程的 SHA-256 见 Audit/readback.json。工程和交互报告单独交付。
Blender 工程打开在 A1 坐稳帧，时间轴 0–171。00 与 01 对比穿衣效果，10 与 11 对比人体灰模。
离线复核页用桌面浏览器打开。先看内搭侧缘的透光标记，再看座面子帧、后幅折角、剖面和遮挡。可同步播放四个角色并切换骨架。

Mapping 包含 12 个独立静态 GLB。通过 Blender 的导入菜单逐个打开即可。左侧 Z1，右侧 A1。front13、stand13 为站姿正侧，inner13、upper13 隔离内搭，squat13 半蹲，back13 屈髋，contact13 落座，sitting13 与 rear13 坐稳，gray13 灰模，leaving13 与 rise13 展示起身。使用简化预览材质，真实衣层和连续驱动以 .blend 为准。

Audit 中文 CSV 可直接读取。长度单位为毫米，覆盖面积为平方厘米，比例按小数记录。布面长度中的正负号保留伸长与缩短。后幅按初始三角面重心 Y 大于 20、Z 低于 1050 选择，局部拉伸限原长大于 1 的边。座面以 Z 515 计算，取两层投影的并集。额外表格与剖面坐标保留在 JSON 中。ref12.json 沿用前期脚本命名，内含此次 A1 结果。
A1sub 与 A1arm 共检查 522 个时刻。Z1sub 采用上轮记录，含 459 个时刻。*_sections 的实际文件名为角色代号加 sections，每个有 27 帧、每帧 20 个切面。skin13final、skin13sub、skin13alpha 记录贴边距离与透光的独立检查。showOcc 和 showLow 各按同版同帧比较。全程与坐起专项存在重合，不相加。极低机位仍能看到安全裤。离散测试不保证所有动作和视角都完全没有穿模。
motion13 记录髋中点对齐后的 23 个关节及髋、膝、肘角误差。使用现有工程重定向动作。无游戏原生全身和独立衣骨动画。参考角色的外摆在此次测试中近似刚性。
Tools 归档此次建模参数、节点脚本和复核脚本。重算依赖本地 D 盘的历史工程与临时缓存，不是独立安装包。无需执行脚本即可查看 .blend、报告、GLB 和 CSV。
本轮停留在 V53.13，未进入 V54。
"""
(R/'使用说明.txt').write_text(readme,'utf-8-sig')
tools='b13.py master13.py back13.py back13.npy skin13.py skin13alt.npy skin13alt.npz waist13.py waist13fields.npz eval13.py inspect13.py arms13.py detailstat.py motion13.py substrain.py gl13.py live13.py show13.py showFilm.py showLow.py showOcc.py showVerify.py board.py seat13.py seatframes.py zone13.py ref13.py readback.py section13.py profile13.py skin13panel.py heat13.py heat13.txt ui13.txt detail13.py poster13.py package13.py'.split()
files=[R/'使用说明.txt',*sorted((R/'Mapping').glob('*.glb')),*sorted(A.glob('*.csv')),*[p for p in sorted(A.glob('*.json'))if '_gap_' not in p.name and p.stem not in ['skin13summary','waist13check','waist13low']],*[T/k for k in tools]]
receipt={'stage':'V53.13 A1','status':'待确认','v54':False,'blend':ck['blend'],'deliverables':{f.name:sha(f) for f in D.iterdir()if f.suffix in ['.html','.png']},'files':{f.relative_to(R).as_posix():sha(f)for f in files}}
(R/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=1),'utf8')
pack=D/'基石少女-V53.13-校核数据与MCP预览.zip'
with zipfile.ZipFile(pack,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5)as z:
 for f in files+[R/'receipt.json']:z.write(f,f.relative_to(R).as_posix())
with zipfile.ZipFile(pack)as z:
 assert z.testzip() is None and len(z.namelist())==len(files)+1
 assert all(hashlib.sha256(z.read(n)).hexdigest()==h for n,h in receipt['files'].items())
print('Verified',pack.name,pack.stat().st_size,'bytes',len(files)+1,'files',flush=True)

