import base64,html,json,os,hashlib,re
from pathlib import Path
p=Path(__file__).resolve().parent
os.chdir(p.parent)
def read(name):return (Path('Review')/name).read_text('utf-8-sig')
hero=base64.b64encode((p/'Look/frames/hero1.png').read_bytes()).decode()
stills=base64.b64encode((p/'videoqa.jpg').read_bytes()).decode()
gar=read('garment.html'); clip=read('clips.html');look=read('looks.html')
summary=json.loads((p/'Truth/BlenderRoundtrip/MeshAudit.json').read_text())
assert summary['status']=='PASS' and summary['covered']==5886865 and summary['fitCount']==366
assert len(re.findall(r'class="gc-row"',gar))==13
assert json.loads((p/'Truth/FaultInjected/MeshAudit.json').read_text())['status']=='FAIL'
s="""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>基石少女 · V41 迁移验收</title><meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root{color-scheme:dark;--ink:#e7edf8;--sea:#87e6d7;--hint:#b6c4d8;--amber:#ffd697;--line:#30465c}
*{box-sizing:border-box}body{margin:0;background:#0b1420;color:var(--ink);font:16px/1.76 "Segoe UI","Microsoft YaHei UI",sans-serif}
html{scroll-padding-top:76px}#wrap{width:min(94vw,1440px);margin:auto;padding:20px 0 62px}
#nav{display:flex;align-items:center;gap:10px 24px;overflow:auto;white-space:nowrap;background:#0b1420f5;position:sticky;top:0;padding:14px 2px;z-index:20;border-bottom:1px solid var(--line)}
#nav a,.panel a{color:var(--sea);text-underline-offset:5px}#nav b{margin-right:auto;color:#ffdead;letter-spacing:.1em}
#head{display:grid;grid-template-columns:1.2fr 1fr;align-items:center;gap:4%;padding:28px 0}
#head small,.tag{font:600 14px/2.1 Consolas,monospace;color:var(--sea);letter-spacing:.13em}
#head h1{font-size:clamp(32px,4.4vw,60px);line-height:1.21;margin:10px 0 21px;letter-spacing:-.025em}
#head p,.panel p{color:var(--hint);margin:.45rem 0 .9rem}#head p{font-size:17px}
#head figure{position:relative;margin:0}#head img{width:100%;border-radius:14px;display:block}#head figcaption{position:absolute;bottom:0;left:0;right:0;padding:10px 18px;border-radius:0 0 14px 14px;background:#0b1420cf;color:#b8cdea}
#head strong,.panel strong{color:var(--amber)}.panel{margin:0 0 22px;border:1px solid var(--line);background:#111e2e;border-radius:16px;padding:clamp(15px,3vw,40px)}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;border:1px solid var(--line);background:var(--line);margin-bottom:25px;border-radius:12px;overflow:hidden}
.grid div{padding:17px 23px;background:#142335;color:var(--hint)}.grid b{display:block;font:600 clamp(23px,2.1vw,34px)/1.45 Consolas,monospace;color:var(--sea)}
.panel h2{margin:6px 0 15px;font-size:clamp(22px,2.3vw,32px);line-height:1.3} .panel h3{margin:1.3em 0 .25em}
.panel table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;line-height:1.6}.panel td,.panel th{text-align:left;border-bottom:1px solid var(--line);padding:10px 12px;vertical-align:top}.panel th{color:var(--sea)}
.twocol{display:grid;grid-template-columns:1fr 1fr;gap:4%}.scroll{overflow:auto}video{display:block;background:#101725;width:100%;max-height:77vh;border-radius:9px}
.panel button,.panel input{background:#243750;border:1px solid #46647a;color:#eef4ff;padding:8px 13px;border-radius:6px;margin:4px;cursor:pointer;max-width:100%}button:hover{filter:brightness(1.2)}
.panel .tip{padding:10px 18px;border-left:3px solid #e3b982;color:#ffe3af;background:#26283a}summary{cursor:pointer;color:var(--sea)}.panel code{color:#dce2ff}footer{color:var(--hint);font-size:14px}
@media(max-width:800px){#head,.twocol{grid-template-columns:1fr;gap:5px}.grid{grid-template-columns:repeat(2,1fr)}.grid div{padding:10px 13px}#nav{gap:16px}#nav b{display:none}}
@media(min-width:850px){#garment41 .gc-row.ready{grid-template-columns:repeat(3,minmax(0,1fr))!important}}
</style></head>
<body><div id="wrap"><nav id="nav"><b>KEYSTONE　41</b><a href="#head">结论</a><a href="#film">连续动作</a><a href="#mesh">模型保真</a><a href="#clips41">独立片段</a><a href="#style">材质灯光</a><a href="#compare">衣装与 C 组</a><a href="#next">性能与复核</a></nav>
<header id="head"><div><small>UNITY URP　/　2026.12.27　/　LOD 0</small>
<h1>基石少女<br>从制作母版到实时角色</h1>
<p><strong>离线迁移与回读已完成，Unity 实机验收待测。</strong></p>
<p>角色仍保留 V40 的动作幅度与原始服饰。将六段独立动作接回正确的有符号形态曲线后，最大顶点偏差降到 0.0031 毫米以内。最需要复核的画面仍是起身时双手与前襟的接触。</p>
<p>本机只找到 Unity Hub 2.4.4.0。已检查 C 至 F 盘可读目录和常见安装位置，未发现可运行的 Editor，账户授权情况未知。工程目标为 Unity 6000.0.62f1、URP 17.0.4、线性色彩。安装、包解析、Unity 编译及运行尚未发生。</p></div>
<figure><img alt="WARP 使用新着色代码绘制的近景" src="data:image/png;base64,@@HERO@@"><figcaption>W　·　V41 离线 HLSL 预览</figcaption></figure></header>
<div class="grid"><div><b>156</b>骨骼，单点最多四权重</div><div><b>404</b>形态键，含 366 条 Fit</div><div><b>64 × 2</b>基础与风格化材质</div><div><b>576</b>逐帧检查，24 fps</div></div>
<section id="film" class="panel"><div class="tag">01　/　MOTION</div><h2>同一时刻看动作、轮廓和着色</h2>
<p>A 为 V40 制作母版，B 为 V40 游戏运行版，均用 Blender Cycles。W 用 Full.fbx 回读网格和 V41 着色代码，通过 D3D11 WARP 软件光栅化。W 中没有场景座椅。材质响应、灯光模型和抗锯齿条件不同，几何和动作可以同帧对照。</p>
<video controls preload="none" playsinline id="movie" src="基石少女-V41-原速动作对照.mp4"></video>
<div id="timeline"><button data-f="750">挥手　750</button><button data-f="844">鞠躬　844</button><button data-f="928">坐下　928</button><button data-f="1000">坐稳　1000</button><button data-f="1058">掌侧　1058</button><button data-f="1065">前裙　1065</button><button data-f="1082">过渡　1082</button><button data-f="1192">行走　1192</button><button id="slow">0.25× / 1×</button></div>
<p>2528 × 1128，24 秒，无声。实测全部 576 帧可解码，三列前景逐帧存在。若 HTML 单独下载，请选择同名 MP4。<input type="file" id="vfile" accept="video/mp4"></p>
<details><summary>直接查看八个时刻的原视频解码缩图</summary><img width="100%" src="data:image/jpeg;base64,@@STILLS@@" alt="八处动作抽查"></details></section>
<section class="panel" id="mesh"><div class="tag">02　/　DEFORMATION</div><h2>先验证变形，再评价材质</h2>
<div class="scroll"><table><tr><th>核验对象</th><th>离线结果</th><th>证据边界</th></tr>
<tr><td>绑定与朝向</td><td>10 份 FBX 逐骨层级与 CSV 一致。Keystone 容器下有 Root。身高 1.680702 m，F1 鞋底约 0。</td><td>BindMatrices.json 少 Root。保留原文件，按静置骨架补一份含单位矩阵的 156 项对照表。</td></tr>
<tr><td>根位移</td><td>Full 5.510171 m，Walk 5.474555 m。首末样本相隔 23.95833 s。</td><td>取水平净位移。展示控制器只按 Clip 推进，不再对父层累加根运动。</td></tr>
<tr><td>蒙皮后顶点</td><td>5,886,865 个样本，RMS 0.02759 mm，峰值 0.05423 mm。F1 独立误差峰值 0.000858 mm。</td><td>V40 运行版对照 Blender 冷回读。13 个主片时刻全量，其余每帧抽 8,537 点。压缩坐标误差上限 0.05274 mm，不能据此区分更细差异。</td></tr>
<tr><td>贴图与属性</td><td>100 个 UV 层、21 个色层均在 Blender 回读。18 个网格含颜色，3 个双层均为全白。有效角法线最大差 0.803°。</td><td>Game_0538 一对重叠三角面回读少一面并出现三个零法线角。原 FBX 该处无零法线。Unity 要查拆点及法线。</td></tr>
<tr><td>数据链路</td><td>Roslyn 测试两版 KeystoneClips.cs。171,990 个键值一致，82,957 个负值保留。12 份编辑器范围源码、7 份运行时源码通过 C# 9 语法解析。</td><td>测试用替身实现编辑器类型。Unity 程序集编译、Generic 导入、着色器构建与 BakeMesh 尚待运行。</td></tr>
</table></div>
<div class="twocol"><div><h3>四个关键负值均通过离线复核</h3><table><tr><th>源帧</th><th>修正键</th><th>权重 %</th></tr>
<tr><td>736</td><td>Fit_0938_01</td><td>−100</td></tr><tr><td>758</td><td>Fit_0538_01</td><td>−98.693024</td></tr><tr><td>1057</td><td>Fit_0946_00</td><td>−100</td></tr><tr><td>1058</td><td>Fit_0538_00</td><td>−100</td></tr></table></div>
<div><h3>验证程序能否发现异常</h3><p>离线向测试副本注入 3 mm 发束偏移，并将 F1058 的 −100 截成零。检查器报告失败，最大顶点差 3.000 mm，形态权重差 100 个百分点。正式文件与输出均未应用该改动。</p><p>Full 的 105,291 个负样本逐个检查。保留符号，未拆分正负形态或缩减动作幅度。</p></div></div></section>
@@CLIP@@
<section id="style" class="panel"><div class="tag">03　/　LIGHT & MATERIAL</div><h2>从中性光到侧逆光</h2>
<p>点击下方实渲图可放大。SDF 受头部方向和光向共同控制。近景保留金色瞳心和眼睑层次，逆光时发顶仍偏亮，颊边细发在无抗锯齿的实机环境中需要重点复核。W 使用 4× MSAA，工程第一轮约定为 1×。</p>
<iframe title="材质与灯光实渲图集" style="width:100%;height:84vh;border:1px solid #35465b;border-radius:9px" srcdoc="@@LOOK@@"></iframe></section>
<section id="compare" class="panel"><div class="tag">04　/　CONTACT</div><h2>衣片交线与画面可见度分开判断</h2>
<p>以下保留 A、B 两版同机位图。勾选交线分类查看位置。几何交线、近表面投影长度、肉眼可见穿插是三种不同的量。参考帧以外不外推。</p>
<p class="tip">C 组待实测。使用展示场景按 P 生成的 Capture 文件夹，可在下方原位加入 Unity 同帧图。只在浏览器本地读取，要求场次记录、完成标记、帧号与尺寸均匹配。</p>
<input type="file" id="captures" webkitdirectory multiple><button id="variant">C 组切换 Base / Toon</button> <span id="loaded">尚未导入实机图</span></section>
@@GAR@@
<section id="next" class="panel"><div class="tag">05　/　RELEASE GATE</div><h2>交付边界与实机待办</h2>
<table><tr><th>项目</th><th>当前交付</th><th>实机通过条件</th></tr>
<tr><td>角色</td><td>工程源码、Stage/Keystone41.prefab 加载入口、Showroom.unity、导入与角色生成器</td><td>在 Editor 中生成带网格的 Actor 和 FullImport，打开展示场景并验证动作路径与表情复位。</td></tr>
<tr><td>保真</td><td>压缩世界坐标基准、统一相机、数值与图像采集工具</td><td>完成 MeshAudit、BindMeshAudit、HoldMeshAudit 和 Segments。检查峰值顶点 1 mm、根漂移 0.5 mm 与形态 0.05 个百分点门槛。</td></tr>
<tr><td>画面</td><td>两套共 128 个材质、7 张源贴图、ShaderLab 与 HLSL、头部朝向更新</td><td>实测发丝透明排序、转头阴影和虹膜反光，判断 F1058 与 F1065 的 B/C 区别。暂不对预烘焙部件追加物理。</td></tr>
<tr><td>1080p</td><td>全身、半身、面部各热身 120 帧，计划记录 480 帧</td><td>CPU、GPU、FPS、Draw Calls、SetPass、蒙皮、BlendShape、内存均待测。60 fps 为目标。未报告假定性能值。</td></tr></table>
<h3>下一次评估建议</h3>
<p>先在兼容的 Unity 6 Editor 里建立 C 组。若顶点准确而颜色偏离，检查贴图色域、主光、透明排序及头部参数块。若仅 C 组形变偏离，依次看 Root、非根平移、负权重和采样时刻。A/B 共存的前襟接触优先回到母版解决。F1065 的 B 组新增交线再回到袖裙权重与局部形态复核。</p>
<p>实机通过以后再考虑 V42。拆分硬切与自然衔接，安排独立转身和座椅接触复验。先定位实测瓶颈，再缩减材质批次或接入单组未烘焙发梢。</p>
<details><summary>工具、资料及使用边界</summary><p>工程目标与操作详见《基石少女-V41-启动与复测.md》。参考 <a href="https://unity.com/releases/editor/whats-new/6000.0.62f1">Unity 6</a>、<a href="https://docs.unity3d.com/Packages/com.unity.render-pipelines.universal@17.0/manual/index.html">URP 17</a>、<a href="https://docs.unity3d.com/6000.0/Documentation/ScriptReference/SkinnedMeshRenderer.BakeMesh.html">BakeMesh</a>、<a href="https://docs.unity3d.com/6000.0/Documentation/Manual/urp/User-Render-Requests.html">渲染请求</a>和<a href="https://docs.unity3d.com/6000.0/Documentation/Manual/frame-timing-manager.html">帧计时文档</a>。上述网页用于接口与版本核对。</p><p>白毛少女 PMX 原作者宁嗲我叫那路多。角色相关资源归鹰角网络及相应权利人。动作来自 Bandai Namco Research Motion Dataset、CMU 与 HOLD。保留源文件内署名、许可与用途限制，限本地个人非商业学习研究，禁止再分发和训练。</p></details></section>
<footer>KEYSTONE　/　V41　　离线结果已核验　·　实机结论保留　·　未进入 V42</footer></div>
<script>
const el=k=>document.getElementById(k),v=el('movie');
el('vfile').onchange=e=>{if(e.target.files[0])v.src=URL.createObjectURL(e.target.files[0])};
el('slow').onclick=()=>v.playbackRate=v.playbackRate===1?.25:1;
for(const b of document.querySelectorAll('[data-f]'))b.onclick=()=>{v.pause();const seek=()=>v.currentTime=(+b.dataset.f-701+.1)/24;if(v.readyState)seek();else{v.onloadedmetadata=seek;v.load()}};
let chosen=[],base=false;
async function mount(){
 const message=el('loaded');
 document.querySelectorAll('.c41').forEach(n=>{URL.revokeObjectURL(n.querySelector('img').src);n.remove()});
 const rows=Array.from(document.querySelectorAll('#garment41 .gc-row'));rows.forEach(n=>n.classList.remove('ready'));
 const get=n=>chosen.find(f=>f.webkitRelativePath.split('/').slice(1).join('/')===n);
 if(!get('Session.txt')||!get('Complete.txt')){message.textContent='需要单次采集的完整 Capture 文件夹';return;}
 let total=0;const figs=[];
 for(let i=0;i<rows.length;i++){
  const src=rows[i].querySelector('img[alt^="B"]');
  const key=src.alt.match(/F([0-9]+)/)[1].padStart(4,'0');
  const file=get((i<2?'Detail/':'Frames/')+'C_'+key+(base?'_Base':'')+'.png');
  if(!file)continue;
  const pic=new Image();pic.src=URL.createObjectURL(file);try{await pic.decode()}catch(e){URL.revokeObjectURL(pic.src);continue}
  if(pic.naturalWidth!==+src.getAttribute('width')||pic.naturalHeight!==+src.getAttribute('height')){URL.revokeObjectURL(pic.src);continue}
  const fig=document.createElement('figure'), box=document.createElement('div'),caption=document.createElement('figcaption');
  fig.className='c41';box.className='gc-stage';caption.textContent='C　Unity 来图　F'+key+(base?'　Base':'　Toon');
  box.append(pic);fig.append(box,caption);rows[i].append(fig);rows[i].classList.add('ready');total++;
 }message.textContent='已载入 '+total+' / 13 组，按场次核查';
}
el('captures').onchange=e=>{chosen=Array.from(e.target.files);mount()};
el('variant').onclick=()=>{base=!base;mount()};
</script></body></html>"""
s=s.replace('@@HERO@@',hero).replace('@@STILLS@@',stills).replace('@@CLIP@@',clip).replace('@@LOOK@@',html.escape(look,quote=True)).replace('@@GAR@@',gar)
out=Path('基石少女-V41-迁移验收.html')
out.write_text(s,encoding='utf-8')
print(out,out.stat().st_size,flush=True)
