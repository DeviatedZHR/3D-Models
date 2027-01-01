from pathlib import Path
import shutil
R=Path(__file__).resolve().parents[1]
T=R/'Temp';D=R/'Delivery';Q=R/'Review'
sheets=[
 ('内搭与袖窿','举臂时沿体表扩展衣缘，保留原先的露肩宽度。',[
  ('inner','F037　斜后举臂','最低点上移 29.63 mm，逐边最大折角从 25.98° 降到 21.53°。'),
  ('halter','F171　正面','两侧都沿人体曲面延伸。腋前仍有一小段转折集中。'),
  ('back','F171　后领与背缘','贴肤 1 mm 内面积占 97.15%，衣缘最大间距 0.0263 mm。')]),
 ('肩部与前襟','翻领的折带和内缘一起向肩胸收拢，保留外翻曲率。',[
  ('opening','F171　俯视 39° / 40°','注意左侧肩口。指定区域原有 255 个皮肤命中点，本轮为 0。'),
  ('opening2','F171　斜俯 58° / 43°','开口放大。双肩测试共 78 个机位，出现命中的机位从 58 降到 0。'),
  ('shoulder','F171　反向俯视','检查另一侧的卷边，肩口保留露肩设计。')]),
 ('袖口与星饰','星饰底面顺应袖筒曲率，保留原来四个星尖与中央棱线。',[
  ('wrist','F171　左袖口','画面左侧的前星恢复下尖和左尖。'),
  ('left','F171　右袖口','另一侧同步调整。四颗星与对应袖口在 1,369 次采样中未检出相交。'),
  ('stitch','F171　袖片与臂章','蓝色袖片沿各自经线排布，白色图案保留原有形状。')]),
 ('胸扣与丝带','沿用原色与纹样，区分缎面、抛光棱面和金属细纹。',[
  ('brooch','F171　胸扣与穿带环','保持扣环轮廓，检查环内侧、边缘高光和星尖。'),
  ('ribbon','F171　领巾与丝带','浅色丝带沿长轴组织细纹，保留两端的蓝色印花。'),
  ('lapel','F171　翻领与袖根','翻领单独沿折边展开。肩袖接缝随动已在举臂区间复测。')]),
 ('织纹近看','主片纹理按实际尺寸重复，镜头拉远时逐渐减弱细纹。',[
  ('front','F171　整体配色','白色内搭和深蓝外衣沿用原有底色。亮暗变化来自材质表面响应。'),
  ('weave','F171　深蓝人字纹','名义纱距 1.047 → 0.810 mm，经线偏角 P95 为 22.89° → 13.58°。'),
  ('weave2','F171　月白细缎','名义纱距 0.781 → 0.620 mm，经线偏角 P95 为 16.14° → 8.64°。')]),
 ('全身站姿','两版使用相同正交机位与布光。完整八向见离线对照页。',[
  ('v0','正面　0°',''),('v90','侧面　90°',''),('v180','背面　180°','')]),
 ('举臂到坐起','四列采用相同骨流重定向，参考角色按采样色重建。',[
  ('m37','F037　举臂',''),('m130','F130　交臂',''),('m160','F160　坐稳',''),('m165','F165　起身','')])]
for i,(title,desc,rows) in enumerate(sheets,1):
 tags=['A1','B1'] if i<7 else ['A1','B1','D','X'];names=['V54  ·  A1','V54.1  ·  B1','女管理员','小刻']
 h=[0,2260,2260,2260,2260,2260,2590,2630][i]
 px=472 if i<6 else (631 if i==6 else 457)
 css=f"""*{{box-sizing:border-box}}body{{font:32px 'Microsoft YaHei UI',sans-serif;background:#f3f6fa;margin:0;color:#18334a;padding:0 38px}}header{{background:#142f48;color:white;margin:0 -38px;padding:36px 48px 32px}}b{{float:right}}header span{{font-size:29px;color:#b7e5dc;letter-spacing:2px}}h1{{font-size:56px;line-height:1.18;margin:15px 0 12px}}header p{{margin:0;color:#deebf4;font-size:32px}}main{{display:grid;gap:14px;grid-template-columns:repeat({len(tags)},1fr)}}strong{{background:#e2eaf1;text-align:center;line-height:70px;border-radius:12px;margin-top:24px}}strong:nth-child(2){{background:#d2ebe5;color:#0f6357}}section{{margin-top:23px}}h2{{font-size:34px;line-height:41px;margin:0 0 10px}}img{{width:100%;height:{px}px;border-radius:9px;object-fit:contain;background:#e1e4eb}}section p{{margin:11px 0 0;font-size:28px;color:#385671;line-height:37px}}footer{{position:absolute;bottom:26px;left:38px;right:38px;color:#486176;border-top:2px solid #cddbe2;padding:17px 0 0;font-size:26px;letter-spacing:1px}}"""
 doc=f'<!doctype html><html lang="zh"><meta charset=utf-8><style>{css}</style><header><span><b>0{i}　/　08</b>基石少女　　 V54.1　　材质与衣缘</span><h1>{title}</h1><p>{desc}</p></header><main>'+''.join('<strong>'+x+'</strong>'for x in names[:len(tags)])+'</main>'
 for key,cap,note in rows:
  doc+=f'<section><h2>{cap}</h2><main>'+''.join(f'<img src="../Review/{k}-{key}.webp">'for k in tags)+'</main>'+('<p>'+note+'</p>' if note else '')+'</section>'
 doc+='<footer><b>970a598f</b>同机位实渲　 /　 Cycles　 /　 '+('重定向动作　·　参考角色采用简化材质' if i==7 else '左为存档　　右为本轮候选')+'</footer></html>'
 name='0'+str(i)+'-'+title
 (T/(name+'.html')).write_text(doc,'utf8')
 print(name,h)
shutil.copyfile(Q/'cloth541-UV.png',D/'08-织纹图集与采样.png')
