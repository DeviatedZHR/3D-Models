"""Assemble a standalone HTML fragment for the costume review. No external scripts or assets."""
from pathlib import Path
import json,hashlib
from html import escape
R=Path(__file__).resolve().parent
def read(key):
 return json.loads((R/(key+'.json')).read_text('utf8'))
def table(header,rows):
 def row(tag,items):return '<tr>'+''.join('<'+tag+'>'+str(i)+'</'+tag+'>'for i in items)+'</tr>'
 return '<div style="overflow-x:auto"><table><thead>'+row("th",header)+'</thead><tbody>'+''.join(row('td',r)for r in rows)+'</tbody></table></div>'
def colored(txt):return '<b style="color:#0b7162">'+txt+'</b>'
data=read('pmx_slots');dnet=read('D_network');reference=read('reference_UV');ch=read('channel_check');nt=read('normal_links')
assert not dnet['cmb_name_markers']
assert 'DecodeNormalAndBumpNWS'in nt['normal_decode']
assert all(data[k]['verified_V529'] and not data[k]['missing'] and reference[k]['UV_and_slots_verified'] for k in ['D','X'])
tags=['A1']
if (R/'B1_UV.json').is_file() and (R/'B1_network.json').is_file():
 tags.append('B1')
v=tags[-1]
kn=read(v+'_network')
if v=='B1':
 path=R.parent/'Blender'/kn['source']
 assert hashlib.sha256(path.read_bytes()).hexdigest()==kn['source_hash']
def kslot(key):
 return next(tt for tt in kn['parts'].values() if tt['key']==key)
def mat(k):
 return kn['materials'][kslot(k)['slots'][0]]
assert not mat('Dress')['images'] and len(mat('0940')['images'])==1
assert {k:len(t['slots'])for k,t in data.items() if k in ('D','X')}=={'D':13,'X':15}
assert not any(v1['RGB_fraction_different']for k in ('D','X') for v1 in ch[k]['main_vs_other_tex'].values())
assert all(v1['max'][2:]==[0,255]and v1['min'][2:]==[0,255] for k in ('D','X')for f,v1 in ch[k]['cloth_channels'].items()if f.endswith('_N.png'))
name={'D':'女管理员 · 无面具','X':'小刻'}
slot_summary=[];detail=[];alpha=[]
for k in ('D','X'):
 a=data[k]
 slot_summary.append([name[k],f"{a['vertices']:,}",f"{a['triangles']:,}",a['slot_count'],len(a['linked_images']),a['other_png_count']])
 alpha.append([name[k]]+[f"{next(r for label,r in ch[k]['main_vs_other_tex'].items()if key in label)['alpha_fraction_different']*100:.2f}%" for key in ('_body_01','_face_01','_hair_01','_iris_01')])
 for s in a['slots']:
  t=s['main']
  detail.append([name[k],s['slot'],escape(s['name']),f"{s['triangles']:,}",escape(Path(t).name)if t else '无直接主图'])
samples=[]
for k in ('D','X'):
 for group in sorted(set(x['name'].split('_cloth_')[1][:2]for x in data[k]['actor_cloth'])):
  pics={x['purpose_suffix']:x['width']for x in data[k]['actor_cloth']if '_cloth_'+group in x['name']}
  samples.append([name[k]+' · Cloth '+group]+[str(pics.get(e,'—'))for e in ['D','N','P','E','M']])
def values(suff):
 x=dnet['materials']['M_actor_endminf_'+suff]['top_level'][0]['inputs']
 return [x[k] for k in ['RemaphalfLambert_center','RemaphalfLambert_sharp','CastShadow_sharp','Rim_ColorStrength']]
pars=[[n,*values(key)]for n,key in [('衣料 01','cloth_01'),('皮肤 01','body_01'),('头发 01','hair_01')]]
uvs=[]
def addrow(title,it):
 p=it['px_per_cm_area_P10_50_90']
 uvs.append([title,it['dimensions'][0],f'{p[0]:.2f}',colored(f'{p[1]:.2f}'),f'{p[2]:.2f}',f"{it['UV_zero_area_share']*100:.3f}%"])
for k in ['D','X']:
 for slot in ['Cloth1','Cloth4' if k=='D' else 'Cloth2']:
  addrow(name[k]+' · '+slot, reference[k]['metrics'][slot])
for tag in tags:
 d=read(tag+'_UV')
 for s,layer,title in [('0940','PMX_UV','外衣'),('Dress','Panel','白裙')]:
  item=next(item for item in d.values()if item['key']==s)
  addrow(tag+' · '+title+' · '+layer,item['planes'][layer])
intro='''<article id="ks14mat">
<div class="badge">V53.14　/　材质桥前置核验</div><h1>两份原始 PMX 已核对，角色材质包仍待匹配</h1>
<p>本机 Blender 5.3.1 以离线后台方式读取了两套 PMX 的几何、UV 和材质索引。参考缓存与两份原始 PMX 的 SHA-256 一致，重建网格后的逐面材质编号、UV 和总面数与输入一致。</p>'''
html=intro+table(['参考模型','顶点','三角面','材质槽','直接引用图片','other tex 图片'],slot_summary)+'''
<p class="note">每个材质槽只按 PMX 表头指定的路径计数，重复图片去重。other tex 目录含与主图同名的文件，两列不能相加当作不同纹理的总数。原包均未内附 .blend 材质库。</p>
<details><summary>展开全部 28 个 PMX 材质槽</summary>'''+table(['角色','序号','槽名','三角面','直接引用的主图'],detail)+'''</details>
<div class="notice">未完成 CMB 一键移植。检查 Blender 5.3 配置、应用脚本目录、项目和下载目录中相关文件后，未识别到材质桥、MMD Tools 安装包或配套的两个角色材质包。项目发布页在本次检索中无法直接读取，核对依据为公开索引中的 v0.6.16 用户手册。未下载或执行插件，也未改动参考文件。</div>
<p class="note">后续需核对无面具版女管理员、小刻各自包内的 README 与 PMX 版本，再通过 MMD Tools 导入，检查角色身份、槽位及移植日志。基石少女使用独立的材质映射。<a rel="noopener" target="_blank" href="https://github.com/X-I-Y-A-G/character-material-bridge-blender/blob/main/docs/USER_GUIDE.md">用户手册</a>　<a rel="noopener" target="_blank" href="https://github.com/X-I-Y-A-G/character-material-bridge-blender/releases">材质桥发布页</a>　<a rel="noopener" target="_blank" href="https://extensions.blender.org/add-ons/mmd-tools/">MMD Tools</a></p></article>
<article><h2>服装图组与通道</h2>
<p>只统计两份 ZIP 在 other tex 目录下各角色自身的服装图。数字为正方形纹理边长，单位为像素。横线表示该图组中未找到对应后缀。</p>'''+table(['原包图组','D','N','P','E','M'],samples)+'''
<p><b>法线需要先解码。</b> 四套服装 N 图中，红、绿通道有变化，蓝通道始终为 0，Alpha 始终为 255。在女管理员技术测试版的节点中，X 和 Y 由红、绿通道还原，再由两者计算正向 Z。直接把这类图送入普通 RGB 法线输入会产生错误方向。</p>
<p><b>同名图仍要核对 Alpha。</b> 对比原包中 textures 与 other tex 里的同名主图，RGB 值逐像素一致。下表为 Alpha 值不同的像素占比。</p>'''+table(['参考模型','身体','面部','头发 01','虹膜'],alpha)+'''
<p class="note">数据来自原包逐像素读取。P 在技术测试版中分开传入 RGB 和 Alpha，具体含义需顺着目标着色器确定。新图集应保留所有实际使用的通道，避免仅依文件名替换贴图。</p></article>
<article><h2>参考工程中的明暗控制</h2>
<p>本机 Endministrator-F.blend 带有“女管理员（技术测试版）”标记。下表为同一参考工程各主材质的节点组输入默认值，适合说明不同部件如何分别调节，不代表游戏内参数或材质桥预设。</p>'''+table(['部位','明暗分界中心','分界过渡参数','投影过渡参数','边缘光强度'],pars)+f'''
<p>服装 01 的 D 图使用 sRGB，N 和 P 作为非颜色数据。技术测试版里名称含 Cloth 04 的不同材料实际连接了其他图组，按名字直接替换可能选错。</p>
<p>本次 {v} 工程的白裙使用程序化材质，外衣接入一张已有的上身色图。建议在用户确认后，先用白裙与外衣各一小块测试底色、微法线、参数遮罩和边缘光。观察固定光照下的正面、侧面和举臂状态，再决定全身贴图分配。</p></article>
<article><h2>贴图密度的可比范围</h2>
<p>两套参考取 PMX 原始姿态和各自底图分辨率。基石少女在 F171 读取求值后的实际面片，暂用 2048 × 2048 棋盘格估算控制坐标的分布。各行仅代表对应裁片，未完成最终 UV 展开。</p>'''+table(['部件或 UV 层','边长 · px','P10','P50','P90','退化 UV 面积占比'],uvs)+'''
<p class="note">P10、P50、P90 为每厘米像素数的面积加权百分位，取各三角面纹理像素面积与模型平方厘米面积之比的平方根，计算时排除退化面。退化占比按三维面积统计。重叠、镜像和重复平铺仍按各面分别计算。不同服装覆盖范围、附件和双面结构不同，分位数只能用来安排后续棋盘格测试。</p></article>'''
if v=='B1':
 info=read('B1_upper_UV')
 assert info['source_hash']==kn['source_hash']
 area=info['layers']['Panel']
 counts=[[label,f"{area[name]['triangles']:,}",area[name]['degenerate'],area[name]['outside_01'],area[name]['negative_signed_area']]for label,name in [('体表上身','upper'),('腰部连接','join'),('既有下摆','lower')]]
 uv=read('B1_UV')
 def measure(key):return next(m['planes'] for m in uv.values()if m['key']==key)
 skin=measure('0972')['X1 原面 UV']['UV_zero_area_share']*100
 outer=measure('0940')['PMX_UV']['UV_zero_triangles']
 html+='<article><h2>B1 内搭的绘制准备</h2><p>把服装拆分为三个区域检查。表中使用白裙的 Panel 控制坐标，各列按三角面计数，存在重合，不能直接相加。</p>'+table(['F171 · 白裙','三角面','UV 面积近零','超出 0–1','有向面积为负'],counts)
 html+=f'''<p>上身裁片的 Panel 坐标最大 U 为 {area['upper']['max'][0]:.4f}。越界可能来自平铺，方向为负也可能来自镜像。建议保留现有程序化坐标，另设绘制 UV，用棋盘格复核接缝、图案方向及需要独立绘制的左右区域。</p>
 <p class="note">蓝外衣 PMX_UV 有 {outer} 个面积近零的 UV 面。人体经修改器求值后，现有 UV 退化面对应的三维面积占 {skin:.2f}%，包含被衣物覆盖的部分。安全裤与内藏腰衬尚无 UV。以上用于规划待确认后的贴图工作，未展开或改动 UV。</p></article>'''
assert not '%%' in html and html.count('<article')==html.count('</article>')==(5 if v=='B1' else 4)
(R/'bridge.html').write_text(html,'utf8')
print('bridge',v,len(html),slot_summary)

