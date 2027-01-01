from pathlib import Path
import base64,json,sys
p=Path(__file__).resolve().parent
s=(p.parent/'v34/index.html').read_text('utf8')
s=s[:s.index('<section>')].replace('V34 材质与光照','V35 标准站姿定稿').replace("V34　 ·　LIGHT & SURFACE","V35　 ·　FINAL FIT").replace('材质与光照','标准站姿定稿')+"""<section><h2>定稿复核</h2>
<p><b>发束。</b>　先在侧发两组特写中看脸颊和耳下的弧度。主发形态键局部调整 20 组发束，右侧外束截面从约 41.0 × 5.2 毫米变为 35.8 × 7.0 毫米。仍保留有意的分束与薄梢。</p>
<p><b>肩袖和裙片。</b>　衣片初步分开后肩部曾露出细缝。点击图版中的「肩缝接合」查看中间试样。15 件原裁片相互交叉由 488 对降至 0，自交由 278 对降至 1。单独添加的肩缝连接布与原裁片有 27 对接合接触，未计入上述同口径统计。</p>
<p><b>内层。</b>　安全裤由腿部曲面制版，接入现有髋腿权重，厚度为 0.62 毫米。1,612 个站姿测试点沿法线向外采样均命中布面，未检出与腿部及受测裙片相交。衣物单件图不包含人体。</p>
<details><summary>几何保留与参考差异</summary><p>面部、睫毛及上眼眶延续 V34，原 311 个形态键与 998 根骨骼保持。两套眨眼各九档复测。视频 8 用于正面和衣装，视频 6 用于近景，视频 7 辅助判断肩领。原始 PMX 用于裁片对应，佩丽卡只作曲面与细节标准，比较时保留各自材质和姿态。</p></details>
<details><summary>保留的交叠、网页差异与动画准备</summary><p>后肩翻领厚边仍有一对内部自交。主发内部交叉由 5,129 降至 4,632 对，主发与内衬之间未检出交叉。胸针穿环与翻领、蓝缎的局部装配交叠有所增加。未对特殊姿势或动态碰撞做定稿保证。</p>
<p>独立实时预览使用静态网格和近似着色。五组同机位实测不透明区的 8 位通道平均绝对差为 5.86 至 7.83。网页颈部阴影较浅，银发、金属及光羽仍有差异。单独的滑块对照页保留实际浏览器与 Blender 画面。</p></details></section>
"""+s[s.index('<footer>'):]
s=s[:s.index('const modes')]+"""const modes=['新旧对照','面部与材质','光照与灰模','环绕观察','原片与高清图'];
const sets=[
{studio:'半身',front:'正面',L30:'左 30°',R30:'右 30°',L45:'左 45°',R45:'右 45°',L90:'左侧',R90:'右侧',back:'背面',over:'俯视',under:'仰视',fashion:'正面衣装',mirror:'斜侧衣装',torso:'肩颈',plume:'腰后光羽'},
{sideL:'左侧发束',sideR:'右侧发束',hood:'肩缝',stitch:'衣襟',hem:'后腰与裙摆',face:'面部',eyes:'双眼',iris:'虹膜',Hfront:'全头',HL30:'左 30°',HR30:'右 30°',HL45:'左 45°',HR45:'右 45°',HL90:'左侧',HR90:'右侧',Hback:'后发',HbackL:'左后',HbackR:'右后',Hover:'俯看',Hunder:'仰看',nape:'耳侧',underhair:'后颈',chest:'前襟',bow:'胸饰',clasp:'领巾纹样',forearm:'袖口',ring:'指环',hip:'腰胯',wing:'光羽',knees:'膝部',socks:'长袜',shoes:'皮鞋'},
{sideL:'侧发左',sideR:'侧发右',hood:'肩缝',stitch:'衣襟',face:'面部',studio:'斜侧',iris:'虹膜',torso:'肩颈',wing:'光羽',front:'全身',bow:'领巾',hip:'腰胯',underhair:'发尾',knees:'膝部'},
{},
{'plates/video':'三视频原帧','plates/compare':'同光对照','plates/hair':'侧发细节','plates/seams':'肩缝接合','plates/guard':'安全裤','plates/reference':'原 PMX 与佩丽卡','plates/light':'换光','plates/ortho':'三视图','plates/rotation':'环绕总览','views/beauty/front':'高清正面','views/beauty/oblique':'高清斜侧','views/beauty/portrait':'高清半身'}];
let mode=0,selected=['front','sideL','hood','0','plates/video'],angle=0,timer,neutral=false,side=false;
"""+s[s.index('function path'):].replace("V34　/　48","V35　/　48")
s=s[:s.index(' if(mode<2)')]+""" if(mode<2){
  const opt=['front','torso','bow','hip','underhair','knees'].includes(k),dir=['face','wing','torso','studio'].includes(k);
  if(dir||opt)btn(tools,'默认光',()=>{neutral=side=false;draw()},!(side&&dir)&&!(neutral&&opt));
  if(opt)btn(tools,'关闭逆光',()=>{neutral=true;side=false;draw()},neutral);
  if(dir)btn(tools,'右前侧光',()=>{side=true;neutral=false;draw()},side);
  const su=neutral&&opt?'_N':side&&dir?'_R':'',lit=su==='_N'?'关闭逆光':su==='_R'?'右前侧光':'默认光';
  fig('V34　 / 　'+lit,'views/V34'+su+'/'+k);fig('V35　 / 　'+lit,'views/V35'+su+'/'+k);
  note='两版同光同机位。点击图像查看原尺寸，按 Esc 退出。'
 }else if(mode===2){
  if(['front','hip','knees','underhair','torso','face','sideL','sideR','hood','stitch'].includes(k))fig('V35　/　灰模','views/V35_C/'+k);
  if(!['sideL','sideR','hood','stitch'].includes(k))fig('V35　/　关闭逆光','views/V35_N/'+k);
  fig('V35　/　默认光','views/V35/'+k);
  if(['studio','face','torso','wing'].includes(k))fig('V35　/　右前侧光','views/V35_R/'+k);
  note='灰模使用统一不透明材质和独立柔光。右前侧光只改变主光方向。'
"""+s[s.index(' }else if(mode===3)'):]
(p/'index.html').write_text(s,'utf8')
if 'embed' in sys.argv:
 files={f.relative_to(p/'preview').with_suffix('').as_posix():'data:image/jpeg;base64,'+base64.b64encode(f.read_bytes()).decode('ascii') for f in (p/'preview').rglob('*.jpg')}
 (p/'review.html').write_text(s.replace('/*FILES*/{}',json.dumps(files,separators=(',',':'))),'utf8')
 print(len(files),'images')
