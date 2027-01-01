let clothStudy=0;
const fibers=[['上身着装','Body',815],['蓝袖近景','Sleeve',68],['蓝袖微距','Blue',18],['白裙近景','Fold',68],['白裙微距','White',18]];
function fabrics(){
 let a=fibers[clothStudy],g=$('grid');g.className='';g.style.setProperty('--n',2)
 buttons('sel',fibers.map(v=>v[0]),clothStudy,i=>{clothStudy=i;draw()});
 for(let k of ['Base','M1']){
  let name=k==='M1'?'V54-M1　织物试样':'V53.3-S1　原材质',el=document.createElement('article');
  el.className=k==='M1'?'hot':'';
  const img=src('S1-'+k+a[1]);
  el.innerHTML='<header><b>'+name+'</b>'+a[0]+'</header><figure style="height:auto;aspect-ratio:920/670;background:#e9eef5"><img src="'+img+'" style="object-fit:contain;width:100%;height:100%" alt="'+name+'"></figure><footer>F171　·　视宽 '+a[2]+' mm　·　Cycles</footer>'
  g.append(el);el.querySelector('figure').onclick=()=>{let z=$('zoom');z.querySelector('div').textContent=name+' · '+a[0];z.querySelector('img').src=img;z.showModal()}
 }
 $('remark').textContent='相同姿态、相机和光照。上身图看整体色调，18 mm 微距看经纬与布片交界。微距取自穿着状态的真实网格，和单独打光的样布会有差异。';
 $('info').innerHTML=panel('V54-M1　/　应用范围','<p>白裙使用柔缎，翻领、外衣、两袖和袖口使用斜纹。保留原色、描边与原有凹凸信息。图案以约 32 mm 重复，层间相位独立。蓝袖微距右上方可看到局部纹向切换，这一处需要在正式展开时处理。</p><p>原场景 S1 保留，另存的 M1 试样可在材质节点 M1 Weave 上调节织纹强度。白裙、蓝衣和袖筒为 1，袖口 0.80，翻领 0.65。</p>')+
 panel('坐标与形变复核','<p>人体 Skin54 共 23 个 UV 岛，覆盖率 60.63%，共 24,910 个三角面，未检出正面积重叠、翻面或退化。织物 Weave54 允许跨片重复，仅适用于平铺。原有 101 层 UV 均保留。</p><p>两版在 F000、F037、F130、F171 的 9 个受检网格经修改器求值后，顶点和面角索引逐项一致。材质试样尚未覆盖发肤、金属、飘带和深色叠裙。</p>');
}
