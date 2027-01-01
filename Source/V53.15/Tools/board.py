from pathlib import Path
import json,base64,numpy as np
from details15 import views
import show15,cuts15
R=Path(__file__).resolve().parents[1]
def read(n):return json.loads((R/'Audit'/(n+'.json')).read_text('utf8'))
def table(rows):
 s=''
 for i,r in enumerate(rows):
  k='td' if i else 'th'
  s+='<tr>'+''.join(f'<{k}>{v}</{k}>'for v in r)+'</tr>'
 return '<div style="overflow:auto"><table>'+s+'</table></div>'
def img(t,j):return 'data:image/webp;base64,'+base64.b64encode((R/'Review'/f'{t}-{j}.webp').read_bytes()).decode()
def fields():
 T=['B1','C1']
 base=[read('cuts15'+t)for t in T+['D','X']]
 out={}
 vals=[['面心间距 · mm','B1 中位','C1 中位','B1 P90','C1 P90']]
 for f,z,k,n in [('171','outer','front','站姿 · 蓝衣至白搭前片'),('37','outer','front','举臂 · 蓝衣至白搭前片'),('171','outer','belly','站姿 · 蓝衣至腹前'),('171','inner','shell','站姿 · 白搭至体表全周'),('171','inner','front','站姿 · 白搭至体表前片')]:
  vals.append([n]+[f'{s["dist"][f][z][k][j]:.3f}'for j in (1,2)for s in base[:2]])
 out['stats']=table(vals)
 geom=read('readback');diff=geom['dif'];cut=base[1]
 vis=read('showOccC1');low=read('showLowC1')
 area=np.array(list(vis['rows'].values()));under=np.array(list(low['rows'].values()))
 u=[read('showUpper'+t)for t in T]
 edge=max(v[5]for c in cut['rim'].values()for v in c.values())
 q=cut['dist']['171']['inner']['shell']
 out['summary']=f"""<p>白搭衣身按站姿高度 1165–1400 mm 统计，距皮肤 1 mm 以内的面积为 {q[8]:.2f}%。三圈衣缘跨 172 帧最大距离 {edge:.4f} mm。单层内搭掠射记录从 {u[0]['grazing']['rays']} 条变为 {u[1]['grazing']['rays']} 条。</p><p>172 帧 × 168 个方向的完整穿衣检测，肩口指定区域可见点峰值 {int(area[:,:,0].max())}，原腰腹和裤腰上沿分别为 {int(area[:,:,1].max())}、{int(area[:,:,6].max())}。低机位坐起复核 {len(under)} 个时刻，峰值 {int(under.max())}。开放下摆仍能看到部分髋腿和安全裤。</p>"""
 sub=[read('C1sub0'),read('C1sub1')];s=sorted([y for x in sub for y in x['rows']],key=lambda z:z['frame']);errs=sum([x['issues']for x in sub],[])
 assert len(s)==1369 and all(x['frame']==i/8 for i,x in enumerate(s))
 q=read('C1')
 vis8=read('vis15');full=read('vis15Full');rep=read('vis15Repeat')
 assert len(vis8['rows'])==1369 and full['tested']==vis8['total'] and len(rep['C1'])==len(full['seen'])
 out['summary']+=f"""<p><b>加密采样发现例外。</b>1,369 个时刻 × 168 方位，2,178 个保护点按朝向发射 {vis8['rays']:,} 条射线。初筛未挡住的 {vis8['total']} 条在完整服装与附件上复测，仍有 {len(full['seen'])} 条通过。整帧与重点时段抽查不能代表全时段。详见<a href="#audit">形变校核</a>。</p>"""
 risk=table([['时间','样点','方位角 / 仰角','B1 穿出','C1 穿出','C1 周边 81 向']]+[[f"F{v['frame']:07.3f}",v['sample'],' / '.join(str(x)+'°' for x in v['angle']),'是' if u['free'][2]else'否','是'if v['free'][2]else'否',str(v['nearby'])] for u,v in zip(rep['B1'],rep['C1'])])
 out['summary']+='<p>单层掠射与成衣保护点采用不同点集与起点偏移。后者沿皮肤法线偏移 0.025 mm，并检查正向射线。孔隙射线不能换算成屏幕漏光像素数。</p>'
 audit=[['举臂 F037','近身层 P95','面积 >20%','外衣 P95','面积 >20%']]
 for l,t in zip(['B1','C1','女管理员','小刻'],base):
  audit.append([l]+[f'{v["37"][j]:.3f}×'if j==1 else f'{v["37"][j]:.2f}%'for v in t['strain'].values() for j in (1,3)])
 out['audit']=table(audit)+f"""<p>以初姿 F171 定义前片区域与原始边长。P95 取边长比的第 95 百分位，面积按至少一条有效边伸长超过 20% 的面统计。小刻外层样区只有较窄两侧，不能把 0% 直接当作蓝衣的设计目标。</p>
 <p>本段使用同一组重定向工程动作，尚无原生全身动作。172 个整帧及每 1/8 帧共 1,369 个时刻的指定穿模和连接检查分别标记 {len(q['issues'])}、{len(errs)} 个时刻。覆盖主要衣层、身体、腰衬、袖片接合及外衣自交，不代表任意动作都能通过。</p><p>回读坐标分量最大差值，人体 {diff['body']:.5f} mm，内搭裁边外 {diff['panel']:.5f} mm，原白裙下摆 {diff['hem']:.5f} mm，安全裤 {diff['shorts']:.5f} mm，原肩缝衔接带最大竖向移动 {diff['other']:.5f} mm（91 个随动点与外衣对应顶点始终重合），其余 123 个对照对象运动差为零，骨架头端 {diff['main_bones']['heads']:.5f} mm。</p>"""
 out['audit']+=f"""<h2>全时段可见性复核</h2>{risk}<p>上表仅对 C1 筛出的同一组点和方位回查 B1。周边复核在原方向水平和垂直各 ±1° 内按 0.25° 取样。无意露肤按零穿出要求评判。保留原设计的露肩和开放下摆。</p>
 <h2>未通过 · 局部连续性</h2><p>同一前片 539 个三角面按 B1 面积复算，P95 1.490 → 1.362，超限面占比 49.73% → 19.69%。侧腰至腋下 82.28% → 86.67%，腹前 27.52% → 29.41%，背片 68.59% → 71.00%。</p><p>外衣开襟短边 509–506 在 F145.125 至 F145.250 突然缩短约 6.58 mm，F037 的 254–250 达 2.973 倍。编号来自求值后按原顶点还原的衣片表，不能直接取 Blender 临时三角网格中的序号。优先检查该区最近点跨面、相邻点不同步和侧片分权，保留袖筒松量。</p>"""
 jump_img=base64.b64encode(next((R/'Delivery').glob('08-*.png')).read_bytes()).decode()
 out['audit']+=f'<details open><summary>逐子帧查看开襟短边</summary><img src="data:image/png;base64,{jump_img}" alt="开襟内缘线框和跳变图" style="display:block;width:100%;max-width:740px;margin:1em auto"></details>'
 def span(t,n,k):
  v=np.abs(geom[t][n][k][130:]);return (f'{v.max():.3f}×' if k=='max' else f'{100*v.max():.2f}%')+f'<small>F{v.argmax()+130}</small>'
 out['skirt']=table([['F130–171 峰值','白裙 B1','白裙 C1','外衣 B1','外衣 C1']]+[[label]+[span(t,n,k)for n in ('Dress','0940')for t in T]for label,k in [('纵向总长偏差','V'),('横向总长偏差','H'),('单条纵线最大偏差','Vabs'),('单条横线最大偏差','Habs'),('局部边长比','max')]])+'<p>按初始网格固定裁线，累计空间弧长。低于 1080 mm 的下摆边排除 1 mm 及以下短边。总长保持稳定时，单条边仍可能伸长。</p>'
 out['freeze']='<p>暂不冻结 C1 灰模拓扑。优先复核开襟短边、举臂后的余褶、袖窿局部转角及外衣三角化。确认灰模前不写入正式贴图。裁片节点依赖现有身体、白搭索引及焊接顺序，正式重绑与布料解算保留给 V57。</p><p>蓝衣五边面 280 的自动切分新增一处 UV 退化。原始连接与面角 UV 未动。详见材质准备页。</p><p>Blender 的 00 与 01 分别为 B1、C1 着装场景，10 与 11 对应人体灰模。MCP 仅作静态比对，工程保留完整修改器与动作。</p>'
 return out
if __name__=='__main__':
 out=fields()
 out.update(control=(R/'Tools/control15.html').read_text('utf8'),trim=(R/'Tools/inner15.html').read_text('utf8'),bridge=(R/'Bridge/bridge.html').read_text('utf8'),profile=cuts15.html(),show=show15.html(),images=json.dumps([[j,str(f).zfill(3),title,img('B1',j),img('C1',j)] for j,(f,a,e,l,title,mode)in enumerate(views)],ensure_ascii=False))
 page=(R/'Tools/ui15.txt').read_text('utf8')
 for k,v in out.items():
  assert '%%'+k+'%%'in page,k
  page=page.replace('%%'+k+'%%',v)
 assert '%%'not in page
 (R/'Temp/model.html').write_text(page,'utf8')
 (R/'Delivery/基石少女-V53.15-外衣贴合与灰模结构验收.html').write_text(page,'utf8')
 print('HTML',len(page))
