exec((__import__('pathlib').Path(__file__).parent/'inspect_combo.py').read_text().split("a={}")[0])
def paint(sc,key,name,size=None):
 camera(sc,key);sc.cycles.samples=6
 if size:sc.render.resolution_x,sc.render.resolution_y=size
 sc.render.filepath=str(s/(name+'.webp'));C.view_layer.update()
 bpy.ops.render.render(write_still=True,scene=sc.name)
sc=ss['UR2'];C.window.scene=sc;sc.frame_set(1)
o=piece(sc,'Metal');o.data=o.data.copy();forge.dress(o,3,3)
arm=next(o for o in sc.objects if o.type=='ARMATURE')
for side in ['L','R']:
 arm.pose.bones['DEF-Shoulder.'+side].location=Vector((0,0,0))
C.view_layer.update()
d=test.meshdata(sc)
tr={k:BVHTree.FromPolygons((d[k][0]*1000).tolist(),d[k][1].tolist(),all_triangles=True)for k in ['0538','0010','0938','0939','0937','0972','0958']}
out=dict(hits={i+'-'+j:len(tr[i].overlap(tr[j]))for i,j in [('0538','0938'),('0538','0939'),('0010','0938'),('0972','0937')]},near=min(tr['0937'].find_nearest(v*1000)[3]for v in d['0958'][0]),joints=[[(arm.pose.bones['DEF-'+b+'.'+side].head*1000)[:]for b in ['Shoulder','UpperArm_1','Forearm_1','Wrist']]for side in 'RL'])
dump(s/'neutral.json',out)
for a,k in [(0,'f'),(-46,'s')]:
 local['film']=(a,0,0,0,1414,1026)
 paint(sc,'film','K-N-'+k,(744,920))
sc=ss['RR2'];C.window.scene=sc;sc.frame_set(1)
o=piece(sc,'Metal');o.data=o.data.copy();forge.dress(o,3,3)
for name in ['Metal','Seat','Pin','0948','0949','0950']:piece(sc,name).hide_render=True
for key in ['r90','r45']:
 paint(sc,key,'bare-'+key,(783,979))
for name in ['0937','0938','0939','0940','0954','0958','0000','0943','0974']:piece(sc,name).hide_render=True
for key in ['r90','r45']:
 paint(sc,key,'dress-'+key,(783,979))
