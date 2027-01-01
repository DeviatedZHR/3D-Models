"""Release one project. Leave both source builds immutable and all shot strips independent."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
assert tag=='DW3' and mode=='read'
def info(n):return json.loads((base/'Audit'/(n+'.json')).read_bytes())
m=info('build-W3');test=info('build-DW3')
assert m['sha256']==test['source'] and test['sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
out=base/'Blender/基石少女-V61-W3-完整版.blend';assert not out.exists()
s['V61_take']='W3'
s['V61_MotionSet']=json.dumps(test['samples'],ensure_ascii=False)
switch="""# 可选。在文本编辑器按 Alt+P 循环切换全身、面部近景、三段动作。
# 仅改变预览范围、相机与取景宽度，工程不会自动保存。
import bpy
s=bpy.context.scene
if s.get('trial')!='B1':raise RuntimeError('请先选 B1 场景')
def view61(k):
 name,start,end,width=[('W1 · 引路 / 全身',4900,5235,720),('W1 · 引路 / 近景',4900,5235,720),('W1 · 三段变速',5400,5651,840)][k]
 cam=bpy.data.objects[name]
 if start==4900:
  next(a for a in s.timeline_markers if a.frame==4900 and a.camera).camera=cam
 s.use_preview_range=True;s.frame_preview_end=end;s.frame_preview_start=start;s.frame_preview_end=end
 s.render.resolution_x=width;s.render.resolution_y=960
 s.frame_set(start);s.camera=cam
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.camera=cam;sp.region_3d.view_perspective='CAMERA'
 s['V61_view']=k
 print('预览',name,start,end)
view61((int(s.get('V61_view',0))+1)%3)
"""
st=bpy.data.texts.new('W3 · 切换预览.py');st.use_module=False;st.write(switch)
doc=bpy.data.texts.new('W3 · 播放与换动作说明')
doc.write("""基石少女 V61-W3 · 完整版
播放无需加载插件或运行脚本。B1 默认预览 4900–5235，空格播放《引路》。
在文本编辑器选择 W3 · 切换预览.py，按 Alt+P，依次切到近景、三个变速动作、全身。
也可以直接设置时间线的预览范围。三段动作间有剪切。
5400–5468  急转回身   CMU 69_11   时间比例 0.82
5469–5545  双脚蹲起   HOLD squatting_001   时间比例 0.80
5546–5651  双臂举高   Bandai Namco dataset-2_raise-up-both-hands_masculine_050   时间比例 1.25

保留原有 T1 许可和来源。以上三段仅从 T1 继承身体、位移和表情，在新时间轴上重新计算衣摆、发梢、丝带和腰羽。原拍摄镜头采用项目内的 Cycles 影棚配置。
新动作用同一套驱动骨架，另存副本后从 5700 起另选空白连续片段。在 B1 选择该片段的预览范围，运行 W1 · 重新解算.py。一次只算一个连续片段，避免跨越切镜。四个倍率在脚本开头，默认 1。重算不负责重新取景或替换身体动作。已有自动解算只支持原区间整段重算，手工调整过的动态曲线请另存保留。""")
for name,f in [('W3 · 急转回身',5400),('W3 · 双脚蹲起',5469),('W3 · 双臂举高',5546)]:s.timeline_markers.new(name,frame=f)
s['V61_view']=2
scope={};exec(switch,scope)
s.frame_end=5651
assert s.frame_preview_start==4900 and s.frame_preview_end==5235 and s.camera.name==m['cameras']['full']
bpy.context.preferences.filepaths.save_version=0
assert bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)=={'FINISHED'}
m.update(sha256=hashlib.sha256(out.read_bytes()).hexdigest(),branch=m['sha256'],extra=test)
(base/'Audit/build-W3-完整版.json').write_text(json.dumps(m,indent=1,ensure_ascii=False),'utf8')
print(out,m['sha256'],flush=True)
