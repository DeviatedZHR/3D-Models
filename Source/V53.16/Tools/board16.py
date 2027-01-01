from pathlib import Path
import json,base64,numpy as np
from details16 import views
import show16,cuts16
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
 T=['C1','D1']
 base=[read('cuts16'+t)for t in T+['D','X']]
 out={}
 vals=[['面心间距 · mm','C1 中位','D1 中位','C1 P90','D1 P90']]
 for f,z,k,n in [('171','outer','front','站姿 · 蓝衣至白搭前片'),('37','outer','front','举臂 · 蓝衣至白搭前片'),('171','outer','belly','站姿 · 蓝衣至腹前'),('171','inner','shell','站姿 · 白搭至体表全周'),('171','inner','front','站姿 · 白搭至体表前片')]:
  vals.append([n]+[f'{s["dist"][f][z][k][j]:.3f}'for j in (1,2)for s in base[:2]])
 out['stats']=table(vals)

 geom=read('lock16')['skirt']
 def figure(j):
  a=base64.b64encode(next((R/'Delivery').glob(f'{j:02d}-*.png')).read_bytes()).decode()
  return f'<img style="display:block;width:100%;max-width:760px;margin:1em auto" src="data:image/png;base64,{a}" alt="实测对照 {j}">'
 out['summary']='<p>F171 内搭沿肩向外扩展，后片在 Z 1370 mm 处半宽增加 25.54 mm。沿原有皮肤外扩面收薄，露肩和翻领保持。背腰两侧外凸量约减半，斜后方仍有柔和起伏。</p><p>打开<a href="#trim">内搭与后腰</a>查看裁边和真实侧腰纵剖。打开<a href="#audit">形变校核</a>查看 1,369 时刻与原点之外的像素复查结果。</p>'
 c=read('control16')
 out['control']='<article><h1>外衣随动 · 逐项回读</h1><p>按每个场景内对象的实际引用核对。D1 的五个原控制点仍指向本场景白搭，局部随动增设的两个输入也指向白搭。对象名中的 B1 为历史命名。</p>'+table([['堆栈','功能','C1 目标','D1 目标']]+[[x['index'],label,c['C1']['refs'][i]['target'],x['target']] for i,(x,label) in enumerate(zip(c['D1']['refs'],['胸前净空','前片与肩侧限制','前侧及后片最近点','腋下至侧腰','衣身至腰线']))])+'<p>蓝衣开襟原短边的端点采用同一局部坐标系随动，侧后片以袖根相对白搭的抬升量渐进分配位移。未按帧号插入额外修补。</p>'+figure(5)+'</article>'
 out['trim']='<article><h1>从前片到肩胛</h1>'+figure(1)+'</article><article><h1>背腰双侧的轮廓与光照</h1>'+figure(2)+'</article>'
 stat=read('cuts16matched')['rows']
 out['audit']='<p>F037 · 同一批有效裁片，固定 C1 中立面积。拉伸以各版 F171 为基准。任意有效边伸长超过 20% 的面按中立面积计入。</p>'+table([['区域','C1 P95','D1 P95','C1 超限','D1 超限']]+[[lab]+[f'{stat[k][t]["p95"]:.3f}×' for t in T]+[f'{stat[k][t]["over20"]:.2f}%'for t in T] for lab,k in [('前片','front'),('前腹','belly'),('侧片','side'),('背片','back')]])+'<p>女管理员前片 341 条有效边，P95 为 1.329 倍，超限面积 23.11%。小刻只有两侧窄片进入统计，62 条边，1.146 倍、0%。同一骨流重定向，非原生游戏动作。侧后片仍有拉伸，单边峰值不等于整片的延展率。</p>'
 out['audit']+='<h2>肩口 · 几何与相机</h2><p>F000–171 每隔 1/8 帧取样，172 整帧和 1,197 个帧间时刻，指定穿模与连接检验未报警。成衣 2,178 点 × 168 个方向，按朝向实际发射 255,849,310 条射线，C1 穿出 4 条，D1 为 0。</p><p>−45° / +25°，样点 482 所在整块皮肤三角面。F016.625、016.750、057.250、057.375，正交视高 1800 与 360 mm，各取 1080 与 2160 行。D1 全部 16 组的可见像素中心为 0。仍有最大 0.00332 mm² 亚像素投影，未覆盖其他机位或透明材质。单穿白搭的独立掠射由 116 降至 43 条。</p>'+figure(6)
 def span(t,n,k):
  v=np.abs(geom[n][t][k][130:]);return (f'{v.max():.3f}×' if k=='max' else f'{100*v.max():.2f}%')+f'<small>F{v.argmax()+130}</small>'
 out['skirt']=table([['F130–171 峰值','白裙 C1','白裙 D1','外衣 C1','外衣 D1']]+[[label]+[span(t,n,k)for n in ('Dress','0940')for t in T]for label,k in [('纵向总长偏差','V'),('横向总长偏差','H'),('单条纵线最大偏差','Vabs'),('单条横线最大偏差','Habs'),('局部边长比','max')]])+'<p>按初始网格固定裁线，累计空间弧长。低于 1080 mm 的下摆边排除 1 mm 及以下短边。总长保持稳定时，单条边仍可能伸长。</p>'

 out['skirt']+='<p>F020–054 蓝衣跨腰测线最大绝对差 2.132 mm，含 1080 mm 以上的调整区域。全动作所有测线完全相同这一严格诊断仍为否。锁定的下摆顶点及坐起阶段全部测线保持一致。</p>'
 out['freeze']='<p>D1 用作下一步 UV 与材质首样的几何基准。保留原面和修改器次序；动态三角化仍有 25 帧切对角线，导出时须另核定固定切线与三角切分。V54 独立试作，不改本工程的正式材质。正式重绑与物理留给 V57。</p><p>Blender 场景 00 / 01 为 C1、D1 着装，10 / 11 为灰模。19 组 MCP 预览用作静态对照。</p>'
 return out
if __name__=='__main__':
 out=fields()
 cards=[[j,str(f).zfill(3),title,img('C1',j),img('D1',j)] for j,(f,a,e,l,title,mode)in enumerate(views)]
 for k,t,f in [('inner16-{}-front','内搭正面',171),('inner16-{}-back','内搭背面',171),('side{}_whole','外衣背腰',171),('side{}_waist','背腰局部',171),('side{}_oblique','后腰斜侧',171),('inner16-{}-raise','举臂衣缘',37)]:
  cards.append([len(cards),str(f).zfill(3),t]+['data:image/webp;base64,'+base64.b64encode((R/'Temp'/(k.format(tag)+'.webp')).read_bytes()).decode() for tag in ['C1','D1']])
 out.update(bridge=(R/'Bridge/bridge16.html').read_text('utf8'),profile=cuts16.html(),show=show16.html(),images=json.dumps(cards,ensure_ascii=False))
 mat=base64.b64encode(next((R.parent/'V54'/'Delivery').glob('*实渲对照.png')).read_bytes()).decode()
 out['bridge']+='<article><h1>V54 · A1 面料首样</h1><p>下图左列为最终 D1，右列为独立 A1。白搭试用月白缎纹，深蓝外衣主片试用人字斜纹。另建两套独立 UV，六张贴图均已打包回读。碎岛、纱向和运动中的细纹稳定性仍待检查。</p><img style="display:block;width:100%;max-width:790px;margin:auto" alt="面料实渲" src="data:image/png;base64,'+mat+'"></article>'
 page=(R/'Tools/ui16.txt').read_text('utf8')
 for k,v in out.items():
  assert '%%'+k+'%%'in page,k
  page=page.replace('%%'+k+'%%',v)
 assert '%%'not in page
 (R/'Temp/model.html').write_text(page,'utf8')
 (R/'Delivery/基石少女-V53.16-袖窿与衣片复核.html').write_text(page,'utf8')
 print('HTML',len(page))
