function cuts5311(el, data) {
  'use strict';
  // The host owns only this wrapper. Closing the tab removes the complete view.
  const wrap=document.createElement('div');
  el.replaceChildren(wrap);
  const root=wrap.attachShadow({mode:'open'});
  const layers=[['facing','肩口内贴边','#df4669'],
    ['skin','人体','#bc6552'], ['dress','白裙','#008775'], ['coat','外衣','#234dad'],
    ['lapel','翻领','#8747bd'], ['arm','袖片','#267eb6'], ['seam','连接片','#b53075'],
    ['buckle','胸扣','#966708'], ['mount','底托与固定件','#593b29'], ['bow','丝带','#3b9cb9'],
    ['skirt','叠裙','#4b395b'], ['short','安全裤','#557183'], ['stock','袜鞋','#415d7a'],
    ['trim','配饰','#d58b21'], ['head','头部与头发','#718092'], ['plume','光羽','#7383c4']
  ];
  const colors=Object.fromEntries(layers.map(a=>[a[0],a[2]]));colors.limb=colors.skin;
  const vs=Object.keys(data.versions), poses=data.poseOrder;
  const st={v:vs[vs.length-1],ref:vs[0],frame:160,axis:'x',x:76,z:493,probeX:76,probeZ:493,view:'knee',front:1,overlay:vs.length>1,fill:true,zoom:1,dx:0,dy:0,hidden:new Set()};
  const $=s=>root.querySelector(s), fin=Number.isFinite, gridCache=new Map();
  const fixed=v=>fin(v)?v.toFixed(1):'—';
  function decode(i){
    if(i==null)return [];
    if(gridCache.has(i))return gridCache.get(i);
    const s=atob(data.pool[i]);let j=0,px=0,py=0,ret=[];
    function vu(){
      let u=0,k=0,c;do{c=s.charCodeAt(j++);u|=(c&127)<<k;k+=7}while(c&128);
      return u;
    }
    function d(){const u=vu();return (u>>>1)^-(u&1)}
    while(j<s.length){
      const n=vu(),arr=[];
      for(let a=0;a<n;a++){px+=d();py+=d();arr.push([px/data.scale,py/data.scale])}
      ret.push(arr)
    }
    gridCache.set(i,ret);return ret
  }
  root.innerHTML=`<style>
  :host{display:block;color:#1b3049;font:14px/1.5 "Microsoft YaHei UI","PingFang SC",system-ui,sans-serif;--blue:#193653;--green:#046c66;--border:#d4dfe9;--meta:#526781}
  *{box-sizing:border-box}
  button,select,input{font:inherit;color:inherit;border:1px solid var(--border);border-radius:7px;background:white;min-width:0}
  button,select{padding:6px 10px;cursor:pointer}
  button:hover,select:hover{border-color:#779eaa;background:#eef7f8}
  button:focus-visible,select:focus-visible{outline:2px solid var(--green);outline-offset:2px}
  button.on{background:var(--green);border-color:var(--green);color:white}
  button:disabled, select:disabled{opacity:.5;cursor:default}
  .shell{display:grid;gap:11px}
  .box{background:#fff;border:1px solid var(--border);border-radius:13px;min-width:0;overflow:hidden}
  .controls{padding:11px 15px;display:grid;gap:10px}
  .row,.group{display:flex;align-items:center;gap:7px;flex-wrap:wrap}
  .spread{justify-content:space-between}
  .group i, .note, .subtitle{font-size:13px;color:var(--meta);font-style:normal}
  .group i{margin-left:5px}
  .group i:first-child{margin-left:0}
  .split{display:grid;grid-template-columns:minmax(0,1fr) 308px;gap:12px;align-items:start}
  .heading{padding:11px 15px;border-bottom:1px solid var(--border);background:#f8fafc}
  .heading strong{font-size:16px;letter-spacing:.02em}
  .legend{display:flex;gap:5px;flex-wrap:wrap;padding:8px 13px}
  .legend button{font-size:13px;padding:3px 7px;border-color:transparent;white-space:nowrap}
  .legend button.off{opacity:.52;text-decoration:line-through}
  .legend button.empty{opacity:.4}
  .legend em,.sample{display:inline-block;width:16px;vertical-align:middle;border-top:3px solid var(--c);margin-right:6px}
  .sample{--c:#244c76;width:22px;border-top-width:2px}.sample.dash{border-top-style:dashed}
  .pill{color:#0a665c;background:#ddf1ed;padding:3px 8px;border-radius:5px;font-size:12px;font-weight:600}
  #plot{width:100%;height:clamp(385px,49vh,635px);overflow:hidden;background:#fbfdff;touch-action:none;user-select:none;cursor:crosshair}
  #plot svg{width:100%;height:100%;display:block}
  .help{border-top:1px solid var(--border);padding:9px 14px;background:#fafcfd}
  .measure{padding:14px}
  h3{margin:0;font-size:16px}
  p{margin:8px 0}
  .measure .row{margin:6px 0}
  .meter{position:relative;display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:11px 0}
  .meter div{background:#f0f7f6;border-radius:9px;padding:10px}
  .meter div:last-child{background:#edf3fc}
  .meter b{display:block;font-size:24px;color:#056e62;line-height:1.28;font-variant-numeric:tabular-nums}.meter div:last-child b{color:#234dad}
  .meter small{font-size:12px;color:#39566c;display:block}
  .meter small span{white-space:nowrap}
  table{width:100%;border-collapse:collapse;font-size:13px;white-space:nowrap;font-variant-numeric:tabular-nums}
  th,td{padding:7px 3px;text-align:right;border-bottom:1px solid #e6ebf0}
  th{font-weight:500;color:var(--meta)}th:first-child,td:first-child{text-align:left}
  td:last-child{font-weight:600;color:var(--green)}
  .slider{display:flex;gap:8px;align-items:center;margin:10px 0}input[type=range]{flex:1;accent-color:var(--green)}input[type=number]{width:78px;padding:4px 2px 4px 7px}
  .measure #key{font-weight:600;color:#284768;line-height:1.35}
  .note{line-height:1.65}
  .profile{display:inline-block;width:10px;height:10px;margin-right:6px;border-radius:2px;vertical-align:baseline;background:var(--c)}
  .bottom{padding:12px 15px}
  .bottom b{color:var(--green)}
  @media(max-width:1000px){.split{grid-template-columns:minmax(0,1fr) 273px}.measure{padding:10px}.meter div{padding:8px}.controls{padding:11px}}
  @media(max-width:775px){.split{grid-template-columns:minmax(0,1fr)}#plot{height:430px}.legend{padding:6px}button,select{font-size:13px;padding:6px 8px}.heading{padding:10px}.controls{padding:10px}.group{gap:5px}.group i{margin-left:0}.meter b{font-size:22px}}
  </style>
  <div class="shell"><div class="box controls">
  <div class="row spread"><div id="variants" class="group"></div><div id="modes" class="group"></div></div>
  <div class="row spread"><div id="planes" class="group"></div><div id="areas" class="group"></div></div>
  </div>
  <div class="split">
    <div class="box">
      <div class="heading row spread"><strong id="title"></strong><div id="versions" class="group note"></div></div>
      <div id="legend" class="legend"></div>
      <div id="plot" role="img" aria-label="人体与服装三角面剖面图，单击移动测线"></div>
      <div class="help note row spread"><span>单击剖面移动测线，拖动平移，滚轮缩放</span><div class="group" id="zoom"></div></div>
    </div>
    <aside class="box measure">
      <div class="row spread"><h3>沿测线间距</h3><span class="pill">单位 mm</span></div>
      <div id="probe" class="row spread"></div>
      <div class="row"><span id="varlabel"></span><b id="key"></b></div>
      <div class="slider"><input id="slide" aria-label="测线" type="range" step="1"><input id="num" aria-label="测线坐标" type="number" step="1"></div>
      <div id="readout"></div>
    </aside>
  </div>
  <div class="note box bottom" id="summary"></div></div>`;
  const option=(list,val,fn)=>list.map(k=>'<option value="'+k+'"'+(val===k?' selected':'')+'>'+fn(k)+'</option>').join('');
  const btn=(prop,val,text,on=false,disabled=false)=>'<button type="button" data-prop="'+prop+'" data-value="'+val+'" class="'+(on?'on':'')+'" '+(disabled?'disabled':'')+'>'+text+'</button>';
  const menu=(prop,label,arr,val,fn,disabled=false)=>'<i>'+label+'</i><select data-prop="'+prop+'" aria-label="'+label+'" '+(disabled?'disabled':'')+'>'+option(arr,val,fn)+'</select>';
  const active=()=>st.overlay&&st.v!==st.ref;
  function plane(v=st.v){return data.sections[v][st.frame][st.axis+st[st.axis]]}
  const up=()=>st.axis==='x';
  const offset=()=>data.offset[st.frame];
  const low=()=>st.view==='knee'||(st.axis==='z'&&st.z<690);
  const height=z=>data.heights[st.frame][z];
  const shift=()=>low()?Math.round(data.knee[st.frame][1]-559):offset()[1];
  const measure=()=>up()?st.probeZ+shift():st.probeX;
  const fstr=()=>('F'+('00'+st.frame).slice(-3));
  const shown=n=>!st.hidden.has(n==='limb'?'skin':n);
  function controls(){
    const [d,dz]=offset();
    $('#variants').innerHTML=menu('v','主版本',vs,st.v,v=>v+' · '+data.versions[v])+menu('ref','对照',vs,st.ref,v=>v+' · '+data.versions[v],vs.length<2)+btn('overlay',1,'叠图',active(),vs.length<2||st.v===st.ref);
    $('#modes').innerHTML=menu('frame','姿态',poses,st.frame,f=>'F'+('00'+f).slice(-3)+' · '+data.poses[f]);
    $('#planes').innerHTML=btn('axis','x','纵剖',up())+btn('axis','z','横剖',!up())+menu('slice',up()?'横坐标':'高度',data[st.axis],st[st.axis],s=>up()?'X = '+s+' mm':'Z = '+height(s)+' mm');
    $('#areas').innerHTML=btn('view','focus','胸侧局部',st.view==='focus')+btn('view','knee','膝窝与小腿',st.view==='knee')+btn('view','whole','完整剖面',st.view==='whole')+btn('view','gap','放大测点',st.view==='gap')+btn('fill',1,'间隙着色',st.fill&&!low(),low());
    $('#versions').innerHTML=(active()?'<span><i class="sample dash"></i>'+st.ref+' 对照</span>':'')+'<span><i class="sample"></i>'+st.v+' 实线</span>';
    $('#title').textContent=fstr()+'　'+(up()?'X = '+st.x+' mm 纵剖':'Z = '+height(st.z)+' mm 横剖');
    $('#legend').innerHTML=layers.map(([n,name,c])=>{
      const present=(n in plane())||(active()&&n in plane(st.ref))||(n==='skin'&&'limb'in plane());
      return present?'<button data-prop="layer" data-value="'+n+'" type="button" class="'+(shown(n)?'':'off')+'"><em style="--c:'+c+'"></em>'+name+'</button>':''
    }).join('')+btn('restore',1,'显示全部',false,!st.hidden.size);
    $('#probe').innerHTML=(low()?'':btn('front',1,'前侧',st.front===1)+btn('front',-1,'后侧',st.front===-1))+btn('probeReset',1,'测线复位');
    $('#zoom').innerHTML=btn('zoom',-1,'缩小')+btn('zoom',1,'放大')+btn('reset',1,'复位');
    $('#summary').innerHTML='<b>截面口径</b>　以同一帧的实际变形网格逐三角面求交，含人体、衣物、胸扣及附件。图例仅列出与本切面相交的部件，单击可显隐。'+
      '横剖依据 Y0 胸椎、髋、膝的实际高度选层，同帧两版在同一世界坐标切开。'+
      '纵剖向右为前，横剖向下为前。D = −Y，X、D、Z 均以毫米计。剖线坐标保留至 0.01 mm，测值显示到 0.1 mm。人体包含鞋内足部。切面保留所有原有开口。';
  }
  function hits(ps,at){
    const k=up()?1:0,vals=[];
    for(const line of ps){
      for(let j=1;j<line.length;j++){
        const a=line[j-1],b=line[j];
        if((a[k]<at)===(b[k]<at))continue;
        const v=a[1-k]+(at-a[k])*(b[1-k]-a[1-k])/(b[k]-a[k]);
        vals.push(v)
      }
    }
    return vals
  }
  function probe(v,at){
    const cuts=plane(v),set={},s=st.front;
    const center=low()?data.knee[st.frame][0]:offset()[0]-14;
    function pick(n){
      if(!(n in cuts))return [];
      return hits(decode(cuts[n]),at).filter(x=>(x-center)*s>0).sort((a,b)=>(a-b)*s)
    }
    const allskin=hits(decode(cuts.skin),at).sort((a,b)=>a-b);
    set.anterior=allskin[allskin.length-1];set.posterior=allskin[0];
    set.span=set.anterior-set.posterior;set.legs=allskin.length;
    const skin=pick('skin'),limb=pick('limb');
    let body=skin.length?skin:limb;
    set.skin=body[body.length-1];
    set.usesLimb=!skin.length&&limb.length>0;
    for(const n of ['dress','coat','lapel','arm','seam','bow','buckle','mount','skirt','short','stock']){
      const arr=pick(n);
      set[n]=arr[0];
      set[n+'End']=arr[arr.length-1]
    }
    // Distances are measured along D. A cover over the hand or a folded
    // return does not define a fabric thickness or a collision depth.
    set.primary=set.usesLimb?'arm':'dress';
    set.a=(set[set.primary]-set.skin)*s;
    set.b=(set.coat-set.dressEnd)*s;
    set.c=(set.lapel-set.coatEnd)*s;
    return set
  }
  function readout(){
    const q=measure(),m=probe(st.v,q),r=probe(st.ref,q),dx=active();
    const [d,dz]=offset();
    $('#key').textContent=(up()?'Z = ':'X = ')+q.toFixed(0)+' mm';
    $('#varlabel').textContent=up()?'测线高度':'测线横坐标';
    for(const node of [$('#slide'),$('#num')]){
      node.min=up()?0:-750;node.max=up()?1980:750;node.value=q
    }
    if(low()){
      const line=(n,label)=>'<tr><td>'+label+'</td>'+(dx?'<td>'+fixed(r[n])+'</td>':'')+'<td>'+fixed(m[n])+'</td></tr>';
      $('#readout').innerHTML='<div class="meter"><div><small>人体前后跨度</small><b>'+fixed(m.span)+'</b></div><div><small>人体交点数</small><b>'+m.legs+'</b></div></div><table><thead><tr><th>沿 D 测量</th>'+(dx?'<th>'+st.ref+'</th>':'')+'<th>'+st.v+'</th></tr></thead><tbody>'+line('anterior','最前点')+line('posterior','最后点')+line('span','前后跨度')+'</tbody></table><p class="note">前后跨度取同一测线上人体最前与最后交点之差。经过多段肢体时包含中间空气。该值沿世界前后轴测量，与垂直于骨轴的局部半厚度不同。</p><p class="note">膝心高度 '+data.knee[st.frame][1].toFixed(1)+' mm。纵剖默认通过左膝，测线在膝心下方约 66 mm。拖动测线可查看不同位置的变化。</p>';
      return m
    }
    const a=m.usesLimb?'人体至袖片':'人体至白裙';
    const name=st.front===1?'前侧':'后侧';
    const compare=k=>{
      if(!dx||!fin(m[k])||!fin(r[k])||(k==='a'&&m.usesLimb!==r.usesLimb))return '';
      let diff=m[k]-r[k];
      return '<small>较 '+st.ref+' <span>'+(diff>.05?'+':'')+(Math.abs(diff)<.05?'0.0':diff.toFixed(1))+'</span></small>'
    }
    const cell=(k,t)=>'<div><small>'+t+'</small><b>'+fixed(m[k])+'</b>'+compare(k)+'</div>';
    let html='<div class="meter">'+cell('a',a)+cell('b','白裙至外衣')+'</div>';
    html+='<table><thead><tr><th>'+name+'交点 D</th>'+(dx?'<th>'+st.ref+'</th>':'')+'<th>'+st.v+'</th></tr></thead><tbody>';
    for(let [n,title,c] of layers){
      if(!fin(m[n])&&(!dx||!fin(r[n])))continue;
      if(n==='skin'&&m.usesLimb)title='手臂';
      html+='<tr><td><i class="profile" style="--c:'+c+'"></i>'+title+'</td>'+(dx?'<td>'+fixed(r[n])+'</td>':'')+'<td>'+fixed(m[n])+'</td></tr>'
    }
    html+='</tbody></table><p class="note">测线沿前后方向。取人体靠外的交点和各衣层靠内的交点。遇到折返时，白裙至外衣从白裙外侧起算。</p>';
    html+='<p class="note">浅绿标出人体至白裙或袖片的距离，浅蓝标出白裙至外衣的距离。“—”表示缺少对应交点。这里沿测线量两交点间距。特写页显示三维表面最近距离，斜面处两者会有差别。局部负值需结合三维检查。</p>';
    $('#readout').innerHTML=html;
    return m
  }

  const plot=$('#plot');
  const graph=(x,y)=>up()?[x,y]:[y,x];
  const clamp=(q,lo,hi)=>Math.min(hi,Math.max(lo,q));
  let camera=null,drag=null;
  function framing(m,w,h){
    const [d,dz]=offset(), s=st.front;
    let x,y,rw,rh;
    if(st.view==='whole'){
      let x1=Infinity,x2=-Infinity,y1=Infinity,y2=-Infinity;
      for(const v of (active()?[st.v,st.ref]:[st.v])){
        for(const k of Object.values(plane(v))){
          for(const p of decode(k))for(const [a,b] of p){
            x1=Math.min(x1,a);x2=Math.max(x2,a);y1=Math.min(y1,b);y2=Math.max(y2,b)
          }
        }
      }
      x=(x1+x2)/2;y=(y1+y2)/2;rw=Math.max(90,x2-x1)*1.08;rh=Math.max(90,y2-y1)*1.08;
    }else if(st.view==='knee'){
      let [a,b]=data.knee[st.frame];
      if(up()){x=a-65;y=b-65;rw=415;rh=345}
      else{x=0;y=a-25;rw=425;rh=292}
    }else if(st.view==='gap'){
      const near=[m.skin,m[m.primary],m.coat,m.lapel,m.mount,m.buckle,m.skirt,m.short,m.stock].filter(fin);
      const center=near.length?(Math.min(...near)+Math.max(...near))*.5:d+s*80;
      [x,y]=graph(center,measure());rw=108;rh=92
    }else if(up()){
      x=d+(Math.abs(st.x)>=115?5:s>0?80:-54);y=1267+dz;rw=245;rh=308
    }else{
      x=0;y=d+(st.z<1100?0:s>0?37:-28);rw=st.z>1120?452:550;rh=310;
      if(st.z<1000){
        const ps=decode(plane().skin).flat();
        if(ps.length){
          const ly=ps.reduce((v,p)=>Math.min(v,p[1]),Infinity),hy=ps.reduce((v,p)=>Math.max(v,p[1]),-Infinity);
          y=(ly+hy)/2;rh=Math.max(300,(hy-ly)*1.1)
        }
      }
    }
    const unit=Math.min(w/rw,h/rh)*st.zoom;
    return [x+st.dx,y+st.dy,unit]
  }
  function draw(){
    const w=plot.clientWidth||760,h=plot.clientHeight||500;
    const left=50,top=28,right=w-13,bottom=h-30,ww=right-left,hh=bottom-top;
    if(ww<20||hh<20)return;
    const m=readout(),[cx,cy,k]=framing(m,ww,hh);
    const u=up()?-1:1;
    const X=x=>(left+right)*.5+(x-cx)*k,Y=y=>(top+bottom)*.5+(y-cy)*k*u;
    const ix=x=>cx+(x-(left+right)*.5)/k,iy=y=>cy+(y-(top+bottom)*.5)/k*u;
    camera={k,u,ix,iy};
    const fmt=q=>Math.round(q*10)/10,pt=(x,y)=>fmt(X(x))+','+fmt(Y(y)),polar=(a,at)=>pt(...graph(a,at));
    const xlo=ix(left),xhi=ix(right),ylo=Math.min(iy(top),iy(bottom)),yhi=Math.max(iy(top),iy(bottom));
    let out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 '+w+' '+h+'" font-size="12" fill="#516780">'];
    const label=(x,y,t,align='middle')=>'<text x="'+fmt(x)+'" y="'+fmt(y)+'" text-anchor="'+align+'">'+t+'</text>';
    out.push('<rect x="'+left+'" y="'+top+'" width="'+ww+'" height="'+hh+'" fill="#fff" stroke="#d2dde6"/>');
    function grid(lo,hi,size,vertical){
      const span=size/k;
      let unit=Math.pow(10,Math.floor(Math.log10(span)));
      unit*=[1,2,2.5,5,10].find(v=>unit*v>=span)||10;
      for(let i=Math.ceil(lo/unit);i<=Math.floor(hi/unit);i++){
        const v=i*unit,p=fmt(vertical?X(v):Y(v)),a=vertical?p+','+top+'V'+bottom:left+','+p+'H'+right;
        out.push('<path d="M'+a+'" stroke="'+(i===0?'#bbcddc':'#e7edf3')+'"/>');
        if(vertical&&p<right-10)out.push(label(p,bottom+19,fmt(v)));
        if(!vertical&&p>top+8)out.push(label(left-7,p+4,fmt(v),'end'))
      }
    }
    grid(xlo,xhi,62,true);grid(ylo,yhi,34,false);
    out.push(label(left,18,up()?'Z ↑　高度':'D ↓　前方','start'),label(right,18,up()?'D →　前方':'X →　横向','end'));
    out.push('<defs><clipPath id="crop537"><rect x="'+left+'" y="'+top+'" width="'+ww+'" height="'+hh+'"/></clipPath></defs><g clip-path="url(#crop537)">');
    // Shade only between valid front- or back-facing layer samples. Do not
    // span discontinuities at holes, abrupt folds, or the edge of a panel.
    if(st.fill&&!low()){
      const lo=up()?ylo:xlo,hi=up()?yhi:xhi;
      const nb=Math.ceil(Math.min(400,(hi-lo)*k/2));
      const a=[],b=[];
      let prev=null,z0;
      function band(arr,at,l1,l2){
        let a0=prev[l1],b0=prev[l2],a1=cur[l1],b1=cur[l2];
        if(![a0,b0,a1,b1].every(fin))return;
        if((b0-a0)*st.front<0||(b1-a1)*st.front<0||Math.max(Math.abs(a0-a1),Math.abs(b0-b1))>12)return;
        if(Math.max(Math.abs(a0-b0),Math.abs(a1-b1))>115)return;
        arr.push('M'+polar(a0,z0)+'L'+polar(a1,at)+'L'+polar(b1,at)+'L'+polar(b0,z0)+'Z')
      }
      let cur;
      for(let i=0;i<=nb;i++){
        const at=lo+(hi-lo)*i/nb;
        cur=probe(st.v,at);
        if(prev){
          if(shown('skin')&&cur.primary===prev.primary&&shown(cur.primary))band(a,at,'skin',cur.primary);
          if(shown('dress')&&shown('coat'))band(b,at,'dressEnd','coat');
        }
        prev=cur;z0=at;
      }
      if(a.length)out.push('<path d="'+a.join('')+'" fill="#d9f2e9"/>');
      if(b.length)out.push('<path d="'+b.join('')+'" fill="#e1ecff"/>')
    }
    function trace(v,isRef){
      out.push('<g fill="none" stroke-linecap="round" stroke-linejoin="round" '+(isRef?'opacity=".62" stroke-width="1.8" stroke-dasharray="5 5"':'stroke-width="1.9"')+'>');
      for(const [n,i] of Object.entries(plane(v))){
        if(!shown(n))continue;
        let lines=[];
        for(const path of decode(i)){
          let start=true,prev=null;
          for(const p of path){
            if(prev&&((p[0]<xlo&&prev[0]<xlo)||(p[0]>xhi&&prev[0]>xhi)||(p[1]<ylo&&prev[1]<ylo)||(p[1]>yhi&&prev[1]>yhi))){start=true}
            else if(prev){
              if(start){lines.push('M'+pt(...prev));start=false}
              lines.push('L'+pt(...p))
            }
            prev=p
          }
        }
        if(lines.length)out.push('<path stroke="'+colors[n]+'" d="'+lines.join('')+'"/>')
      }
      out.push('</g>')
    }
    if(active())trace(st.ref,true);
    trace(st.v,false);
    const q=measure(),mark=fmt(up()?Y(q):X(q));
    out.push('<path d="M'+(up()?left+','+mark+'H'+right:mark+','+top+'V'+bottom)+'" stroke="#374a60" stroke-width="1.3" stroke-dasharray="7 4"/>');
    if(low()){
      if(fin(m.span)){
        const a=polar(m.anterior,q),b=polar(m.posterior,q);
        out.push('<path d="M'+a+'L'+b+'" fill="none" stroke="#3663ad" stroke-width="1.5"/>')
        for(const n of ['anterior','posterior']){
          const [x,y]=graph(m[n],q);
          out.push('<circle cx="'+fmt(X(x))+'" cy="'+fmt(Y(y))+'" r="3" fill="#fff" stroke="#3663ad" stroke-width="2"/>')
        }
      }
    }else for(const [n,,c] of layers){
      if(!fin(m[n])||!shown(n))continue;
      const [x,y]=graph(m[n],q);
      out.push('<circle cx="'+fmt(X(x))+'" cy="'+fmt(Y(y))+'" r="3.4" fill="#fff" stroke="'+c+'" stroke-width="2"/>')
    }
    out.push('</g></svg>');
    plot.innerHTML=out.join('');
  }
  function reset(){
    st.zoom=1;st.dx=0;st.dy=0
  }
  function zoom(direction,point=null){
    if(!camera)return;
    const old=st.zoom;
    st.zoom=clamp(old*(direction>0?1.23:1/1.23),.42,16);
    if(point){
      const {ix,iy}=camera;
      st.dx+=(ix(point[0])-ix((50+plot.clientWidth-13)*.5))*(1-old/st.zoom);
      st.dy+=(iy(point[1])-iy((28+plot.clientHeight-30)*.5))*(1-old/st.zoom)
    }
    draw()
  }
  function probeAt(value){
    if(!fin(value))return;
    if(up())st.probeZ=clamp(Math.round(value),0,1980)-shift();
    else st.probeX=clamp(Math.round(value),-750,750);
    draw()
  }
  function update(p,val){
    if(p==='zoom'){zoom(+val);return}
    if(p==='v'||p==='ref'){
      const other=p==='v'?'ref':'v';
      if(st[other]===val)st[other]=st[p];
      st[p]=val
    }else if(p==='layer'){
      if(st.hidden.has(val))st.hidden.delete(val);
      else st.hidden.add(val)
    }else if(p==='restore')st.hidden.clear();
    else if(p==='fill'||p==='overlay')st[p]=!st[p];
    else if(p==='probeReset'){st.probeX=low()?76:60;st.probeZ=low()?493:1255;reset()}
    else{
      if(p==='frame'||p==='front')st[p]=+val;
      if(p==='slice')st[st.axis]=+val;
      if(p==='axis'||p==='view'){
        if(p==='view'&&val==='knee'){st.x=76;st.z=493;st.probeX=76;st.probeZ=493}
        if(p==='view'&&val==='focus'){st.x=60;st.z=1255;st.probeX=60;st.probeZ=1255}
        if(p==='view'&&st.view==='knee'&&(val==='whole'||val==='gap'))st.probeZ+=shift()-offset()[1];
        st[p]=val
      }
      if(st.axis==='z'&&p==='slice'&&((st.view==='knee'&&st.z>690)||(st.view==='focus'&&st.z<690)))st.view='whole';
      reset()
    }
    controls();draw()
  }
  root.addEventListener('click',e=>{
    const b=e.target.closest('button[data-prop]');
    if(b&&!b.disabled)update(b.dataset.prop,b.dataset.value)
  });
  root.addEventListener('change',e=>{
    const b=e.target;
    if(b.tagName==='SELECT'&&b.dataset.prop)update(b.dataset.prop,b.value);
    if(b.id==='num')probeAt(b.valueAsNumber)
  });
  $('#slide').addEventListener('input',e=>probeAt(+e.target.value));
  const local=e=>{const r=plot.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top]};
  plot.addEventListener('wheel',e=>{
    e.preventDefault();zoom(-e.deltaY,local(e))
  },{passive:false});
  plot.addEventListener('pointerdown',e=>{
    if(!camera||e.button!==0||drag)return;
    plot.setPointerCapture(e.pointerId);
    drag={id:e.pointerId,xy:local(e),dx:st.dx,dy:st.dy,moved:false}
  });
  plot.addEventListener('pointermove',e=>{
    if(!drag||e.pointerId!==drag.id)return;
    const [x,y]=local(e),dx=x-drag.xy[0],dy=y-drag.xy[1];
    if(!drag.moved&&Math.hypot(dx,dy)<3)return;
    drag.moved=true;
    st.dx=drag.dx-dx/camera.k;st.dy=drag.dy-dy/camera.k*camera.u;
    draw()
  });
  plot.addEventListener('pointerup',e=>{
    if(!drag||drag.id!==e.pointerId)return;
    const [x,y]=local(e);
    if(!drag.moved)probeAt(up()?camera.iy(y):camera.ix(x));
    drag=null
  });
  plot.addEventListener('lostpointercapture',()=>{drag=null});
  controls();draw();
  if(typeof ResizeObserver!=='undefined'){
    const ro=new ResizeObserver(()=>{if(wrap.isConnected)draw();else ro.disconnect()});
    ro.observe(plot)
  }
}
