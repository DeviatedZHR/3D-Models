let detailId=0,showCloth=false;
const detailTitles=['胸侧与袖线','领口与翻领','肘褶与袖口','前裙与侧叠','后片垂褶','白领单穿','白裙单穿'];
const detailTexts=['比较同高度的衣身外缘和袖筒内缘。P1 至 P3 保留原来腋下开口，收去侧片外鼓，让内袖向肘部逐渐外展。','《下载（6）》6.30 秒可见白领折角、领下放射褶和蓝色翻领的连续反光。P3 的白领加上立体折边和六道渐浅的收褶。胸扣主体及穿带环沿用 C3，重点看带面从扣口展开的起伏。','肘外侧留平面，肘弯、袖口前增加斜向折痕。金属袖饰落点周围的布面降低了褶高。','《下载（6）》1.23 秒，白裙呈宽褶与窄折边。这里保留原裙长，在裙身前片、蓝色下摆、三层侧片补出由腰向下展开的宽褶。','看腰后衣片至下摆的扇形起伏和外缘。后片参考两位角色的折线密度，视频没有完整的背面视图。','白领单独显示，内搭与后颈保持完整。锯齿折边在 P3 作为可单独隐藏的附属网格，取消贴图后仍能看到轮廓。','观察前片的纵向落褶与下部压线。只展示白色连衣裙，未拆解两个参考角色的服装。'];
function detailShift(d){detailId=(detailId+d+7)%7;draw()}
function detailPanel(ks){
 const g=$('grid'),op=$('opts');
 buttons('opts',detailTitles,detailId,i=>{detailId=i;draw()});
 if(detailId<5)op.append(button(showCloth?'切换灰模':'切换着色',showCloth,()=>{showCloth=!showCloth;draw()}));
 const shaded=detailId<5&&showCloth;
 g.className=ks.length>=3&&detailId!==0?'wide':'';
 g.style.setProperty('--n',ks.length);
 for(const k of ks){
  const a=document.createElement('article'),id=k+'-'+(shaded?'cut':'detail')+detailId;
  a.className=k==='P3'?'hot':'';
  a.innerHTML='<header><b>'+k+'</b>'+names[k]+'</header><figure><img alt="'+detailTitles[detailId]+'" src="'+src(id)+'"></figure>';
  a.querySelector('figure').onclick=()=>{let z=$('zoom');z.querySelector('div').textContent=k+'  /  '+detailTitles[detailId];z.querySelector('img').src=src(id);z.showModal()};g.append(a)
 }
 $('remark').textContent=detailTexts[detailId]+(shaded?'  基石少女使用同一组 Cycles 灯光。':'  可点击图片放大。');
 $('info').innerHTML=detailId===0?sleeveTable(ks):panel('观察重点','<p>点“四版并排”依次检查 C3、剪裁修正、浅褶和完整处理。P2 使用 P3 基础布面修形幅度的 55%，P3 另有随白裙三角面运动的领边、放射褶与前裙压线。P0 至 P3 的身材、骨架与胸扣外形相同。</p><p>局部穿衣图使用真实工程材质。灰模为统一光照下的网格投影，关闭描边。两位参考仅参与整装灰模与动作对照。</p>')
}
function sleeveTable(ks){
 const rows=ks.map(k=>{const a=db.flank.summary[k];return [k+' · '+names[k],fmt(a.R.x1240),fmt(a.R.x1190),fmt(a.R.inner_change),fmt(a.L.inner_change),fmt((a.R.mae_D+a.L.mae_D)/2),fmt((a.R.mae_X+a.L.mae_X)/2)]});
 return panel('袖内缘离中线的距离　<small>自然垂臂 · mm</small>',table(['版本','右 Z1240','右 Z1190','往下 50 mm · 右','往下 50 mm · 左','偏差 · 女管理员','偏差 · 小刻'],rows)+'<p>从上向下，正值表示向外舒展，负值表示向腰部回折。偏差按双侧在 Z1190 至 1240 每 5 mm 一层，求内袖与参考的平均绝对差。左右以角色自身为准。比较只看轮廓趋势，各套服装的结构和松量并不相同。</p>')+
 panel('版本差异','<p><b>P0</b> 为 V52.16 C3。<b>P1</b> 只调整胸侧和袖根过渡、举臂时的外套牵拉以及肩钩落点。<b>P2</b> 叠加浅褶。<b>P3</b> 完成立体裁褶和白裙折边。通过“胸侧受拉面积”查看红框内的逐帧表现。</p>')
}
