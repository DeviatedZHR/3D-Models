from runtime_stats import *
from runtime_page import LR,count
C=get('release_C.json');T=get('release_T.json')
U=pack(C);V=pack(T,1301,1397)
old=(p/'runtime.html').read_text('utf8')
old=old.replace('三版逐帧复测','三版逐帧复测 · 旧轴向实验').replace('按 24 fps','<strong>本节的 C 专指早期 Y/X 轴向的实验 FBX，未作为正式导出文件交付。正式 X/−Y 结果见上表。</strong> 按 24 fps').replace('C · 直接读入','C · 旧轴向实验')
data={k:stats(clip(U,*v))for k,v in spans.items()}
Z=stats(V)
metric={}
for name,a in [('baseline',D['H']),('transfer',V)]:
 metric[name]={k:np.median(a[k][:,:,1] if k=='z15' else a[k],axis=0).tolist()for k in ('long','cuff','z15')}
res={'sha_C':C['sha256'],'sha_T':T['sha256'],'C':data,'T':Z,'BC':joint_err(D['B']['J'],U['J']),'HT':joint_err(y,V['J']),'median':metric}
M=np.array([r['Xdir']for r in C['frames'].values()])
ref=np.load(p/'wrist_direction.npy')
res['wrist_dot']=float(np.mean((ref*M[:,:,:,0]).sum(-1)))
(p/'release.json').write_text(json.dumps(res,indent=1),'utf8')
text="""<section id="release-scan"><h2>正式出包 · X/−Y 骨轴复核</h2>
<p>新建空场景，按 24 fps 和偏移 0 导入正式 <code>Full.fbx</code>，保持默认的骨骼连接设置。验收以本节为准。世界空间下，正式回读版腕骨的局部 +X 与运行版的 +Y 对应，采样 576 帧双侧平均方向点积为 %.7f。腕前 15 mm 判据已按这一变化重新投影。</p>
<table><thead><tr><th>检测项目</th><th>A · 原 E</th><th>B · 运行版</th><th>C · 正式 FBX</th></tr></thead><tbody>"""%res['wrist_dot']
for label,fn in [('手及前臂与腿、贴身内层、袜交线',lambda q:LR([sum(x)for x in q['all']['hand_leg_liner_sock_frames']])),('腕前 15 mm 对裙襟 · 全片',lambda q:count(q,'all')),('腕前 15 mm 对裙襟 · 行走',lambda q:count(q,'walk')),('连肩长袖对裙襟',lambda q:LR(q['all']['sleeve_frames'])),('阔袖对裙襟',lambda q:LR(q['all']['cuff_frames'])),('最低鞋底 · mm',lambda q:LR(q['all']['shoe_min_mm'],'.3f')),('左腕高出肩峰 · mm',lambda q:format(q['wave']['L_wrist_above_shoulder_mm'],'.3f')),('倾角 · 鞠躬 / 坐下 / 起身',lambda q:LR([q[n]['trunk_deg']for n in ('bow','sit','rise')],'.2f'))]:
 text+='<tr><td>'+label+'</td>'+''.join('<td>'+fn(q)+'</td>'for q in [Q['E'],Q['B'],data])+'</tr>'
text+=f"""</tbody></table>
<p>交线按发生帧数统计，左右按角色本人的朝向排列。14 个同名变形骨头端，正式回读版对运行版的世界位置最大差 {res['BC']['max_mm']:.5f} mm。交线覆盖衣片内部，不能直接解释为可见穿模。</p>
<h3>独立录制 · 辅助骨重算对照</h3>
<p>在转向测试 1301 至 1397 帧，另外将当前录制重新解算的 XPBD 衣片位移拟合到分区辅助骨，再打开 transfer.blend 复核。辅助骨版身体标志点对独立高模最大差 {res['HT']['max_mm']:.5f} mm。双手与腿、贴身层、袜及两手互交均为零。腕前手区、阔袖、长袖对裙襟的交线仍持续 97 帧。</p>
<p>同拓扑下，阔袖每帧相交三角对数中位数左侧 477 → 434，右侧 369 → 351。腕前手区则是左侧 363 → 464，右侧 172 → 137。左侧手区出现回退，不能认为当前辅助骨求解普遍改善了接触。这是离线重算和预烘焙评估。</p></section>"""
(p/'runtime.html').write_text(text+old,'utf8')
print(res['BC']['max_mm'],res['HT']['max_mm'])


