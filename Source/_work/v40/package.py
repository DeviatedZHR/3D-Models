from pathlib import Path
import numpy as np,json,re,csv,shutil,hashlib,zipfile
p=Path(__file__).resolve().parent;u=p/'unity';r=p.parents[1]
names=["基石少女-V40-制作母版.blend","基石少女-V40-游戏运行版.blend","基石少女-V40-Unity导出包.zip","基石少女-V40-参考模型技术分析.html","基石少女-V40-游戏化改造验收.html","基石少女-V40-连续动作对照.mp4","基石少女-V40-Unity迁移说明.md","基石少女-V40-独立归档.zip"]
def read(n):return json.loads((p/(n+'.json')).read_text('utf8'))
def dump(f,d):f.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),'utf8')
def csvout(n,h,rows):
 with (u/n).open('w',newline='',encoding='utf-8-sig')as file:
  t=csv.writer(file);t.writerow(h);t.writerows(rows)
F=np.load(p/'fit.npz');R=read('round');clips=read('clips');profiles=read('shapes')
def cat(x):
 for pfx,job in [('Hair_','hair'),('Sleeve_','sleeve'),('Drape_','skirt'),('Silk_','neckwear'),('V36-','attachment'),('DEF-Finger','finger'),('DEF-clothes','cloth')]:
  if x.startswith(pfx):return job
 return 'body'
csvout('Skeleton.csv',['joint','parent','source_or_role','class','bind_X_m','bind_Y_m','bind_Z_m','length_m'],[['Root','','DEF-Spine.XY','motion',0,0,0,.08]]+[[k,b,k if i<83 else 'zonal translation',cat(k),*a[:3,3],x]for i,(k,b,a,x)in enumerate(zip(F['names'],F['par'],F['rest'],F['length']))])
dump(u/'BindMatrices.json',dict(space='Blender Z-up, metres, rows, rest',bones=dict(zip(F['names'].tolist(),F['rest'].tolist()))))
sv=read('survey');mesh=read('mesh')
csvout('Geometry.csv',['Game','source','vertices','triangles','shape_count','source_material','UV'],[[n,sv[int(i)]['n'],v,t,len(profiles.get(n,[])),' / '.join(x or '' for x in mat) if i!='12'else '34 · 轮廓 · 颏缘',' / '.join(uv)]for i,(n,v,t,mat,uv)in mesh.items()])
tab=[];shape=[]
for n,keys in profiles.items():
 i=str(int(n[5:]))
 for k,c in zip(keys,F[i+'c']):
  shape.append([n,k,'signed corrective'if k.startswith('Fit_')else 'expression',min(c),max(c)])
  if np.max(abs(c))>1.e-5:tab.append(dict(renderer=n,key=k,percent=(np.asarray(c,dtype=float)*100).round(6).tolist()))
csvout('Shapes.csv',['renderer','channel','role','min','max'],shape)
dump(u/'MorphCurves.json',dict(fps=24,start=701,clips=[dict(name=k,first=v['start'],last=v['end'])for k,v in clips.items()],tracks=tab))
for name in ('Editor','Shaders','Credits','Validation'):(u/name).mkdir(exist_ok=True)
for f in (p.parent/'v385/data').rglob('*'):
 if f.suffix.lower() in ('.txt','.md'):shutil.copyfile(f,u/'Credits'/(f.parent.name+'_'+f.name))
shutil.copyfile(next((r/'References/Keystone_MMD_Original').rglob('README_使用说明.txt')),u/'Credits/PMX_Readme.txt')
for src,dst in [(p/'KeystoneClips.cs',u/'Editor/KeystoneClips.cs'),(p/'KeystoneFace.hlsl',u/'Shaders/KeystoneFace.hlsl')]:shutil.copyfile(src,dst)
for nm in ['round','clips','weights','fit','lod','independent']:shutil.copyfile(p/(nm+'.json'),u/'Validation'/(nm+'.json'))
(u/'Credits/Readme.txt').write_text('基石少女 · 本地个人学习研究限定。禁止公开发布、转售、训练或单独分发源素材。白毛少女 PMX 原作者 宁嗲我叫那路多，须保留原条款。女管理员模型与纹理归《明日方舟：终末地》鹰角网络及相关权利人，另见 Textures/FaceSDF-Credit.txt。动捕参考 Bandai Namco Research Motion Dataset、CMU Graphics Lab Motion Capture Database、HOLD，授权条款和上游链接见本目录。','utf8')
doc=(p/'ref/Migration.md').read_text('utf8')
doc=re.sub('K([1-5][0-9])',lambda m:'K%02d'%(int(m[1])-(4 if int(m[1])<50 else 3)),doc)
doc=doc.replace('K10–23','K10–19').replace('K20–29','K20–25').replace('K47–52','K47–49').replace('K41–47','K41–43')
doc=re.sub(r'\*\*核查两个自动分类边界.*','**人工校正。** K44 为肩章银白绣线，使用非金属底。K55、K56 两排牙釉色均为 fcebe0。K36 指环的深蓝底需检查金属边。K46 为下颌背面描边材质，原生 FBX 的低 Alpha 只作降级占位。Unity 内用正面剔除和背面专色恢复轮廓，禁止作不透明肤色覆盖。',doc)
doc+="""

## 6　随包工具与验证边界

- 导出工具使用 Blender 5.3.1。场景 Forward −Z、Up Y，骨主轴 X、副轴 −Y。回读用标准 FBX 导入器默认方向，禁用自动朝向、额外叶骨和强连子骨，动画偏移 0。回读手腕 +X 对应制作骨 +Y。不要在导出时预三角化形态网格，该选项在本次软件环境中曾冻结衣物曲线。
- 角色绑定与所有独立片段采用一致的 A 姿态参考。独立 FBX 仅含骨骼动画。选择包内 MorphCurves.json，测试 Tools → Keystone → Build clips from selected MorphCurves。Editor/KeystoneClips.cs 在 Assets 下生成独立 .anim，按模型路径和同名形态写入百分比。先关闭压缩与 Optimize Game Objects，保留一致层级。路径或时长不匹配会终止并提示。两个 HOLD 动作不加载主片修正。此工具尚未经 Unity 编译和验证。
- HoldShuffle 为无主片修正的纯骨架迁移。HoldCloth 在同段独立运动上重新求解衣片 XPBD 并拟合分区骨。后者改善部分右手和袖口区域，左手与裙襟仍有退步，只作实验分支。两条都不能证明实时接触已可用。
- Shaders/KeystoneFace.hlsl 为可选光照函数。线性采样、头部基向量和阴影分区由目标 Shader 传入，默认母版保留原光照。本包没有声称包含完整的 URP 材质或可直接发布的 Prefab。
- Validation/round.json 的 mesh 行依次为顶点、原三角面、导入三角面、静态最大偏差毫米、UV 最大差或异长时的角点集合差数、权重最大差、两版形态数、名称差集、最大影响数。frames 行依次为 RMS 毫米、最大毫米、最差网格、Root 毫米偏差。clips.json 为八段实读。weights.json 为四权重单因子试验。所有实测均在 Blender 内完成。
- 许可见 Credits 和 Textures/FaceSDF-Credit.txt。仅供个人非商业学习与本地研究，不得再分发。
"""
(u/names[6]).write_text(doc,'utf8')
if not (r/names[6]).exists():shutil.copyfile(u/names[6],r/names[6])
files=sorted(f for f in u.rglob('*')if f.is_file() and f.name not in ['SHA256.txt','Axis.fbx'])
assert (u/'SourceShapes.csv')in files
(u/'SHA256.txt').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.relative_to(u).as_posix()+'\n'for f in files),'utf8')
with zipfile.ZipFile(r/names[2],'x',compression=zipfile.ZIP_DEFLATED,compresslevel=3)as z:
 for f in files+[u/'SHA256.txt']:z.write(f,'Keystone/'+f.relative_to(u).as_posix())
with zipfile.ZipFile(r/names[2])as z:assert not z.testzip();print(len(z.namelist()),(r/names[2]).stat().st_size)

