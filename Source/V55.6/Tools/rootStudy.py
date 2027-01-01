from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'));exec(tool('mesh'))
ids=['0938','0939','0940','0943','0972','Dress','0937']
for k in ids:
 m=evaluate(get(k)).data
 print(k,len(m.vertices),[a.name for a in m.attributes if 'seam' in a.name.lower()],get(k).matrix_world.translation[:])
 ob=get(k)
 if ob.data.shape_keys:print('keys',[(q.name,q.value)for q in ob.data.shape_keys.key_blocks if q.value])
 print('gn',sorted(set(n.inputs[0].default_value.name for md in ob.modifiers if md.type=='NODES' and md.node_group for n in md.node_group.nodes if n.type=='OBJECT_INFO' and n.inputs[0].default_value)))
for f in range(0,172,12):
 sample(f)
 h=ks.pose.bones;print('seat',f,[(k,coords(h['DEF-'+k].head))for k in ('Spine','Thigh_1.L','Knee_1.L','Foot.L','Wrist.L')])
F=[0,37,84,85,100,171,180,190,195,199,208,232,302,365,386,410,442,445,447,448,449,450,451,452,453,454,455,456,457,458,461,466,473,482,493,502,506,510,514,524]
out={'frames':F}
for f in F:
 sample(f)
 vs={};ts={};tr={}
 for k in ids:
  vs[k],ts[k]=surface(k);tr[k]=bvh(vs[k],ts[k])
  out[k+'_'+str(f)]=vs[k];out[k+'_t']=ts[k]
  if f==171 and k in ids[:4]:out[k+'_r']=np.array([a.vector for a in evaluate(get(k)).data.attributes['U1_seamrest'].data])
 for k in ids[:2]:
  w=tr[k].overlap(tr['0940'])
  if w:
   p=np.unique(ts[k][[i for i,j in w]]);q=np.unique(ts['0940'][[j for i,j in w]])
   print(f,k,len(w),p.min(),p.max(),coords(vs[k][p].mean(0)),coords(vs['0940'][q].mean(0)), 'skin',round(1000*nearest(vs[k][p],tr['0972']).min(),2))
np.savez_compressed(base/'Temp/fit.npz',**out)
