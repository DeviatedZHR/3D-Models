from pathlib import Path
import base64,cv2,sys,json
import numpy as np
import cuts14, show14
from details14 import views
R=Path(__file__).resolve().parents[1];A=R/'Audit'
def read(name):return json.loads((A/(name+'.json')).read_text('utf8'))
labels=['A1','B1']
def table(rows):
 t=''
 for i,row in enumerate(rows):
  tag='th'if not i else 'td'
  t+='<tr>'+''.join('<'+tag+'>'+str(c)+'</'+tag+'>' for c in row)+'</tr>'
 return '<div style="overflow:auto"><table>'+t+'</table></div>'
def scan(p):
 b=p.read_bytes();src=cv2.imdecode(np.frombuffer(b,'u1'),cv2.IMREAD_UNCHANGED)
 assert src.shape==(712,824,4)
 a=src[:,:,3];labels,m,stats,cent=cv2.connectedComponentsWithStats((a<128).astype('u1'),connectivity=8)
 gaps=[]
 for x,y,w,h,area in stats[1:]:
  if x>0 and y>0 and x+w<a.shape[1] and y+h<a.shape[0] and area>=9:gaps.append([int(u)for u in (x,y,w,h,area)])
 return {'src':'data:image/webp;base64,'+base64.b64encode(b).decode(),'gaps':gaps,'sum':sum(v[-1]for v in gaps)}

def images():
 out=[];alpha=[]
 for i,(f,a,e,l,name,mode)in enumerate(views):
  pics=[scan(R/'Review'/f'{tag}-{i}.webp') for tag in labels]
  out.append([i,str(f).zfill(3),name,*[p['src']for p in pics]])
  if mode=='inner':alpha.append(dict(frame=f,view=name,A1=pics[0]['gaps'],B1=pics[1]['gaps']))
 (A/'alpha14.json').write_text(json.dumps(dict(size=[824,712],method='OpenCV, alpha<128, 8-connected, bounded, >=9 pixels. [left,top,width,height,pixels]',views=alpha),ensure_ascii=False,indent=1),'utf8')
 print('bounded gaps',[(q['view'],len(q['A1']),len(q['B1']))for q in alpha])
 return json.dumps(out,ensure_ascii=False)
def charts():
 data={n:read('cuts14'+n) for n in ['D','X',*labels]}
 rows=[['F171 · 站姿','A1 中位','B1 中位','A1 P90','B1 P90','A1 ≤1 mm','B1 ≤1 mm']]
 for n,t in [('shell','衣身全周'),('front','前片含跨接'),('main','前片两侧'),('back','上背'),('side','侧腰至腋下'),('collar','立领上段'),('belly','腰裙过渡'),('outer','蓝外衣到白搭 · 前片')]:
  a=[data[k]['dist']['171']['outer'if n=='outer'else'inner']['front'if n=='outer'else n]for k in labels]
  rows.append([t]+[(f'{b[i]:.2f}'if i<8 else f'{b[i]:.1f}%')for i in [1,2,8] for b in a])
 out=dict(fit=table(rows))
 x=data['B1'];pair=x['dist']['171']['outer']['front'];prev=data['A1']['dist']['171']['outer']['front']
 out['limits']=f'前中很窄的凹槽由布面跨过，面心最远仍离体 {x["dist"]["171"]["inner"]["central"][4]:.2f} mm。蓝外衣前片到白搭的中位间距从 {prev[1]:.2f} 变为 {pair[1]:.2f} mm。白搭收进后，外衣跟进的幅度仍不足。'
 u,v=[read('showUpper'+t)for t in labels];edge=[r for a in x['rim'].values()for r in a.values()]
 assert max(e[5]for e in edge)<.03
 g=v['grazing']
 out['edge']=f"""<p>逐帧测量两侧袖窿和领口的 {sum(j[0]for j in x['rim']['171'].values())} 条边，含端点及沿边四个采样点。衣缘距离范围为 {min(e[2]for e in edge):.4f}–{max(e[5] for e in edge):.4f} mm。<a href="#profile">放大看衣缘剖面</a></p>
 <p>取两版相同的 {v['pool']:,} 个被覆盖胸背点，沿皮肤法线发射射线，B1 的逐帧 P95 最高 {max(k[2] for k in v['gaps'].values()):.4f} mm。另从皮肤外 0.001 mm 处按 168 个方向检查可见性，保留擦过开口的视线。</p>"""
 out['edge']+=table([['单层内搭','可见射线','涉及皮肤点','涉及帧数','单视角峰值','最大偏离切面']]+[[t,f"{q['grazing']['rays']:,}",q['grazing']['unique_samples'],q['grazing']['frames'],int(np.max(list(q['rows'].values()))),f"{q['grazing']['angles_deg_median_p95_max'][2]:.3f}°"]for t,q in zip(labels,[u,v])])
 out['edge']+='<p class="note">掠射能见点只说明指定方向上的几何通路。实际可见像素还受相机距离、深度精度、布面厚度和抗锯齿影响。</p>'
 m=[['F037 · 双臂举起','近身层 P95','伸长超 20% 面积','外层 P95','伸长超 20% 面积']]
 for tag,n in [('A1','基石少女 A1'),('B1','基石少女 B1'),('D','女管理员'),('X','小刻')]:
  m.append([n]+[f'{a["37"][1]:.3f}×' if i==1 else f'{a["37"][3]:.2f}%' for a in data[tag]['strain'].values() for i in (1,3)])
 out['reference']=table(m)+'<p>近身层举臂时拉伸较低。蓝外衣前片的拉伸范围仍大于两个参考，尤其是肩袖连到前片的部分。样区按共同位置选取，各角色的裁片、露肩范围与布料控制不同，小刻外层只覆盖较窄的侧片。参考 PMX 的完整衣下人体缺失，无法对它们复算同一套贴身距离。</p><p>以同一套工程动作重定向对照。点击<a href="#show">动作与骨架</a>可逐帧查看 23 个关节点，缺少原生全身与裙骨动作，结果只适用于当前测试。</p>'
 b=read('readback');q=b['dif'];assert q['control']==q['body']==q['hem']==q['shorts']==0 and q['main_bones']['heads']==q['main_bones']['tails']==0
 i=read('B1');assert not i['issues']and i['stats']['head_diff'][2]==0
 sub=[read('B1sub'+str(u))for u in (0,1)]
 rows=sorted(sub[0]['rows']+sub[1]['rows'],key=lambda a:a['frame']);issues=sub[0]['issues']+sub[1]['issues']
 assert not issues and [r['frame']for r in rows]==list(np.arange(1369)/8)
 (A/'B1sub.json').write_text(json.dumps(dict(rows=rows,issues=issues)))
 occ=read('showOccB1');low=read('showLowB1')
 scores=np.array(list(occ['rows'].values()));ls=np.array(list(low['rows'].values()))
 assert len(ls)==57 and len(scores)==172 and not np.any(ls) and not np.any(scores[:,:,[0,1,6]])
 out['audit']=f"""<p>从 F000 到 F171 每隔 1/8 帧检测，共 {len(rows):,} 个时刻。白裙、蓝外衣、安全裤和侧片的自交，主要衣层间及衣物与人体的指定碰撞，均未检出异常。两侧袖根与相邻裁片保持连接。</p>
 <p>上轮工程与本轮内置 A1 对照的顶点、外衣、附件、骨骼坐标一致。B1 的头部、身体、安全裤和主骨架、源骨架位姿逐帧保持原值。初始高度低于 1078 mm 的原白裙 {q['hemPoints']:,} 个顶点位移差为 0 mm。</p>
 <p>全套穿衣状态下，172 帧 × 168 方向，指定肩口、腰腹及裤腰上缘均未检出意外露肤。F156–163 另取 57 个时刻 × 72 个低机位，腰腹同样为零。检测使用不透明表面，不涵盖全部视线、透明材质及未测试动作。</p>
 <p class="notice">开放裙摆下方依旧可见部分髋腿与安全裤。髋腿及裤口区单视角最高 {int(scores[:,:,2].max())} 个样点，安全裤投影估计最大 {scores[:,:,4].max()/100:.1f} cm²。单层内搭的残余掠射记录见<a href="#check">遮挡检测</a>。</p>"""
 def value(tag,n,k):
  z=np.abs(b[tag][n][k][130:]);v=z.max();return (f'{v:.3f}×' if k=='max'else f'{100*v:.2f}%')+f'<small>F{z.argmax()+130}</small>'
 out['summary']=table([['统计','白裙 A1','白裙 B1','蓝外衣 A1','蓝外衣 B1']]+[[t]+[value(tag,n,k)for n in ['Dress','0940'] for tag in labels]for t,k in [('纵向总长偏差','V'),('单条纵线最大偏差','Vabs'),('横向总长偏差','H'),('单条横线最大偏差','Habs'),('局部边长比','max')]])
 return out
if __name__=='__main__':
 page=(R/'Tools/ui14.txt').read_text('utf8')
 for k,v in dict(**charts(),bridge=(R/'Bridge/bridge.html').read_text('utf8'),images=images(),profile=cuts14.html(),show=show14.html()).items():
  assert page.count('%%'+k+'%%')==1,k
  page=page.replace('%%'+k+'%%',v)
 assert '%%'not in page
 (R/'Delivery/基石少女-V53.14-体表裁片与动态对照.html').write_text(page,'utf8')
 (R/'Temp/model.html').write_text(page,'utf8')
 print('HTML',len(page))

