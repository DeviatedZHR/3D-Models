import sys,itertools
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
meta=read(D/'Audit/build.json');assert meta['sha256']==sha(dst)
for rel,h in meta['inputs'].items():assert sha(D/rel)==h
openfile(dst)
assert len(B.scenes)==12 and not B.libraries and all(i.packed_file for i in B.images if i.users and i.source=='FILE')
report=dict(blender=bpy.app.version_string,blend=sha(dst),packed=[i.name for i in B.images if i.packed_file],stats={})
def idx(o):
 n=o.name
 if 'Game_' in n:return n[-4:]
 if n.endswith(('_Clay','_Dress')):return '0972' if n.endswith('_Clay')else 'Dress'
 return n.replace('V521_','')
def meshes(k,layer):
 sc=B.scenes[names[k+'-'+layer]]
 C.window.scene=sc;sc.frame_set(1);C.view_layer.update();dg=C.evaluated_depsgraph_get()
 assert len(sc.objects['Keystone'].data.bones)==156
 out={}
 for o in sc.objects:
  if o.type!='MESH':continue
  e=o.evaluated_get(dg);m=e.data;n=idx(o)
  assert n not in out,n
  q=co(m.vertices).astype(float);wm=np.array(e.matrix_world);q=q@wm[:3,:3].T+wm[:3,3]
  m.calc_loop_triangles()
  f=np.zeros((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
  out[n]=(q,f)
  if n=='0972':
   assert len(q)==18319
   if k!='S2' and layer!='gray':assert m.attributes.get('V43_CollarRest') and m.attributes.get('V522_CollarGuide')
 return out
def bvh(m):
 p,f=m;return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
def overlap(t,g,i,j):
 pairs=t[i].overlap(t[j])
 if i==j:
  f=g[i][1]
  pairs=[(a,b)for a,b in pairs if a<b and not set(f[a])&set(f[b])]
 if not pairs:return 0,0
 # Count raw overlaps as well as interpenetrations. Split UV corners and stitched junctions may use different vertex indices.
 raw=len(pairs)
 isseam=i==j or (i in {'0937','0938','0939','0940','0943','0974'} and j in {'0943','0974'})
 if not isseam:return raw,raw
 x,y=np.asarray(pairs).T
 a=g[i][0][g[i][1][x]]
 b=g[j][0][g[j][1][y]]
 d=a[:,:,None,:]-b[:,None,:,:]
 minimum=np.sum(d*d,axis=3).min((1,2))
 return raw,int(np.sum(minimum>4e-12))
def err(a,b):return float(np.linalg.norm(a-b,axis=1).max()*1000)
for k in ['S2','F1','F2','F3']:
 m=meshes(k,'coat');assert len(m)==126
 if k=='S2':reference=m
 solo=meshes(k,'dress');gray=meshes(k,'gray')
 for o in (solo,gray):
  for n,(v,f) in o.items():
   assert n in m and np.array_equal(f,m[n][1]) and err(v,m[n][0])<.001,(k,n)
 assert set(m)==set(reference)
 changed={n:err(q,reference[n][0])for n,(q,f) in m.items()if err(q,reference[n][0])>.001}
 # The upper armhole and collar of 0940 follow their stitched neighbours. Protect the frontal line and entire hem.
 p0=reference['0940'][0];p1=m['0940'][0]
 assert np.abs(p1[:,:2]-p0[:,:2]).max()<.000001
 assert err(p1[p0[:,2]<1.235],p0[p0[:,2]<1.235])<.001
 assert err(p1[(p0[:,2]<1.28)&(abs(p0[:,0])<.075)],p0[(p0[:,2]<1.28)&(abs(p0[:,0])<.075)])<.001
 if k!='S2':
  st=B.scenes[names[k+'-coat']];bindlinks=[]
  for ob in st.objects:
   if not ob.name.startswith(k+'_'):continue
   for md in ob.modifiers:
    if md.type!='NODES' or not md.show_render:continue
    for nd in md.node_group.nodes:
     for pin in nd.inputs:
      if pin.type=='OBJECT' and pin.default_value and 'Game_' in pin.default_value.name:
       assert pin.default_value.name in st.objects and pin.default_value.name.startswith(k+'_')
       bindlinks.append([ob.name,pin.default_value.name])
  assert len(bindlinks)==8
  assert ('0972' in changed)==(k!='F1')
  assert 'Dress'in changed
  p=np.load(D/'White'/(k+'.npz'));q=np.load(D/'Body'/(k+'.npz'));a=np.load(D/'Shoulder'/(k+'.npz'))
  assert err(p['Dress_p'],m['Dress'][0])<.001 and err(q['Game_0972'],m['0972'][0])<.001
  for label in a.files:
   if label.startswith('Game_') and label[-4:] in changed and label!='Game_0972':assert err(m[label[-4:]][0],a[label])<.001
  locked=reference['0972'][0][:,2]<1.17
  assert err(reference['0972'][0][locked],m['0972'][0][locked])<.001
 trees={n:bvh(g)for n,g in m.items()}
 features=set('0000 0972 Dress 0937 0938 0939 0940 0943 0974 0954 0958'.split())
 assert features.issubset(m)
 pairs=[(a,b)for a,b in itertools.combinations_with_replacement(sorted(m),2) if a in features or b in features]
 counts={a+'/'+b:overlap(trees,m,a,b) for a,b in pairs}
 raw={j:v[0] for j,v in counts.items() if v[0]}
 hits={j:v[1] for j,v in counts.items() if v[1]}
 if k=='S2':prev=hits
 increases={j:v for j,v in hits.items() if v>prev.get(j,0)}
 old={j:v for j,v in increases.items() if j in prev}
 new={j:v for j,v in increases.items() if j not in prev}
 r=dict(raw_overlap=raw,changes=changed,checked=len(pairs),hits=hits,increased=old,new=new,body_self=hits.get('0972/0972',0),dress_self=hits.get('Dress/Dress',0))
 if k!='S2':r['seam_targets']=bindlinks
 report['stats'][k]=r
 print(k,len(pairs),len(hits),'New',new,'more',old,flush=True)
 export={n+s:x for n in features for s,x in zip(['_p','_f'],m[n])}
 if '--verify'not in sys.argv:np.savez_compressed(D/'Mapping'/(k+'.npz'),**export)
if '--verify'not in sys.argv:savejson(D/'Audit/reopen.json',report)
else:assert all(r['hits']==read(D/'Audit/reopen.json')['stats'][k]['hits']for k,r in report['stats'].items())
print('Checked',len(B.scenes),'scenes')

