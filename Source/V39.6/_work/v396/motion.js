const A=@shots, M=@trace, $=s=>document.getElementById(s),V=$("v"),Y=$("sc"),z=$("chart"),c=z.getContext("2d");
const bound=f=>Math.max(701,Math.min(f,1276)),current=()=>bound(701+Math.floor(V.currentTime*24+.0001));
function draw(){let f=current(),k=f-701,h=$("measure").selectedIndex;
$("frame").textContent="F"+f;$("bar").value=f;
let m=Math.max(1,...M.D[h],...M.E[h]);c.fillStyle="#142539";c.fillRect(0,0,1040,109);
for(let [tag,col] of [["D","#f2c589"],["E","#7de3d0"]]){c.lineWidth=1.7;c.strokeStyle=col;c.beginPath();M[tag][h].forEach((y,i)=>c.lineTo(3+1034*i/575,103-98*y/m));c.stroke()}
c.fillStyle="#fff";c.fillRect(3+1034*k/575,0,1.6,107);$("readout").textContent="F"+f+"　所选量　"+M.D[h][k]+" → "+M.E[h][k]+"　　新版手臂与腿 / 内层交线 "+M.E[0][k]+" 对　　双腕最大偏移 "+M.E[5][k]+" mm"}
function seek(f){V.pause();V.currentTime=(bound(f)-700.7)/24;draw()}
function step(n){seek(current()+n)}
V.ontimeupdate=draw;V.onseeked=draw;V.onplay=function loop(){draw();if(!V.paused)requestAnimationFrame(loop)};
$("bar").oninput=e=>seek(+e.target.value);$("measure").onchange=draw;$("rate").onchange=e=>V.playbackRate=+e.target.value;
z.onclick=e=>seek(701+Math.round(e.offsetX/z.clientWidth*575));
function button(group,s,cb){let b=document.createElement("button");b.textContent=s;b.onclick=()=>{for(let r of $(group).children)r.className="";b.className="on";cb()};$(group).append(b);return b}
for(let [f,s] of [[701,"起点"],[719,"挥手"],[813,"鞠躬"],[895,"落座"],[965,"坐稳"],[1029,"起身"],[1079,"右手"],[1092,"行走"]])button("chap",s,()=>seek(f))
let marks={750:"保持腕高，观察锁骨、肩缝和左袖山。",844:"鞠躬时观察两手靠近和前襟受压。",915:"落座时手臂没有切入腿部，仍有手和衣片相交，注意后侧衣摆。",928:"屈髋阶段检查双手与深色侧裙的前后关系。",1000:"掌根接近裙面，两侧小指均已接触到衣面邻域。",1058:"右手掌心、掌根和部分手指仍切到外衣。",1065:"横翘前缘已经向下回落，左手无名指与小指仍有交线。",1079:"右手从裙侧移向腿部，主片首次连续穿腿的位置。",1082:"原版右手侵入最深的位置。新版最近采样顶点距腿面约 4.14 mm。",1085:"右手指形在腿侧重新可辨，外套边缘局部相交。",1088:"释放末段。手已离开腿侧，比较袖口外缘。",1192:"行走中衣片回落。检查长袖与腰侧叠合。"},point=1065,angle="X";
function refresh(){$("proof").src="data:image/jpeg;base64,"+A[(point+"").padStart(4,"0")+angle];$("focus").textContent="F"+point+"　"+marks[point]}
for(let i of Object.keys(marks)){let b=button("points","F"+i,()=>{point=+i;refresh()});if(+i===point)b.className="on"}
for(let [key,label]of Object.entries({F:"正面",S:"侧面",Q:"斜侧",X:"局部特写"})){let b=button("angles",label,()=>{angle=key;refresh()});if(key===angle)b.className="on"}
$("proof").onclick=e=>e.target.classList.toggle("big");$("jump").onclick=()=>{seek(point);V.scrollIntoView({block:"center"})}
function scan(t){Y.pause();Y.currentTime=(t+.3)/24}
$("sr").onchange=e=>Y.playbackRate=+e.target.value;
Y.ontimeupdate=()=>{let t=Math.min(71,Math.floor(Y.currentTime*24+.0001));$("sf").textContent=t<36?"左手 F"+(895+t):"右手 F"+(1019+t)};
draw();refresh()
