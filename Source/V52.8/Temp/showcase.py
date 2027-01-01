from pathlib import Path
base=Path("V52.7/Web")
target=Path("V52.8/Web")
s=(base/'show.html').read_text('utf8').replace("V52.7","V52.8")
s=s.replace('胸扣审阅<small>V52.8','胸扣审阅<small>V52.8').replace('K3 尺寸　/　胸前贴合、主环造型与金属纹理','圆角菱形　/　佩戴弧度、金属厚度与装配关系')
s=s.replace('Blender · 静态试衣　/　点击图片放大，方向键切换画面','Blender 静态审阅　/　点图放大，方向键切换')
s=s[:s.index("const titles=")]+"""const titles={H0:'原版',R2:'圆角菱形',C1:'原版倾角',C2:'自然浅弧',C3:'低曲率',D1:'轻度增厚',D2:'原版比例',D3:'加强浮雕'};
const label=c=>c;
const nameOf=c=>label(c)+' · '+titles[c];
const obj=(a,f)=>Object.fromEntries(a.map(k=>[k,f(k)]));
const modes={grid:'并排审阅',slide:'滑动对比',parts:'独立八向',gray:'灰模对比',assembly:'装配分解',cuts:'剖面测量',ref:'原画叠图',full:'全身姿态'};
const desc={H0:'观察原版星冠的起拱及翼根的厚度。',R2:'上一版圆角菱形，作为弧度对照。',C1:'对照原版的安装倾角和星冠曲面。',C2:'比较主环上缘和星冠的侧面弧度。',C3:'观察曲率减小时边缘与翻领的空隙。',D1:'观察主环和翼根的局部增厚。',D2:'对照原版右翼中段的厚度与高光。',D3:'对照侧壁、倒角与正面高光的宽度。'};
"""+s[s.index('const poses='):]
s=s[:s.index('const groups=')]+"""const groups={fit:['R2','C1','C2','C3'],form:[cfg.pick,'D1','D2','D3'],progress:['H0','R2',cfg.pick,cfg.form],main:['R2',cfg.form]};
const groupNames={progress:'版本沿革',fit:'弧度方案',form:'厚度方案',main:'与上版对照',custom:'自选'};
const s={mode:'grid',pose:'R',view:'detail',grid:[...groups.progress],slide:['R2',cfg.form],group:'progress',pos:50,opacity:46,
 ref:cfg.form,detail:true,outline:false,cut:'fit',level:'0',full:cfg.form,angle:'0',part:cfg.form,compare:'R2',orient:'45',style:'pair',
 grayAngle:'gray90',grayGroup:'form',material:'gray'};
"""+s[s.index('let gallery='):]
s=s.replace("s.group==='form'?'R 组沿用 '+cfg.pick+' 的贴合方案。切换正面和原画角度，比较主环及中心暗部。'","s.group==='form'?'D 组共用 '+cfg.pick+' 的弧度。切换右侧 90° 或灰模，观察翼中段厚度和主环层次。':s.group==='progress'?'先比较正面银饰，再切到左右 90° 查看胸扣弧度和翻领之间的间隙。'")

s=s.replace('const labels={fit:\'贴合剖面\',shape:\'造型剖面\'},n=s.cut===\'fit\'?0:1,list=n?groups.form:groups.fit,[w,h]=cfg.dims[s.cut];',"""const labels={fit:'弧度剖面',shape:'厚度剖面'};
 if(cfg.index.profile!==undefined)labels.profile='侧影与曲率';
 const n=Object.keys(labels).indexOf(s.cut),list=n?groups.form:groups.fit,[w,h]=cfg.dims[s.cut];""")
s=s.replace("for(let k in labels)register(k,labels[k]);","""for(let k in labels)register(k,labels[k]);
 if(s.cut==='profile')return '<div class="heading">'+line(buttons('cut',labels,s.cut)+button('zoom',n,'打开原图 ↗'))+'</div>'+hint('对比佩戴时的侧影与扣件自身的弧线。点图放大至对应位置，拖动浏览。')+profileTable(codes)+'<div class="card"><button class="plate" data-a="zoom" data-v="'+n+'"><img data-id="profile" alt="侧影与曲率" src="'+src('profile')+'"><span class="expand">↗</span></button></div>';""")
s=s.replace("['fit','shape','uv']","['fit','shape','profile']").replace("==='P2'","==='R2'").replace(":'P2'",":'R2'").replace("['P2',s.full","['R2',s.full").replace("s.full==='P2'","s.full==='R2'")
s=s.replace("({grid,slide,metal,ref:reference,cuts,full})","({grid,slide,parts,gray,assembly,ref:reference,cuts,full})")
s=s.replace("case 'materialSlide':s.mode='slide';s.slide=['P2',s.mat];s.pose='R';s.view=s.mview;break;","""case 'style':case 'orient':case 'grayAngle':case 'grayGroup':case 'material':s[a]=k;break;
 case 'step':s.orient=spin(Number(k));break;
 case 'part':case 'compare':{
   const other=a==='part'?'compare':'part';
   if(s[other]===k)s[other]=s[a];
   s[a]=k;break
 }
 case 'partSwap':[s.part,s.compare]=[s.compare,s.part];break;
 case 'assembleFocus':s.mode='assembly';break;
 case 'profile':s.cut='profile';s.mode='cuts';break;""")
s=s.replace("if(!$('modal').open)return;", """if(!$('modal').open){
 if(s.mode==='parts'&&s.style!=='all'&&!/SELECT|INPUT/.test(e.target.tagName)&&['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();act('step',e.key==='ArrowLeft'?-1:1)}
 return
}""")
s=s.replace("cfg.count+' 幅实渲","(cfg.count+cfg.partsCount)+' 幅实渲")
s=s.replace("case 'mat':case 'mview':","")
s=s.replace("s.grid=['P2',","s.grid=['R2',")
s=s[:s.index("function swatch()")]+(target/'showparts.js').read_text('utf8')+'\n'+s[s.index('function metrics(c)'):]
s=s.replace("function slide(){", "function slide(){\n return controls()+hint('拖动分隔线，或用滑块查看两端。',button('toGrid',0,'两版并排 →'))+slider([s.slide[0],s.slide[1]],imgFor,sourceTitle,poses[s.pose]+' · '+views[s.view])\n}\nfunction slider(list,imageKey,imageTitle,caption){")
i=s.index("function slider(")
j=s.index("const turns=")
chunk=s[i:j].replace("=s.slide,", "=list,").replace("s.slide.map", "list.map").replace("imgFor(", "imageKey(").replace("sourceTitle(","imageTitle(").replace("poses[s.pose]+' · '+views[s.view]", "caption").replace("controls()+hint('拖动分隔线，或用滑块查看两端。',button('toGrid',0,'两版并排 →'))+","")
s=s[:i]+chunk.replace("return \n ","return ")+s[j:]
s=s.replace("</style>",(target/'showparts.css').read_text('utf8')+"\n</style>")
s=s.replace("+preview(k,t)+(!full?", "+preview(k,t)+(!full&&v!=='0'&&v!=='35'&&v!=='90'?chips(c):'')+(!full?")
s=s.replace('const i=register(k,t);','const i=register(k,t),[w,h]=cfg.dims[k];')
s=s.replace('''><img src="'+src(k)+'" data-id="''','''><img width="'+w+'" height="'+h+'" src="'+src(k)+'" data-id="''')
s=s.replace("cards(ps.map(p=>card(s.full,p,s.angle,true)))","cards(ps.map(p=>card(s.full,p,s.angle,true)))+poseMeasurements(ps,s.full)+extraAngles(s.full)")
(target/'show.html').write_text(s,encoding='utf8')
