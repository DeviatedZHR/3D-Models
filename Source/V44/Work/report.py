from pathlib import Path
import json,base64,os
root=Path(__file__).resolve().parents[1]
os.chdir(root)
p=Path('Work')
r=Path('Review')
data=json.loads((r/'metrics.json').read_text('utf8'))
views={x['id']:x for x in json.loads((p/'views43.json').read_text())}
labels="""portrait 正面特写 核对上睑、眼颊、颈下投影和胸针。
eye 虹膜 比较上睑对眼白和虹膜的投影，以及双眼的主高光方向。
hairRear 后脑 发束在背光处逐层分开，后颈下层仍有细边。
collar 锁骨 查看肩颈外缘，独立细尖线已移除。
ribbon 腰后光羽 主面恢复长度渐变，细脉和边缘单独发亮。
pin 胸饰与细纹 星扣与蓝衣的反光宽度不同，织物保留原图案。
front 正面 全身构图检查。运动底片和身材比例保持原样。
left 左 45° 头顶分束、袖根与前裙。
right 右 45° 太阳穴、发饰和外套折边。
side 侧面 侧裙下缘原有银色挂饰在母版与网页均可见。
back 背面 观察亮部轮廓和腰后光羽通透度。
hair 发丝 检查分缝和发尾应有的亮暗差。
backlit 逆光 观察分区明暗与飞束亮边。
ear 耳侧 银发贴近耳侧的层次。
nose 鼻尖 鼻部细线和面颊过渡，眼下仍偏干净。
lip 唇线 锁定口型网格，保留鼻尖和嘴唇原底色。
coat 领巾 蓝衣和领巾的光泽差异。
wingback 光羽背视 透光区域仍与母版存在亮度差。
winghi 光羽俯视 检查扭曲带状体的包边、细脉和末端渐隐。
cuff 抬臂 身体动作与袖口形态使用同一组负权重。
wave 挥手 动作最高区域，保留原始手腕与上臂运动。
wavewide 挥手全景 检查手指、发梢、肩袖和衣摆。
wrist 腕袖 检查局部 Fit 修正后的轮廓。
rest 收手 恢复到待机前的动作末端。
prebow 行礼准备 双手在胸前靠近。
bow 鞠躬 观察双手与前襟接触，未压缩躯干前倾。
end 动作结束 核对动作结束的角色姿态与衣片跟随。"""
M={'full':'全身','half':'半身','face':'面部','pet':'桌面伙伴'}
def row(k,x):
 return '<tr'+(' class="new"'if k=='43' else '')+'>'+''.join('<td>'+str(t)+'</td>' for t in x)+'</tr>'
table='';sizes=''
for i in range(4):
 for k,u in data.items():
  m=u['modes'][i]
  table+=row(k,['V'+k+'　'+M[m['view']],f"{m['width']} × {m['height']}",m['frames'],m['fps'],m['p95'],m['p99'],m['cpu'],m['gpu'],m['draw']])
for k,u in data.items():
 sizes+=row(k,['V'+k,*['%.3f'%(u[key]/1e6) for key in ['asset','http','file']],'%.2f'%((u['texture']+u['geometry'])/1048576),u['tri'],round(u['modes'][0]['ready'])])
def make(embed):
 def url(x):
  x=Path(x)
  assert x.is_file(),x
  return 'data:image/png;base64,'+base64.b64encode(x.read_bytes()).decode()if embed else os.path.relpath(x,r).replace('\\','/')
 def image(x,title):
  return f'<figure><img src="{url(x)}" loading="lazy" alt="{title}"><small>{title}</small></figure>'
 items=[]
 for l in labels.splitlines():
  k,t,n=l.split(' ',2)
  items.append([t,n,views[k],[url(r/g/(k+'.png')) for g in 'ABC']])
 assert len(items)==len(views)==27
 inserts=dict(sets=json.dumps(items,ensure_ascii=False),perf=table,sizes=sizes,
 blink=''.join(image(r/'C'/f'lid{i}.png',f'{i/8:.3f}'if i<9 else '复睁')for i in range(10)),
 risk=''.join(image(r/'Contact'/(f+'.png'),t) for f,t in [('844-front','F844　双手与前襟分开'),('893-front','F893　画面右侧手指穿蓝襟'),('1058-detail','F1058　前裙锐折和蓝白交叠'),('1065-detail','F1065　起身时前片横翘'),('1192-detail','F1192　袖口挤压腰侧'),('1344-detail','F1344　独立转身，掌部陷入侧裙')]),
 screen=image(r/'index.png','完整展示页 · 默认半身')+image(r/'mascot.png','桌面伙伴 · 本地模拟主页'),
 collar=''.join(image(Path('Collar/Frames')/f'master_V{v}_750.png',f'V{v} 母版 · F750')for v in (42,43)),
 links='<p>完整归档中的 Review/Motion.html 与 Collar/report.html 提供接触、锁骨的逐帧和射线复核。原始帧耗时在 Review/final*.json，浏览器角度在 Work/views43.json。</p>' if embed else '<nav><a href="../Site/index.html">角色展示</a><a href="../Site/mascot.html">桌面伙伴</a><a href="Motion.html">动作细查</a><a href="../Collar/report.html">肩颈与眼形</a><a href="../Wings/基石少女-V43-光羽与银发环拍.mp4">深浅背景环拍</a><a href="../基石少女-V43-全片同帧回归.mp4">全片对照</a><a href="../基石少女-V43-角色互动实录.mp4">互动实录</a></nav>')
 s=(p/'gallery.html').read_text('utf8')
 for k,v in inserts.items():
  assert '@@'+k+'@@'in s
  s=s.replace('@@'+k+'@@',v)
 assert '@@'not in s
 dst=Path('基石少女-V43-三方对照与验收.html')if embed else r/'Index.html'
 dst.write_text(s,'utf8')
 print(dst,dst.stat().st_size)
make(False)
make(True)

