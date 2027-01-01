"""Emit local style and an HTML fragment. No JavaScript, fonts or remote data."""
import html,json,sys
from pathlib import Path
import numpy as np
T=Path(__file__).resolve().parent;V=T.parents[1]
data=json.loads((V/'Audit/ref529.json').read_bytes())
k,d,x=[data['models'][a] for a in ['AR2','D','X']];models=[k,d,x];labels=['基石少女','女管理员','小刻']
def tri(fn):return [fn(a) for a in models]
def at(m,n):return m['frames'][str(n)]
def shoulder(m,n):return at(m,n)['shoulder_span']
def y(m,key):return m['landmarks'][key][2]
def span(m,field):return m['lengths'][field]
def bone(m):
 return f"{m['weighted_bones']} / {m['n_bones']}"
def wm(m,k):return m['zones'][k]['weight_pct']
def wz(m,k,b):return sum(w for bone,w in wm(m,k).items() if b in bone)
def get(m,k):
 f=m['slices']['skin'][str(k)]
 return '无皮肤切面' if not f or f['center_front_D'] is None else f"{f['center_front_D']:.1f}"
def move(m,z):return m['zones'][z]['delta_center_37'][2]
def fnum(v):return f'{v:.1f}'
def rr(label,values,action):
 return '<tr><th scope="row">'+html.escape(label)+'</th>'+''.join('<td>'+html.escape(str(v))+'</td>' for v in values+[action])+'</tr>'
def band(t):return f'<tr class="rfBand"><th colspan="5">{t}</th></tr>'
def two(first,second):return tri(lambda a:f"{span(a,first):.1f} / {span(a,second):.1f}")
def tips(b):return f"{b:.1f}%"
def track(k,n):
 u=data['tracked'][k][n]['Q25_Q50_Q75'];return f"{u['1'][1]:.2f} → {u['37'][1]:.2f}"
assert data['motion_sha256']==__import__('hashlib').sha256((T.parent/'pose529.py').read_bytes()).hexdigest()
assert all(abs(at(m,37)['clavicleL'][0]-at(m,1)['clavicleL'][0]-13)<.01 for m in models)
head="""<style>
.rfBody{box-sizing:border-box;background:#fff;color:#1a3348;font-family:system-ui,"Microsoft YaHei",sans-serif;padding:clamp(12px,2vw,26px);border-radius:14px;text-align:left;line-height:1.58;font-size:14px;font-variant-numeric:tabular-nums}
.rfBody *{box-sizing:border-box}.rfBody .rfTitle{font-size:clamp(19px,2.1vw,25px);font-weight:750;line-height:1.35;color:#132d49;letter-spacing:0;margin:0 0 8px}.rfBody .rfInfo{font-size:13px;color:#46617a;line-height:1.7;margin:7px 0 14px}
.rfBody .rfScroll{width:100%;overflow:auto;margin:12px 0 14px}
.rfBody table.rfData{border-collapse:collapse;min-width:820px;width:100%;border:1px solid #d5e0ea;table-layout:fixed;font-size:13px;line-height:1.55;margin:0}
.rfBody .rfData th,.rfBody .rfData td{padding:10px;vertical-align:top;text-align:left;white-space:normal;color:#284258;background:#fff;line-height:1.55;font-size:13px;border:0;border-bottom:1px solid #dce5ed;overflow-wrap:anywhere}
.rfBody .rfData tbody th{font-weight:700;color:#173953}.rfBody .rfData thead th{background:#173654;color:white;font-weight:650}
.rfBody .rfData .rfBand th{background:#e1f1f2;color:#086868;letter-spacing:.04em}.rfBody .rfData tbody td:last-child{color:#15564f;background:#f4faf9}
.rfBody .rfPanel{background:#eff4f9;border-radius:8px;padding:12px 15px;font-size:13px;color:#36516b}.rfBody .rfPanel b{color:#163b60;font-weight:700}.rfBody .rfBars{display:grid;gap:8px;grid-template-columns:repeat(auto-fit,minmax(min(245px,100%),1fr));margin:14px 0 18px}.rfBody .rfBlock{border:1px solid #d5e0ea;padding:12px 13px;border-radius:10px}.rfBody .rfBlock b{font-size:14px;line-height:1.2}.rfBody .rfRow{display:grid;grid-template-columns:64px auto 52px;align-items:center;font-size:12px;margin-top:9px;gap:7px}.rfBody .rfRow i{display:block;background:#e6edf5;height:8px;border-radius:2px}.rfBody .rfRow i i{background:#5977a4}.rfBody .rfRow:first-of-type i i{background:#097f81}.rfBody .rfRow span:last-child{text-align:right}
</style><div class="rfBody"><div class="rfTitle">全身骨架与分区蒙皮</div>
<div class="rfInfo">基石少女采用 V52.8 的 AR2 绑定作为对照。女管理员与小刻取自两份原始 PMX，颈根标高统一为 1386.6 mm。长度单位为 mm。下表分别列出实测基线与本轮建议，未把建议列作已完成的改动。</div>"""
def block(title,vs):
 return '<div class="rfBlock"><b>'+title+'</b>'+''.join(f'<div class="rfRow"><span>{lab}</span><i><i style="width:{100*v/max(vs):.2f}%"></i></i><span>{v:.1f}</span></div>' for lab,v in zip(labels,vs))+'</div>'
out=head+'<div class="rfBars">'+block('肩关节中心距 · F37',tri(lambda m:shoulder(m,37)))+block('颈根至髋关节高度差',tri(lambda m:span(m,'neck_to_hip_Z')))+block('前臂长 · 肘至腕',tri(lambda m:span(m,'elbowR_wristR')))+'</div>'
out+='<div class="rfPanel"><b>肩根位移的影响</b>　F37 三套骨架都按同一动作将肩根向外移动 13 mm。若仅撤去该平移并保持所有关节转角，肩关节中心距将依次变为 '+ '、'.join(fnum(shoulder(m,37)-26)for m in models)+' mm。这里的 13 mm 是本次重放输入，无法由此推断参考角色的原生抬肩幅度。</div>'
out+='<div class="rfScroll"><table class="rfData"><colgroup><col style="width:15%"><col style="width:17%"><col style="width:17%"><col style="width:17%"><col style="width:34%"></colgroup><thead><tr>'+''.join(f'<th scope="col">{s}</th>' for s in ['部位与指标','基石少女 · AR2','女管理员','小刻','本轮参考建议'])+'</tr></thead><tbody>'
out+=band('01　躯干、颈头和头发')
out+=rr('有权重的骨 / 总骨数',tri(bone),'按部位复制驱动关系。控制骨、物理辅助骨和直接蒙皮骨的职责不同，骨数不能用来评价效果。')
out+=rr('胸段至颈根 / 颈根至头骨',two('chest_neck','neck_head'),'以颈根与胸骨为基准，过顶时胸段轻微伸展，颈头回正。保留眼型、头部尺寸和现有枢轴。')
out+=rr('发区头骨平均权重',[tips(wz(k,'hair','DEF-Head')),tips(wz(d,'hair','頭')),tips(wz(x,'hair','頭'))],'发根稳定随头，发梢保留独立链。检查上举时发梢与臂章的距离。')
out+=rr('颈部皮肤的颈骨权重',[tips(wz(k,'skin_neck','DEF-Neck')),tips(wz(d,'skin_neck','首')),tips(wz(x,'skin_neck','首'))],'在锁骨外端分配抬肩牵引。领边与皮肤分别设控制范围，避免整圈随臂移动。')
out+=rr('皮肤前缘 Z 1310 / 1290',tri(lambda a:get(a,1310)+' / '+get(a,1290) if a is not d else '躯干缺片'),'小刻中段前缘过渡更明显，可参考弧线变化。基石少女需按自己的白裙与胸扣支承留量，避免把整体轮廓等比例放大。')
out+=rr('前中区衣物主导权重',['胸骨 91.6%','左胸辅助 49.5%','上半身 2 占 30.4%'],'将穿带环、固定座和金属扣留在胸段。只让领侧参与抬臂，控制中央白裙的拉伸。')
out+=band('02　肩肘腕、臂饰和衣袖')
out+=rr('肩距 F1 → F37',tri(lambda a:f"{shoulder(a,1):.1f} → {shoulder(a,37):.1f}"),'肩带用旋转带动。额外平移单独记录，检查肩胛外缘及腋下余量。')
out+=rr('上臂长 / 前臂长',two('shoulderR_elbowR','elbowR_wristR'),'三者上臂与前臂分段不同。动作按骨段朝向重放，允许手腕终点存在差异。')
out+=rr('右臂饰件的驱动',['0958 肩骨 100%，0954 上臂 100%','臂章 3401 点，独立骨随半量扭转骨','右臂 1556 点、左臂 880 点，各自跟随上臂'],'把饰件固定端绑定到对应的袖面，硬环保形，垂件另留转轴。领边、挂钩和臂章分开检查。')
out+=rr('垂臂到举臂的饰件上移',['按袖附件实测另验',f"右臂章 {move(d,'arm_r'):.1f}",f"右臂 {move(x,'arm_r'):.1f}，前胸 {move(x,'torso_r'):.1f}"],'青色衣身件随胸段微动，橙色臂饰随臂旋转。只对照运动趋势，不统一位移量。')
out+=rr('右臂饰件近袖点间距',['见主角独立测量',track('D','bizhang_jnt'),track('X','Gadget_R_b_jnt')],'跟踪 F1 最近的 30 个饰件顶点及同一袖面位置，显示 F1 → F37 距离中位数。该值不等于最小净距。')
out+=rr('右前臂服饰主导权重',['刚性前臂 57.6%','袖体辅助骨 47.6%','护具骨 37.9%'],'袖筒按肘和前臂过渡，独立控制袖口。检查 F85–F97 单手挥动时的扭转与硬件边缘。')
out+=rr('手腕至中指根',tri(lambda a:fnum(span(a,'wristR_fingerR'))),'保留手掌原长与分指旋转。对齐掌面方向，避免反向拉长前臂来强行对腕。')
out+=band('03　骨盆、衣摆和下肢')
out+=rr('髋标高 / 髋关节距',tri(lambda a:f"{y(a,'hipR'):.1f} / {span(a,'hipR_hipL'):.1f}"),'保留已选 E2 腰胯比例，以自身髋根划分裙片控制范围。')
out+=rr('腰区服饰主导权重',['脊柱 79.3%','上半身 13.8%，另分至外套链','骨盆辅助 36.7%'],'裙腰跟随骨盆，外裙分段衔接腰部与大腿。下摆、飘带和腰后装饰分别控制。')
out+=rr('大腿长 / 小腿长',two('hipR_kneeR','kneeR_ankleR'),'膝点接近，髋点有明显差异。检查坐姿前裙片余量及袜口与膝盖的联动。')
out+=rr('膝 / 踝标高',tri(lambda a:f"{y(a,'kneeR'):.1f} / {y(a,'ankleR'):.1f}"),'本动作双脚固定。下肢只检验静态分区与站姿稳定，需另做迈步和坐起测试。')
out+=rr('鞋区双足尖权重合计',['鞋区无直接足尖权重',tips(wz(d,'garment_shoes','足先EX')),tips(wz(x,'garment_shoes','足先EX'))],'鞋跟保持刚性，前掌在步行动作中单独检查弯折。足尖权重应结合鞋底结构设置。')
out+='</tbody></table></div><div class="rfInfo">口径　分区平均权重按原始顶点计，饰件密度、服装剪裁和身体缺片会影响结果。皮肤前缘取中央 ±22 mm 内水平切面交点的最大前向坐标。前中衣区取 |X| &lt; 78、Y &lt; −25、1210 &lt; Z &lt; 1335。参考保留自身骨长，右腕与主角的最大位置差为 45.9 和 42.8 mm。重放来自本次测试动作，未调用原作动作、物理解算或发梢摆动。</div></div>'
path=V/'Audit/ref_table.html'
if '--verify'in sys.argv:assert out==path.read_text('utf8')
else:path.write_text(out,'utf8')
print(path,len(out))

