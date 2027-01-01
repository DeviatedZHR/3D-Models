from pathlib import Path
root=Path(__file__).resolve().parent
exec((root.parents[1]/'v395'/'common.py').read_text())
s=load(root.parents[1]/'v395'/'approved.blend');r=s.objects['RIG_FEMEND'];B=r.pose.bones
O=[sel('手掌与前臂.'+h)for h in 'LR']
dg=bpy.context.evaluated_depsgraph_get()
q=runpy.run_path(str(root/'final.py'))
q['apply'](s,701,1276,root/'v2.npz')
for f in [799,800,801,802,803,804,805,806,885,886,887,888,889,890]:
 s.frame_set(f); aa,bb=[BVHTree.FromObject(o,dg)for o in O]
 n=len(aa.overlap(bb))
 print(f,n,flush=True)
 if n>0:
  for axis in [(0,-1.,0),(0,0,1),(-1,0,0),(0,-.46,1),(-.8,-.45,1)]:
   M=O[1].matrix_world.copy()
   rate=[]
   for delta in (2,4,6,8,10,14,18,22,27):
    O[1].matrix_world.translation=Vector(axis)*delta*.001;bpy.context.view_layer.update();x=P(O[1]);b=BVHTree.FromPolygons((x*.001).tolist(),tris(O[1]).tolist(),all_triangles=True)
    rate.append(len(aa.overlap(b)))
    if rate[-1]==0:break
   O[1].matrix_world=M;bpy.context.view_layer.update()
   print(axis,rate,flush=True)

