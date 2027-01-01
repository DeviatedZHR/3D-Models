from trace import *
from html import escape as esc
import base64, re
tags='PFES'; labels=dict(zip(tags,['佩丽卡','女管理员','基石少女 E','祀 · LOD0']))
d={k:rd(k)for k in tags};w={k:rd('weights'+k)for k in tags};q={k:rd('poke'+k)for k in 'PF'}
out=[];put=out.append
def tbl(head,rows):
 put('<div class="scroll"><table><thead><tr>'+''.join('<th>'+esc(x)+'</th>'for x in head.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+esc(str(x))+'</td>'for x in row)+'</tr>'for row in rows)+'</tbody></table></div>')
def text(a):put('<p>'+a+'</p>')
def h(a):put('<h3>'+a+'</h3>')
def det(a):put('<details><summary>'+a+'</summary>')
def end():put('</details>')
def imgs(names,width):
 put('<div class="imgs" style="--n:'+str(width)+'">')
 for label,f in names:
  put('<figure><img loading="lazy" alt="'+esc(label)+'" src="data:image/png;base64,'+base64.b64encode((p/(f+'.png')).read_bytes()).decode()+'"><figcaption>'+esc(label)+'</figcaption></figure>')
 put('</div>')
put("""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>基石少女 V40 · 参考模型技术分析</title>
<style>
:root{--n:3;--ink:#172741;--p:#1655b0;--b:#d9e3ee;--sub:#485f78}*{box-sizing:border-box}body{margin:0;background:#f0f4fa;font:16px/1.75 "Segoe UI","Microsoft YaHei",sans-serif;color:var(--ink)}
main,header{width:min(1240px,95%);margin:auto}header,section{padding:clamp(17px,3.4vw,50px);margin:24px 0;background:white;border-radius:16px}
header{width:100%;background:#13263f;color:#f9fbff}header p{color:#d3e6fb;max-width:870px}h1{margin:10px 0 0;font-size:clamp(26px,4vw,46px);line-height:1.25}h2{margin:0 0 18px;line-height:1.4}h3{margin:1.6em 0 .4em}small{letter-spacing:2px;color:#91def2}p{margin:.6em 0 1em}a{color:var(--p);text-decoration:none;font-weight:600;margin:6px 16px 6px 0;display:inline-block}nav{text-align:center}
.imgs{display:grid;gap:6px;grid-template-columns:repeat(var(--n),minmax(0,1fr));margin:20px 0}
figure{margin:0}img{display:block;width:100%;border-radius:6px;background:#edf1f9}figcaption{color:var(--sub);font-size:14px;font-weight:600;padding:5px 0}
.scroll{overflow:auto;margin:14px 0 22px}table{width:100%;border-collapse:collapse;font-size:14px;font-variant-numeric:tabular-nums;text-align:left;line-height:1.6}th,td{padding:8px 10px;border-bottom:1px solid var(--b)}th{white-space:nowrap;color:#165397;background:#eef4fd}td{overflow-wrap:anywhere}summary{cursor:pointer;font-weight:600;color:var(--p);padding:8px 0}details{margin:10px 0}aside{border-left:4px solid #358798;padding:14px 20px;background:#eef8fb;margin:20px 0}
code{font-size:.91em;word-break:break-word}footer{padding:20px 0 42px;color:var(--sub)}@media(max-width:720px){.imgs{overflow:auto;grid-template-columns:repeat(var(--n),minmax(225px,1fr))}table{min-width:660px}}@media print{body{background:#fff}section{padding:10px 0;break-before:page}table{font-size:10px}figcaption{font-size:11px}.scroll{overflow:visible}details{display:none}.imgs{break-inside:avoid}}
</style><main><header><small>KEYSTONE　/　V40　·　REFERENCE STUDY</small>
<h1>基石少女 · 参考模型技术分析</h1>
<p>从真实蒙皮、约束和输出节点出发，判断哪些结构适合转入实时角色。以 V39.6 最终 E 为唯一角色底稿，两份完整参考工程提供绑定与材质样本，祀仅补充几何参照。</p></header>
<nav><a href="#face">面部光照试验</a><a href="#rig">双骨架与权重</a><a href="#hair">发束分区</a><a href="#cloth">衣装</a><a href="#sh">着色通道</a><a href="#src">数据与复测</a></nav>
<section id="face"><h2>01　先验证同一张脸能否使用参考 SDF</h2>
<p>女管理员与基石少女的基础脸有 2,537 顶点、3,902 个三角面。按原有顺序逐项核对面角顶点索引、UV0 浮点值和同名变形组权重，三个摘要均一致。可以直接测试相同的光照遮罩，无需重塑眼眶或重排 UV。旧脸与新脸的材质槽、表情和表面起伏仍须独立看待。</p>
<aside><b>建议保留原方案，并把局部分区替换作为 URP 对照候选。</b> 直接把第二层阴影乘在现有肤色上，会强化鼻侧色块和背光脸颊。只替换部分亮区判定，能保留鼻梁、眼窝和嘴角原有层次，左右转光时也能看到方向性。这里的三栏是同一 E 工程的着色实验，和游戏化验收中的母版、运行版、FBX 三组分开编号。</aside>""")
for i,(az,cam)in enumerate([(-67,0),(67,0),(0,0),(92,37),(-53,-37)]):
 h('主光 '+str(az)+'°　·　相机 '+str(cam)+'°')
 imgs([(lab,t+str(i))for t,lab in zip('ABC',['原有肤色分区','全脸叠乘 · 对照','局部分区替换 · 候选'])],3)
det('展开同机位脸颊局部检查')
try:
 from PIL import Image
 import numpy as np
 rows=[]
 for i in range(3):
  A,B,C=[np.array(Image.open(p/(k+str(i)+'.png')).convert('RGB'),dtype=float)[314:370,184:317]for k in 'ABC']
  calc=lambda v:'%.3f / %.0f'%(np.mean(np.max(abs(v-A),axis=-1)),np.max(abs(v-A)))
  rows.append([['−67°','+67°','正光'][i],calc(B),calc(C)])
 tbl('正面镜头|叠乘相对原型 · 均值 / 峰值|替换相对原型 · 均值 / 峰值',rows)
 text('取原始 PNG 上横向 [184,317)、纵向 [314,370) 的固定鼻颊区域，计算每像素 RGB 绝对变化的最大通道，再取区域均值和峰值。单位为 8 位编码值。结果只用于判断侧光是否起效、正光是否保持，不能替代视觉审查。')
except ImportError:text('需要 Pillow 和 NumPy 才能重新计算该局部数值。')
end()
text('正面光下保留原来的双眼和下颌关系。光从侧后方进入时，候选方案的鼻旁与脸颊仍有偏亮的小块。正中光向和强顶光还需动态转头测试。此处只改面部材质，未把参考工程的发色或眼睛材质套到角色身上。')
det('展开试验设置、计算方法及已确认的共同数据')
text('Blender 5.3.1，Cycles 8 采样与 OpenImageDenoise，Standard，曝光 0，Gamma 1，4 次反弹。固定第 1 帧，正交宽度参数 0.316 m，502 × 550，保留场景其余灯和世界环境。仅旋转主光，仰角约 23.5°，禁用运动模糊与合成。每排共享角色、镜头与灯光。')
text('实测主光局部向量取自 V37 的头部光向驱动。令 θ = atan2(|X|, −Y) / π，分别读取 UV0 和镜像 U 的 (R+G)/2，以 saturate(0.5+11X) 交叉过渡得到 q。亮度判定 L = 1 − 1/(1+exp(21(q−θ)))。叠乘版在发光分支以阴影色 (0.76, 0.665, 0.74) 再次调色。替换版在原眼窝与颊面组的 31 号节点之后，将原来的光向判定向 L 插值，最大比例 0.67 × smoothstep(0.012,0.11,|U−0.5|)，中轴保留原有鼻梁分区。参数针对这张脸的 UV 与坐标系。')
rows=[]
for k in 'FE':
 m=d[k]['mesh']['S_actor_endminf_face_01_lod0'];z=rd('zones'+k)['face']
 rows.append([labels[k],m['v'],m['t'],len(m['mats']),m['top'][:16],m['uv'][0][1][:16],z['h'][:16]])
tbl('样本|顶点|三角面|材质槽|面角索引|UV0|权重矩阵',rows)
text('显示 SHA-256 前 16 位。权重矩阵按顶点及有效同名骨组字典序取原始 float32。光照图取自女管理员打包的 T_actor_common_female_face_01_SDF.png.001，1024²，Non-Color。渲染在内存副本完成，参考文件及 E 原件均未另存覆盖。')
end()
put('</section><section id="rig"><h2>02　骨架的层级、蒙皮与关节变形</h2>')
rows=[]
for k in 'PFE':
 for a,b in w[k]['rigs'].items():
  bones=d[k]['rig'][a]['bones']
  rows.append([labels[k],a,b['n'],b['deform'],len(w[k]['defms'][a]),len({g for n,r in w[k]['wl'].items()if not d[k]['mesh'][n]['hide']for g in r['groups']if g in w[k]['defms'][a]}),sum(n.startswith(('IK-','FK-')) for n in bones),sum(n.startswith('STR-')for n in bones),b['cnt'],b['drv']])
tbl('样本|骨架对象|全部骨|可变形|含隐藏实权重|排隐藏实权重|IK/FK 前缀|STR 前缀|骨约束|对象驱动',rows)
text('实权重要求视口开启的 Armature 指向对应骨架，骨允许变形且同名顶点组至少一处权重大于 0.00001。IK/FK 与 STR 仅列命名前缀作为检索入口。骨骼能否简化还取决于约束、父空间、驱动、挂点和动画回读。')
text('佩丽卡和女管理员的头部骨架对象都没有普通父对象，通过权重 1 的 Child Of 跟随身体 DEF-Head。根部空间还经过 STR-Head、Head 和 FK-Head。基石少女沿用双架，女管理员与 E 的面网格均保留身体和头部两个变形器。E 的身体骨架多 19 根，头架总数不变。')
text('E 的身体实权重骨从计入历史网格时的 106 根降至排除隐藏网格后的 74 根，头部均为 53 根。32 根差额来自隐藏的原女管理员头发网格。E 当前银发对象以骨父级随动，不能把原发骨直接计为在用。这里按 hide_render 标志分开核对，未将对象父级挂点计入直接蒙皮。')
text('面网格有 90 个顶点未检出正值变形组，单顶点最多 19 组。先核实这些顶点的对象空间随动，再设置头部兜底。若合并双架，须把头架 Child Of 的世界变换烘入统一父级，避免重复乘头部偏移。四影响上限需要单独测试眼尾和唇角。')
h('同一控制量，观察真实求值响应')
rows=[]
for k in 'PF':
 for n,a in q[k]['tests'].items():
  t=a['delta'];m=max((m for m in t if m!='artic'),key=lambda m:t[m][2]);r=t[m]
  rows.append([labels[k],n.replace('#0',' · 位移').replace('#',' · '),'/'.join('%.1f'%x for x in t['artic'][1:5]),re.sub('S_actor_.*?_(.*)_lod0',r'\1',m) if r[2] else '—',r[1],round(r[2],2)])
tbl('样本|独立扰动|上臂 / 前臂 / 腕 / 食指根位移 mm|最大响应网格|移动点|峰值 mm',rows)
text('第 1 帧逐项扰动控制骨局部基变换后，读取依赖图求值网格和关节坐标，再复位。腕位移为局部 Z 方向 170 mm，旋转以度计。移动点指最大响应网格内超过 0.1 mm 的求值点，含描边层。腕转时手腕轴心基本不动，指根随手转。前臂 FK 在当前 IK 状态下的响应与直接转动食指不同。发束或衣片转动的位移反映力臂，不足以反推出材料刚度。')
h('肩到指尖的传递')
text('参考绑定中 FK-Shoulder.L 以 Copy Transforms 接收 ShoulderStickyTarget.L。上臂两段各 14 个 B-Bone 段，前臂两段各 12 段，STR 控制链连接肘、腕并通过 Stretch To 调整方向。驱动读取轴向与横向缩放比例改变弯曲。普通 FBX 直骨不能直接表达这一整套段内插值。应在导出前采样旋前、屈肘和举臂，检查扭转分摊，再决定辅助骨或局部纠正形态。')
det('查看肩、上臂、前臂、腕与五指的有效权重')
rows=[]
for k in 'PFE':
 for n,v in w[k]['wl'].items():
  for g,mass,cnt,over,peak in v['weights']:
   if not d[k]['mesh'][n]['hide'] and g.endswith('.L')and re.search('Shoulder|Clav|Forearm|UpperArm|Wrist|Finger_|Thumb',g):
    rows.append([labels[k],n,g,cnt,over,mass,round(peak,3)])
tbl('角色|原网格|左侧变形骨|正值点|大于 0.5|归一权重总和|峰值',rows)
end()
put('</section><section id="hair"><h2>03　发束从固定区到自由端</h2>')
text('在原始静置顶点上按专用发骨权重着色。正、侧、后视图中每条控制链使用独立色相。斜视图用蓝色表示头部跟随，用琥珀色表示发骨占优。为辨认根部，只显示头、发及部分身体和衣物网格，未应用原材质、描边或动作。')
for k in 'PF':
 hair=next(v for n,v in w[k]['parts'].items()if n.startswith('hair '))
 h(labels[k]+'　·　'+str(hair['n'])+' 根发骨 / '+str(len(hair['chains']))+' 条控制链')
 imgs([(lab,'zones'+k+az)for lab,az in zip(['正面','侧面','背面','专用发骨总权重'],['0','90','180','-40'])],4)
 text('同一头发网格中，专用发骨总权重低于 5% 的顶点有 {:,} 个，过渡带 {:,} 个，达到 95% 的有 {:,} 个。'.format(*hair['anchors']))
 det('查看每条链的空间走向、分段长度和蒙皮渐变')
 rows=[]
 for g,x in sorted(hair['chains'].items()):
  fmt=lambda y:'/'.join(str(round(j,1))for j in y)
  val=lambda i:' / '.join('—'if t[i]==None else f'{100*t[i]:.0f}%' for t in x['parts'])
  rows.append([g,fmt(x['root']),fmt(x['end']),fmt(x['length']),x['L'],val(1),val(2)])
 tbl('起始控制骨|起点 XYZ mm|终点 XYZ mm|各节 mm|总长|根 / 中 / 梢 发骨占比|末骨占比',rows)
 text('按 DEF 骨父级回溯控制链。在链占全部专用发权重超过 49% 的顶点内，沿首尾连线投影分三段，统计总发骨权重和末骨权重均值。长度取静置骨段之和，方向以 −Y 为前，Z 为上。混合带可入选两组，空组记作破折号。')
 end()
text('佩丽卡短刘海分三链，每链两段，中央约 82 mm。后方三条长发链各三段，长度约 271 至 283 mm。鬓边三条不等长的链中最长约 316 mm。女管理员的 a 至 c 三条短链各三段，d 和 e 贴脸各四段，f 和 g 为两侧，h 至 k 覆盖后脑和颈后。即使名字都带 .L，也存在横跨两侧的实际权重，不能按后缀镜像复制。')
text('两份工程的发束控制链向上跟随身体 DEF-Head。相同的 9° 根部扰动，佩丽卡前后发峰值约 13 和 45 mm，女管理员约 14 和 24 mm。所查层级没有给出可验证的游戏弹簧刚度或碰撞半径，不能把不同位移解释为不同刚度。')
put('<aside><b>银发适配设计，供运行骨架对照。</b> E 的银发主体和额角内衬分别有 18,656 和 8,280 个控制点，165 和 9 个非基础形态。两者以骨父级跟随 DEF-Head。银发 · 22 耳后流弧处于隐藏状态，不应重复导入。耳侧分区需从当前可见主体中划分。可先试三条二段短刘海，两条三段贴脸束，两条二段耳侧束和三条三段后颈束，合计 25 根。头顶与内衬随头，刘海根部锁定，末梢的活动范围由眼睑间隙限制。后颈束优先碰颈部胶囊及锁骨到上臂的肩部胶囊。长束先试较软末段和较强阻尼，短束收紧摆角。以上为结构建议，实际生成数与回读偏差以游戏化验收为准。</aside>')
put('</section><section id="cloth"><h2>04　衣装从安装点开始分层</h2>')
rows=[]
for k in 'PF':
 for l,v in w[k]['parts'].items():
  typ,o=l.split(' | ')
  if typ=='hair':continue
  rows.append([labels[k],o.split('_lod0')[0][-8:],typ,v['n'],len(v['chains']),*v['anchors']])
tbl('参考|网格|骨组|有效骨|本件链数|低于 5%|过渡带|至少 95%',rows)
det('可见 PMX 移植衣件的真实变形组')
rows=[]
for n,m in d['E']['mesh'].items():
 if m['hide']or not n.startswith(('31 ·','35 · 肩缝','视频补件')):continue
 a=w['E']['wl'].get(n,{})
 t=sorted(a.get('weights',[]),key=lambda x:-x[1])
 rows.append([n,m['v'],len(m['uv']),len(m['mats']),len(t),' ｜ '.join(g+' '+'%.1f%%'%(100*v/max(1,m['v']))for g,v,*_ in t[:4])or (d['E']['objects'][n][3]or'检查父级')])
tbl('对象|点|UV|槽|正权重组|前四组平均权重或挂点',rows)
text('以 V39.6 的 31 系衣件及补缝、肩章为样本。在全件顶点上统计各组平均值，实际影响需结合局部覆盖面积判断。')
end()
text('统计口径为该网格所有顶点对当前专项骨组的归一化权重和。低于 5% 还包括网格中不属于该衣片的区域。佩丽卡的袖部 P-sleeve 通过 Armature 约束接 DEF-UpperArm_2，弹性件和飘带另成链。女管理员披风在 cloth_01 上由 5 条各 6 段的链驱动，P-clothes_pifeng 根部通过 Armature 约束接 DEF-Chest。cloth_02 复用其中 29 根，两行不能相加。')
h('映射到原 PMX 衣装')
tbl('部件|随动与半柔区|允许变形的范围',[
['阔袖与袖口','前臂主导，肘侧渐变，拇指不参与','袖筒局部压缩和轻摆，袖箍维持截面，独立转拇指验证'],
['长袖与白内袖','锁骨、上臂、前臂依次过渡','沿手肘内侧压缩，内袖最低限度接受腕部扭转'],
['钴蓝外套','胸、腰、骨盆提供锚点','前襟受手掌及阔袖接触，限制法向穿入，允许切向滑动'],
['内裙与侧裙','腰头固定，髋部随动','参考原 PMX 六链分扇，坐下时由大腿胶囊与曲髋修正共同支撑'],
['领巾与蓝缎','固定在胸扣，分离带尾','短链弯曲，胸口限位，压缩时保留纹样'],
['后腰与光羽','连接件刚性随骨盆','独立链按长度调整惯性，透明边保持原始 UV'],
['金属扣与星饰','单安装点加刚性局部变换','不得让软布渐变权重压扁金属件']])
text('先按人体动作求值，叠加关节与贴身衣物局部纠正，再计算自由端和碰撞。此设计保留动作幅度，不要求重放历史片段缓存。')
put('</section><section id="sh"><h2>05　从活动材质输出反查贴图</h2>')
text('沿实际材质的活动输出按插口反向遍历到嵌套组内部，再由组输入返回对应实例。表中可达表示连线存在，常量混合、雨天开关和自定义着色器仍可能使某分支贡献为零。这里记录的是本地 Blender 工程可见实现，未验证原游戏运行时着色器。')
nodes=[];paths=[];graphs={}
for k,alias in [('P','pelica'),('F','endminf')]:
 for part in ['cloth','face','hair','iris','brow']:
  m='M_actor_'+alias+'_'+part+'_01'
  g=Graph(d[k],m);graphs[m]=g
  tops=[(c,t)for c,t in g.ct.items()if len(c)==1 and 'PBRToon'in t]
  cnt=sum(len(g.tree(c))for c,t in tops)
  top_imgs=list(dict.fromkeys(x.get('image') for key,x in g.seen.items() if not key[0]and x.get('image')))
  nodes.append([labels[k],part,', '.join(t.split('Endfield_')[-1]for c,t in tops),cnt,len(g.seen),', '.join(i.replace('T_actor_'+alias+'_','')for i in top_imgs)])
  for key,x in g.seen.items():
   if not ((x['type']=='GROUP_INPUT'and len(key[0])==1 and x['o'][key[2]][0].startswith('_'))or x.get('image')):continue
   path=g.paths(key,5)
   im=x.get('image')
   if im:
    a=d[k]['img'][im];info=str(a[1])+' / '+a[2];lab=im+' / '+x['o'][key[2]][0]
   else:
    lab=x['o'][key[2]][0];info='节点组输入'
   paths.append([labels[k]+' / '+part,lab,info,' → '.join(path[0])if path else '—'])
tbl('参考|样本 01|可达主节点组|组内节点|可达插口状态|顶层实际取样',nodes)
text('女管理员主脸实际输出走 PBRToonBaseFace.001。同名无后缀的悬空节点不参与此次分析。表中的插口状态以组实例、节点、输出槽联合去重，包含组输入桥接，不能作为 GPU 指令数。')
h('衣物、头发与面部使用不同的打包方式')
tbl('取样|实际接线和色彩解释|迁移时需要保留的差异',[
['衣装 D','sRGB 的 RGB 与底色相乘，进入漫反射及 ComputeFresnel0。Alpha 一路参与透明混合，另一路参与遮蔽选择。','不可用纹理 Alpha 直接推断整件衣服透明。'],
['衣装 N','Non-Color 的 XY 送入 DecodeNormalAndBumpNWS，再进入法线贴图。女管理员还连接低分辨率分支。','按真实切线空间验证绿色分量和法线强度。'],
['衣装 P','Non-Color。R 调节 metallic 的混合，B 与 D.A 选择遮蔽输入，A 经混合后按 1−smoothness 转粗糙度。两份主衣装样本未追到 G 的单独有效分量输出。','不可套用通用 ORM 顺序。PMX 底色也不能充当该图。'],
['衣装 E','佩丽卡 cloth_01 实际图像属性为 sRGB，虽组插口标有非色彩，RGB 经乘色后加到颜色链。女管理员同一衣装样本未接这张图。','记录解码差异，不能把所有 E 图作为无条件自发光。'],
['银发 D / HN','D 为 sRGB，Alpha 经 Maximum 后参与混色。佩丽卡 HN 和女管理员 N 接同一种 Non-Color 解码。RG 提供第一组法线，另一路以 Alpha 作为 Y，参与叉积和归一化。','保留第二方向信号，普通 RG 法线压缩会丢失 Alpha。'],
['银发 P','R 控制送入叉积的方向混合，G 进入高光乘法，B 参与直接遮蔽，A 为另一条亮部乘加支路。','头发有独立方向基，不能沿用布料的 P.A 解释。'],
['脸 D 与 SDF','D 的 RGB 参与底色和 F0，A 进入调色混合。SDF 为组内 Non-Color 图，R 与 G 求均值。','独立提供头坐标和局部光向。避免对同一块阴影先烘焙再叠乘。'],
['眉睫','PBRToonBaseBrow 取面部 D 的 RGB，结合头向与限幅，输出独立发光分支。','保留 E 的眉、睑、睫缘材质槽和表情驱动。']])
h('面部、眼睛与轮廓的内部计算')
text('PBRToonBaseFace.001 内的 calculateAngel.002 从 LightDirection 中去除 headUp 分量，向 headRight、负 headForward 投影，再用 atan2 求归一化角 t。根据侧向符号切换 U 与 1−U，使用 1−|t| 和偏置 0.1 调节阈值。组内 233 号图像的 R、G 通过 194、143、147 等节点求均值，150 号 SigmoidSharp.001 形成软过渡。该分区与下颌遮罩、查色表及附加阴影共同参与调色。前文的 E 试验另按角色自己的光向约定标定，未直接复制整套材质。')
text('虹膜组以眼睛 D 为底，佩丽卡还接 Alpha，女管理员这个样本只接 RGB。头向因子进入约 0.5 至 1 的限幅支路。视角相关的反射沿法线变换、缩放和偏移后采样 MatCap05。另一张 MatCap07 的矢量口无输入，不能把两层都解释为严格跟随眼球的物理反射。E 应把瞳芯、虹膜和视角高光分开，复核眨眼遮挡。')
text('头发方向基后接 GGX、Schlick 和边缘明暗调色等分支。日光方向传递或 FemEndmin SunVec 提供 LightDirection，脸方向向量提供 headForward、headRight、headUp 等属性。平滑描边几何节点使用额外属性及 UV，反转面并偏移后合并。头发和脸还要分别检查实体化与阴影代理，避免将预览轮廓壳当作角色第二层身体。Shader Info、Screenspace Info 等非标准节点在此环境下未验证完整着色。')
det('查看从活动输出可达的贴图、解码和下游路径样本')
text('每个输入或图像输出槽列出一条下游路径的前五个计算节点。包含组内部使用的纹理以及有默认值的组端口。下游存在多支路时，以存档中的原图连接表为准。')
tbl('作用域|图像或组端口|载入设置|下游计算',paths);end()
put('</section><section id="src"><h2>06　范围、原始数据与复测</h2>')
rows=[]
for k in tags:
 a=d[k];M=a['mesh'];sub=[m for n,m in M.items()if not n.startswith('WGT')and '_lod5'not in n]
 rows.append([labels[k],a['file'],len(sub),sum(m['t']for m in sub),sum(bool(m['cn'])for m in sub),len(w[k]['wl']),len(a['mat']),len(a['img'])])
tbl('样本|读取文件|网格|原始三角面|有自定法线|含实权重|节点材质|图像块',rows)
rows=[]
for k in tags:
 M=d[k]['mesh'];sub=[m for n,m in M.items()if not n.startswith('WGT')and '_lod5'not in n and not m['hide']]
 rows.append([labels[k],len(sub),sum(m['t']for m in sub),sum(bool(m['cn'])for m in sub),sum(not M[n]['hide'] for n in w[k]['wl']), len(set(n for m in sub for n in m['mats'] if n))])
tbl('排除隐藏对象|网格|原始三角面|有自定法线|含实权重|引用的材质槽名去重',rows)
text('以上为读取场景中源数据网格，剔除 WGT 开头与 _lod5 控制展示对象，第一表包含隐藏、副本和辅助遮蔽物，第二表仅额外排除对象级 hide_render 标志。原始三角面取自细分和几何节点之前，不能当作最终显示面数。材质和图像按文件内数据块计数，包含未分配和历史数据。')
text('祀的 LOD0 工程有 23 个网格，未发现骨架。单独的头发网格 19,919 个三角面，脸 4,292 个，眉睫与虹膜独立。抽查肤色、眉睫和衣片，活动链由 D 贴图接 Principled BSDF。可以比较几何分区、UV 和自定义法线，不能用它推断动态骨数量。')
det('网格级核对表及输入文件指纹')
rows=[]
for k in tags:
 for n,m in d[k]['mesh'].items():
  if n.startswith('WGT')or '_lod5'in n:continue
  wt=w[k]['wl'].get(n,{})
  rows.append([labels[k],n,'隐藏'if m['hide']else'—',m['v'],m['t'],len(m['uv']),len(m['mats']),max(0,len(m['keys'])-1),len(wt.get('groups',[])),wt.get('err4','—')])
tbl('样本|对象|渲染排除|点|三角面|UV|槽|非基形态|权重组|四影响最大弃重',rows)
text('弃重是每点全部有效组归一化后，前四项之外的最大权重和。含双架的网格需再检查实际变形器顺序。本指标不等价于空间误差。')
tbl('输入文件|SHA-256',[[d[k]['file'],d[k]['sha256']]for k in tags]);end()
text('离线检查使用 Blender 5.3.1，启动时禁用自动执行和联网，打开文件时禁用脚本。两份 rig 参考的 cloudrig.py 未运行。头架 Jaw 约束驱动存在求值警告，不把相关结果视作完整原作者环境中的表现。没有运行 Unity 或原游戏来验证本页结论。')
text('复测脚本与 JSON 记录在归档的 ref 目录。按顺序运行 survey.py（参数 PFSE）、weights.py、poke.py、zones.py、sample.py、render.py，再用独立 Python 运行 report.py。trace.py 记录插口追踪逻辑，face_sdf.py 记录替换节点和参数。若参考工程不在原目录，在 survey.py 顶部设置四个本地输入路径。查看本报告无需外部图片或网络。')
put('</section><footer>个人非商业学习与本地研究专用。原作《明日方舟：终末地》及相关资产权利归鹰角网络和相应权利人。参考工程保留其原署名，路径中有令吾05、新杨XIYAG、MiZiZZz 等线索，不能据此确认每一份节点或图片的独立作者。基石少女原 PMX 服装由宁嗲我叫那路多制作。请勿公开分发参考模型、纹理或衍生资产。</footer></main></html>')
(p/'index.html').write_text(''.join(out),'utf8')
(p/'paths.json').write_text(json.dumps(paths,ensure_ascii=False,indent=1),'utf8')
print('DONE',len(out),len(paths),len(''.join(out)))
