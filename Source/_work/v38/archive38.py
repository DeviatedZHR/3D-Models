import json,hashlib,shutil,zipfile,re,html
from pathlib import Path
p=Path(__file__).resolve().parent
root=p.parents[1]
output={"release.blend":"基石少女-v38-人体与服装动态.blend","motion.mp4":"基石少女-v38-连续动作演示.mp4","plates/edge.jpg":"基石少女-v38-01-前伸修复.jpg","plates/joints.jpg":"基石少女-v38-02-关节与衣饰.jpg","plates/action.jpg":"基石少女-v38-03-连续动作.jpg","z":"基石少女-v38-独立归档.zip"}
def sha(data):return hashlib.sha256(data).hexdigest()
def J(rel):return json.loads((p/(rel+'.json')).read_text('utf-8'))
files={}
def add(path,asname):assert asname not in files and path.is_file(),(path,asname);files[asname]=path
assert (p/'release.blend').read_bytes()==(p/'master.blend').read_bytes()
for rel,name in output.items():
 if rel=='z':continue
 assert sha((root/name).read_bytes())==sha((p/rel).read_bytes())
 add(p/rel,rel if rel!='release.blend' else 'master.blend')
add(p/'README.txt','README.txt')
add(root/'References/Keystone_MMD_Original/白毛少女/README_使用说明.txt','credits/README_使用说明.txt')
for f in ['accept','shoulder/master','shoulder/master_summary','hand/master_hands','tailor/integrated','master_design','master_speed','master_coverage','release_coverage','stride','wire','videoqa']:
 nm=f.replace('master_coverage','pre_stride_coverage')+'.json'
 add(p/(f+'.json'),'qa/'+nm)
for tag in ['final','old','inspect','extras']:
 for f in sorted((p/'views'/tag).glob('*.png')):
  if tag=='extras'and('867_'in f.name or '_coat' in f.name):continue
  add(f,'views/'+tag+'/'+f.name)
for i in [701,710,718,727,742,749,757,781,789,806,818,824,835,844,848,858,864,867,890,898,905,917,922,926,932,941,950,957,959,960,961,966,974,980]:
 add(p/f'views/motion/f{i:04d}.png',f'views/motion/f{i:04d}.png')
A=J('accept');assert A['same_face'] and not any(A['PMX'].values()) and A['v38']['rest_max_mm']==0
S=J('shoulder/master');T=J('shoulder/master_summary')
assert len(S)==285 and abs(max(r['seam'] for r in S.values())-T['seam']['all_max_mm'][0])<1e-5
assert len(J('release_coverage'))==280 and all(len(r)==3 for r in J('release_coverage').values())
assert J('hand/master_hands')['stats']['white_blue']['frames']==239
assert sha((p/'motion.mp4').read_bytes())==J('videoqa')['sha256']
def figure(f,cap):return f'<figure><a href="{f}"><img loading="lazy" src="{f}" alt="{cap}"></a><figcaption>{cap}</figcaption></figure>'
def strip(tag,nms,labels):return '<section>'+''.join(figure(f'views/{tag}/{n}.png',c) for n,c in zip(nms.split(),labels.split('|')))+'</section>'
h="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>基石少女 V38 · 动态验收</title>
<style>body{margin:auto;background:#101828;color:#f5f7ff;max-width:1180px;padding:4vw;font:17px/1.7 "Microsoft YaHei UI",sans-serif}h1{font-size:clamp(30px,4vw,57px);line-height:1.3;margin:10px 0 20px}h2{border-top:1px solid #334763;padding-top:1.3em;margin-top:2em}small,b,a{color:#8ee1d5}small{letter-spacing:.16em;font-weight:bold}nav{display:flex;flex-wrap:wrap;gap:18px;margin:1em 0 2em}video{max-height:76vh;display:block;width:100%;background:#0b1321}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px}figure{margin:0}img{display:block;width:100%;background:#34455c}summary{cursor:pointer;color:#a3ebe1}figcaption,p,pre{font:inherit;color:#c2cfe3;margin:.5em 0 1em}pre{white-space:pre-wrap;overflow-wrap:anywhere}button{font:inherit;color:#f4fcf9;margin:7px 3px 0 0;background:#213b51;padding:5px 12px;border:1px solid #40647b;border-radius:5px;cursor:pointer}button:hover{background:#315774}</style>
<small>KEYSTONE  /  V38  +  MOTION STUDY</small><h1>基石少女 · 人体与服装动态</h1>
<p>701—980 帧　 /　24 fps　 /　Blender 5.3.1　 /　Cycles 实渲</p>
<nav><a href="master.blend">可编辑工程</a><a href="motion.mp4">连续动作 MP4</a><a href="#reach">腋下短边</a><a href="#parts">关节与衣饰</a><a href="#pose">行走与起身</a><a href="#review">待复核细节</a><a href="README.txt">工程说明</a></nav>
<video id="movie" src="motion.mp4" controls muted playsinline></video><div id="nav"></div><p>点按帧号可暂停定位，播放时包含全部过渡帧。点按图片可查看原尺寸。</p>
<script>const movie=document.getElementById('movie');for(const [n,t] of [[701,'站姿'],[718,'前伸途中'],[727,'前伸'],[757,'松握'],[783,'迈步'],[835,'挥手'],[867,'弯腰'],[932,'屈膝'],[941,'落座'],[960,'起身'],[980,'复位']]){const el=document.createElement('button');el.textContent=n+' '+t;el.onclick=()=>{movie.pause();movie.currentTime=(n-701+0.3)/24};document.getElementById('nav').appendChild(el)}</script>
<h2 id="reach">01　腋下短边与袖根</h2><p>同一条边在完全前伸时从 17.706 mm 降至 <b>3.351 mm</b>。相对中性的长度倍率由 5.65 降至 1.07。复位保持 3.136 mm。</p>"""
h+=figure('plates/edge.jpg','同机位实渲和三圈局部网格投影。图中长度条按三维距离绘制。')
h+='<h2 id="parts">02　屈肘、转腕与衣饰</h2>'+figure('plates/joints.jpg','收拳采用松握。拇指独立旋转时，受检袖件位移为零。')
h+=strip('final','1_0_body 1_45_body 1_90_body 1_180_body','站姿正面|斜侧 45°|侧面 90°|背面 180°')
h+='<h2 id="pose">03　步态、挥手、落座与起身</h2>'+figure('plates/action.jpg','仅使用骨骼、权重和姿态修正，无衣料或头发物理。')
h+='<h2 id="review">04　仍需复核的角度</h2><p>肘袖局部边仍有较大拉伸，白内袖与蓝长袖仍有部分相交。第 959—961 帧的蓝缎与开襟存在交线，当前视角并不明显。</p>'
h+=strip('inspect','959_21_coat 960_21_coat 961_21_coat','959 · 起身|960 · 蓝缎下缘|961 · 领巾与开襟')
h+=strip('inspect','867_-30_arm 867_34_arm','867 · 弯腰左斜侧|867 · 弯腰右斜侧')
h+=strip('extras','713_-103_ax 732_20_arm 848_-20_wave 931_-50_seat','713 · 测量边最长时|732 · 屈肘前|848 · 挥手回收偏快|931 · 落座侧后')
h+=strip('final','941_87_hip 941_40_seat 964_50_hip','941 · 下摆衬条暗边|941 · 手与膝的间隙|964 · 起身侧面')
h+='<h2>检查说明与原始数据</h2><details><summary>展开制作与使用说明</summary><pre>'+html.escape((p/'README.txt').read_text('utf8'))+'</pre></details><nav>'+''.join(f'<a href="{k}">{k}</a>'for k in files if k.startswith('qa/'))+'</nav><p>原始 PMX《白毛少女》 · 宁嗲我叫那路多　 /　个人本地学习，遵守原作者<a href="credits/README_使用说明.txt">使用说明</a>。</p></html>'
(p/'index.html').write_text(h,'utf8')
add(p/'index.html','index.html')
assert all(q.startswith('#') or q in files for q in re.findall(r'(?:src|href)="([^"]+)"',h))
dest=root/output['z']
with zipfile.ZipFile(dest,'x')as z:
 sums={}
 for nm,f in files.items():
  data=f.read_bytes();sums[nm]=sha(data)
  z.writestr(nm,data,compress_type=zipfile.ZIP_DEFLATED if f.suffix in ['.json','.txt','.html']else zipfile.ZIP_STORED)
 z.writestr('sha256.txt',''.join(f'{s}  {nm}\n'for nm,s in sums.items()))
with zipfile.ZipFile(dest)as z:
 assert z.testzip()==None
 for nm,s in sums.items():assert sha(z.read(nm))==s
 print('CRC / SHA256 ok',len(z.namelist()),dest.stat().st_size,sha(dest.read_bytes()))
