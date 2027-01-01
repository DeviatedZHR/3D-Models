from pathlib import Path
p=Path('screen.html');s=p.read_text(encoding='utf-8-sig').replace('V34','V35').replace('取景</h2>','正交机位</h2>').replace('鞋袜</button>','鞋袜</button><button>光羽</button>')
s=s.replace('<section><label for="light">','<section><h2>Blender 灯光</h2><div id="lamp" class="row"><button>默认</button><button>右侧光</button><button>关逆光</button></div></section>\n<section><label for="light">')
s=s.replace('gap:17px','gap:13px').replace('padding:30px 22px','padding:18px 16px').replace('V35　/　标准 A 站姿','基石少女 / V35　标准 A 站姿')
s=s.replace('const clips=[[.84,1.8,1.14],[1.288,.858,.87],[1.528,.399,.374],[.38,.826,.527]];',"""const clips=[[.839,1.837,1.837*720/1080,0.,0.],[1.388,.65*918/1024,.65,0.,0.],[1.526,.313,.313*920/930,0.,-.01],[.306,.642,.642*760/1016,0.,.015],[.856,.683,.683*840/1024,.267,.12]];
const key=L=>[Math.atan2(L[0],-L[1])/rad,Math.atan2(L[2],Math.hypot(L[0],L[1]))/rad];
const lamps=[key([-.529547,-.358725,.768697]),key([.788,-.536,.311])];
let alt=lamps[0][1],lp=0;""").replace('az=-31,rim=.65','az=lamps[0][0],rim=1').replace('az=-31;rim=.65;','az=lamps[0][0];alt=lamps[0][1];rim=1;lp=0;')
s=s.replace('const [z,a,b]=','const [z,a,b,cx,cy]=').replace('l=basis(az,36.6)','l=basis(az,alt)').replace('v[0]*panX+v[1]*panZ,v[3]*panX+v[4]*panZ','cx+v[0]*panX+v[1]*panZ,cy+v[3]*panX+v[4]*panZ')
s=s.replace("['finish',style]","['finish',style],['lamp',lp]").replace('focus=i;zoom=1;','stop();if(i===4){yaw=153;el=4}else if(focus===4)yaw=el=0;focus=i;zoom=1;')
s=s.replace("$('spin').onclick=", """Array.from($('lamp').children).forEach((b,i)=>b.onclick=()=>{lp=i;[az,alt]=lamps[Number(i===1)];rim=i===2?0:1;lightDirty=true;update()});
$('spin').onclick=""").replace('az=+e.target.value;','lp=-1;az=+e.target.value;').replace('rim=+e.target.value','lp=-1;rim=+e.target.value')
p.write_text(s,'utf8')
p=Path('说明.txt')
p.write_text(p.read_text(encoding='utf-8-sig').replace('V34','V35').replace('V33','V35').replace('四种取景','五种取景').replace('共 836,218 个三角形，拆缝后 452,726 个顶点。','包含本轮深蓝色安全裤。'),'utf-8-sig')

