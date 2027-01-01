from pathlib import Path
import base64,json,sys
p=Path(__file__).resolve().parent
s=(p.parent/'shared/v33/index.html').read_text('utf8')
s=s[:s.index('<section>')].replace("V33 站姿与衣装","V34 材质与光照").replace("V33　 ·　FORM & FIT","V34　 ·　LIGHT & SURFACE").replace("标准站姿与衣装","材质与光照")+"""<section><h2>观察建议</h2>
<p><b>先看眼神和发束。</b>　选择面部或虹膜，比较上睑下方的蓝紫过渡、金色中心和新增的角膜反光。转到侧面，检查前发与后颈内层在暗部是否容易分辨。</p>
<p><b>再看衣料和光羽。</b>　从白缎、胸针、袖口切换到皮鞋。切换到侧光，观察金属棱面、缎带和皮革的反射宽度。光羽薄膜的通透程度随视角改变。</p>
<details><summary>光照控制与对照条件</summary><p>同角度的两版使用相同正交相机、灯光与 Standard 色彩管理。中性光关闭附加逆光，侧光将主光从左前上方移至右前方。灰模使用单独的柔光环境。没有添加背景光效、锐化或景深。</p>
<p>在 Blender 中选择 13 · Studio，更改自定义属性 KeyX34、KeyY34、KeyZ34 与 StudioBacklight。面部在 A 站姿空间内计算柔化法线和明暗边界，观察时请移动相机。正式转头动画还需将坐标转换到头骨局部空间。</p></details>
<details><summary>保留成果和本轮边界</summary><p>独立重开后，V33 与 V34 在 655 个网格的基础坐标、311 个形态键、998 根骨骼以及受测服饰的 UV、拓扑与权重上均未检出变化。保留 V29 上睑弧度，两套眨眼各九档通过眼周检查。</p>
<p>站姿下头发与皮肤、服装与皮肤等受测组合未检出交叉。衣片内部、饰件装配处仍有 V33 已存在的交叠。极侧面发束仍有片感，视频 6 的逆光更强。网页实时版使用静态求值网格与近似材质，细小接触阴影、反射与透明叠层以 Blender 为准。</p></details></section>
"""+s[s.index('<footer>'):]
s=s[:s.index('const modes')]+"""const modes=['新旧对照','面部与材质','光照与灰模','环绕观察','原片与高清图'];
const sets=[
{studio:'半身',front:'正面',L30:'左 30°',R30:'右 30°',L45:'左 45°',R45:'右 45°',L90:'左侧',R90:'右侧',back:'背面',over:'俯视',under:'仰视',fashion:'正面衣装',mirror:'斜侧衣装',torso:'肩颈',plume:'腰后光羽'},
{face:'面部',eyes:'双眼',iris:'虹膜',Hfront:'全头',HL30:'左 30°',HR30:'右 30°',HL45:'左 45°',HR45:'右 45°',HL90:'左侧',HR90:'右侧',Hback:'后发',HbackL:'左后',HbackR:'右后',Hover:'俯看',Hunder:'仰看',nape:'耳侧',underhair:'后颈',chest:'前襟',bow:'胸饰',clasp:'领巾纹样',forearm:'袖口',ring:'指环',hip:'腰胯',wing:'光羽',knees:'膝部',socks:'长袜',shoes:'皮鞋'},
{face:'面部',studio:'斜侧',iris:'虹膜',torso:'肩颈',wing:'光羽',front:'全身',bow:'领巾',hip:'腰胯',underhair:'发尾',knees:'膝部'},
{},
{'plates/video':'三视频原帧','plates/compare':'同光对照','plates/surface':'衣料与光羽','plates/silver':'银发细节','plates/light':'换光','plates/ortho':'三视图','plates/rotation':'环绕总览','views/beauty/front':'高清正面','views/beauty/oblique':'高清斜侧','views/beauty/portrait':'高清半身'}];
let mode=0,selected=['studio','face','face','0','plates/video'],angle=0,timer,neutral=false,side=false;
"""+s[s.index('function path'):].replace("V33　/　48","V34　/　48")
s=s[:s.index(' if(mode<2)')]+""" if(mode<2){
  const opt=['front','torso','bow','hip','underhair','knees'].includes(k),dir=['face','wing','torso','studio'].includes(k);
  if(dir||opt)btn(tools,'默认光',()=>{neutral=side=false;draw()},!(side&&dir)&&!(neutral&&opt));
  if(opt)btn(tools,'关闭逆光',()=>{neutral=true;side=false;draw()},neutral);
  if(dir)btn(tools,'右前侧光',()=>{side=true;neutral=false;draw()},side);
  const su=neutral&&opt?'_N':side&&dir?'_R':'',lit=su==='_N'?'关闭逆光':su==='_R'?'右前侧光':'默认光';
  fig('V33　 / 　'+lit,'views/V33'+su+'/'+k);fig('V34　 / 　'+lit,'views/V34'+su+'/'+k);
  note='两版同光同机位。点击图像查看原尺寸，按 Esc 退出。'
 }else if(mode===2){
  if(['front','hip','knees','underhair','torso','face'].includes(k))fig('V34　/　灰模','views/V34_C/'+k);
  fig('V34　/　关闭逆光','views/V34_N/'+k);
  fig('V34　/　默认光','views/V34/'+k);
  if(['studio','face','torso','wing'].includes(k))fig('V34　/　右前侧光','views/V34_R/'+k);
  note='灰模使用统一不透明材质和独立柔光。右前侧光只改变主光方向。'
"""+s[s.index(' }else if(mode===3)'):]
(p/'index.html').write_text(s,'utf8')
if 'embed' in sys.argv:
 files={f.relative_to(p/'preview').with_suffix('').as_posix():'data:image/jpeg;base64,'+base64.b64encode(f.read_bytes()).decode('ascii') for f in (p/'preview').rglob('*.jpg')}
 (p/'review.html').write_text(s.replace('/*FILES*/{}',json.dumps(files,separators=(',',':'))),'utf8')
 print(len(files),'images')
