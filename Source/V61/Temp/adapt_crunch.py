from pathlib import Path
exec(Path('V61/Temp/adapt_tests.py').read_text('utf8').split('before=')[0])
n=dup(3834,first)
d=adapt_sample61(first,n)
r=install_adapt61(first,n)
def coords(k):
 ob=evaluate(obj(k));M=np.array(ob.matrix_world)
 v,t=surface(k)
 return v@M[:3,:3].T+M[:3,3],t
def inspect(f):
 sample(f)
 v,t=coords('0950')
 tr=bvh(v,t)
 h=[]
 for k in ('0940','0948','0949','0953','0972'):
  a,b=coords(k)
  pairs=tr.overlap(bvh(a,b))
  if pairs:
   q=t[np.array(pairs)[:,0]]
   u=np.array([a.co[:]for a in obj('0950').data.vertices])[q]
   h.append((k,len(pairs),np.round(u.min((0,1))*1e3),np.round(u.max((0,1))*1e3)))
 return h
ids=[6,14,19,23,29,35,39,44,57,64,72,76,80]
for i in ids:
 aa=-d['chest'][i,1,2];bb=d['pel'][i,1,2];cc=-d['legs'][i,:,1].mean()
 print('pre',i,np.round([aa,bb,cc],3),inspect(first+i),flush=True)
g=bpy.data.node_groups['V60 · 丝带惯性 0950']
data={}
for st in g.animation_data.nla_tracks[-1].strips:
 for fc in st.action.layers[0].strips[0].channelbag(st.action_slot).fcurves:
  data[fc.data_path]=np.array([[fc.evaluate(i)]for i in range(n)])
for mm in (5.,10.,15.,22.,32.,46.):
 curves={}
 for label in ('中段','末梢'):
  node=next(x for x in g.nodes if x.label==label)
  paths=[v.path_from_id('default_value') for v in node.inputs]
  y=data[paths[1]]-.001*mm
  curves[paths[1]]=y;curves[paths[2]]=(y*y+data[paths[0]]**2)/.188
 strip_action(g,'sweep',curves,first)
 print('sweep',mm,[(i,[(k,nn)for k,nn,*_ in inspect(first+i)])for i in ids],flush=True)
