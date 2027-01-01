"""Headless Blender. Export five single-node, static, dressed preview GLBs into Temp/tieProxy_<sha8>_<trial>_F*.glb.
blender -b --factory-startup --disable-autoexec --offline-mode -t 2 --python-exit-code 1 -P Tools/tieProxy.py -- [--source filename.blend] [--trial B1] [--frames 171 37 85 130 160] [--verify-import]
Uses no live MCP. Reads the saved Blender file. Never writes to Mapping or to the Blender project.
"""
from pathlib import Path
import sys,os,json,struct,hashlib,argparse,time
sys.dont_write_bytecode=True
os.environ['OPENBLAS_NUM_THREADS']='1'
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from poses533 import xyz,style,iris,linear,pad
R=ROOT541;T=R/'Temp'
swatches={'Facing':'0943','Dress':'Dress','Metal':'Metal','Pin':'Pin','Seat':'Seat'}
def shade(label):
 if label=='0973' or '内藏腰衬' in label:return ('Mist blue shorts','C0C8DA',0.,.76)
 if '白裙折边' in label:return style('Dress')
 if 'Facing' in label:return style('0943')
 return style(swatches.get(label,label))
def headmap(f,p):
 # Match old poses533.head_groups using the fixed neutral head for group and iris classification only.
 # Every exported position and normal still comes from the evaluated mesh of this very frame.
 qpath=R.parent/'V53.3'/'Temp'
 try:
  with np.load(qpath/'S1.npz')as q:sel=q['ids'][q['part']]=='0010'
  with np.load(qpath/'naturalS1.npz')as q:v=q['v'][0,sel,:].astype('d')
  assert v.shape==p.shape
 except (FileNotFoundError,AssertionError):
  v=p*1000.
 st=[set()for _ in v]
 for a,b,c in f:st[a].update([b,c]);st[b].update([a,c]);st[c].update([a,b])
 labels=np.empty(len(v),np.int32);labels.fill(-1)
 groups={};sw=[]
 for i in np.unique(f):
  if labels[i]>=0:continue
  q=[i];labels[i]=len(sw)
  for j in q:
   for k in st[j]:
    if labels[k]<0:labels[k]=len(sw);q.append(k)
  vv=v[q];x,y,z=vv.mean(0);w,d,h=np.ptp(vv,axis=0)
  s=shade('0010')
  if 27<abs(x)<51 and y<-35 and 1506<z<1528 and h>18:s=('Eye white','FCF8FD',0.,.42)if w>32 else ('Iris','FFFFFF',0.,.38)
  elif 27<abs(x)<51 and y<-35 and 1506<z<1528 and w<9:s=('Sparkle','FFFFFF',0.,.28)
  elif 33<abs(x)<60 and y<-52 and h<12 and z>1520:s=('Brow','958096',0.,.6)
  elif abs(x)<16 and y<-73 and 1463<z<1473 and h<4:s=('Lip','9D666F',0.,.57)
  sw.append(s)
 labels=labels[f[:,0]]
 for key in set(sw):
  ids=np.flatnonzero(np.isin(labels,[i for i,q in enumerate(sw)if q==key]))
  groups[key]=ids
 assert any(k[0]=='Iris' for k in groups)
 return groups,v
def meshdata(ob,dg):
 ob=ob.evaluated_get(dg);m=ob.data;m.calc_loop_triangles()
 M=np.asarray(ob.matrix_world,'d');p=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel());p=p@M[:3,:3].T+M[:3,3]
 f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
 l=np.empty_like(f);m.loop_triangles.foreach_get('loops',l.ravel())
 n=np.empty((len(m.loops),3),'f');m.corner_normals.foreach_get('vector',n.ravel());n=n@np.linalg.inv(M[:3,:3])
 ln=np.linalg.norm(n,axis=1);bad=ln<1e-7;n[~bad]/=ln[~bad,None]
 if np.any(bad):
  face=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])
  for j in np.flatnonzero(bad):
   rows,cols=np.nonzero(l==j)
   if not len(rows):continue
   vi=f[rows[0],cols[0]]
   neighbors=(f==vi).any(1)
   v=face[neighbors].sum(0)
   if np.linalg.norm(v)<1e-14:v=face[rows[0]]
   if np.linalg.norm(v)<1e-14:v=np.sum(n[l[neighbors]],axis=(0,1))
   if np.linalg.norm(v)<1e-14:raise ValueError(f'Isolated zero normal {ob.name} {j}')
   n[j]=v/np.linalg.norm(v)
  print('normal fallback',ob.name,np.where(bad)[0].tolist(),flush=True)
 if np.linalg.det(M[:3,:3])<0:f=f[:,::-1];l=l[:,::-1]
 return p,f,n,l,int(bad.sum())
def one(s,o,frame,stamp,tag,head=None):
 start=time.monotonic()
 b16.activate(s,frame);dg=C.evaluated_depsgraph_get()
 title='V541P_'+stamp[:8]+'_'+tag+f'_F{frame:03d}'
 doc={'asset':{'generator':'V54.1 | evaluated single pose | static preview','version':'2.0'},'scene':0,'scenes':[{'name':title,'nodes':[0]}],'nodes':[],'meshes':[],'materials':[],'buffers':[],'bufferViews':[],'accessors':[]}
 buf=bytearray()
 def push(a,idx=False,extent=False):
  x=np.ascontiguousarray(a,'<u4'if idx else '<f4')
  if not idx:assert np.isfinite(x).all()
  doc['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=x.nbytes,target=34963 if idx else 34962))
  buf.extend(pad(x.tobytes()))
  item=dict(bufferView=len(doc['bufferViews'])-1,componentType=5125 if idx else 5126,count=len(x),type='SCALAR'if idx else 'VEC3')
  if extent:item.update(min=x.min(0).tolist(),max=x.max(0).tolist())
  doc['accessors'].append(item)
  return len(doc['accessors'])-1
 labels={ob.as_pointer():k for k,ob in o.items() if ob}
 groups={};line={};skipped=[];zero=0
 for ob in s.objects:
  if ob.type!='MESH' or ob.hide_render or ob.get('stool5311'):continue
  k=labels.get(ob.as_pointer(),ob.name)
  if k=='0012':
   # Same auxiliary head shell omitted by gl541. Real 0010 eyes are included.
   skipped.append(ob.name);continue
  p,f,n,l,bad=meshdata(ob,dg)
  if not len(f):continue
  zero+=bad
  if k=='0010':
   if head is None:head=headmap(f,p)
   slots,neutral=head
  else:slots={shade(k):slice(None)}
  line[k]=[len(p),len(f)]
  for key,sel in slots.items():
   inds=f[sel].ravel();norm=n[l[sel].ravel()]
   # Split corners with distinct normals. Indices retain each evaluated triangle exactly.
   ids=np.c_[inds.astype(np.int32),np.rint(norm*100000).astype(np.int32)]
   _,first,uu=np.unique(np.ascontiguousarray(ids).view('V16').ravel(),return_index=True,return_inverse=True)
   pos=p[inds[first]];nr=norm[first]
   col=iris(neutral[inds[first]])if key[0]=='Iris' else None
   groups.setdefault(key,[]).append((pos,nr,uu.ravel(),col))
 for key in ['0948','0949','0950','0940','Metal','Pin','Dress','0972','0937','0938','0939','0941','0942','0010']:assert key in line,key
 surfaces=[];bounds=[];count=0;vertices=0;stats={};duplicates={}
 for d in sorted(groups,key=lambda t:t[0]):
  seq=groups[d];name,rgb,metal,rough=d
  dx=np.cumsum([0]+[len(q[0])for q in seq])
  p=np.vstack([q[0]for q in seq]);n=np.vstack([q[1]for q in seq]);ii=np.concatenate([q[2]+j for q,j in zip(seq,dx)])
  assert len(ii)%3==0 and ii.max()<len(p)
  assert np.allclose(np.linalg.norm(n,axis=1),1.,atol=1.e-5)
  ixkey=np.ascontiguousarray(np.sort(ii.astype('<u4').reshape(-1,3),axis=1)).view('V12').ravel()
  ndup=len(ixkey)-len(np.unique(ixkey))
  if ndup:duplicates[name]=ndup
  attrs={'POSITION':push(xyz(p),extent=True),'NORMAL':push(xyz(n))}
  if name=='Iris':attrs['COLOR_0']=push(np.vstack([q[3]for q in seq]))
  doc['materials'].append(dict(name=title+'_'+name,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=linear(rgb).tolist()+[1.],metallicFactor=metal,roughnessFactor=rough)))
  surfaces.append(dict(attributes=attrs,indices=push(ii,True),material=len(doc['materials'])-1,mode=4))
  count+=len(ii)//3;vertices+=len(p);bounds.append(p);stats[name]=len(ii)//3
 bb=np.concatenate(bounds);bb=[bb.min(0).tolist(),bb.max(0).tolist()]
 assert count==sum(q[1]for q in line.values()) and 1.0<bb[1][2]<3.
 meta=dict(revision541=stamp[:8],blend_sha256=stamp,frame=frame,source=tag,variant=tag,yaw_deg=0,static541=True,coat_faces=line['0940'][1],dress_faces=line['Dress'][1],shorts_faces=line['0973'][1],inner_only=False)
 doc['nodes']=[dict(name=title,mesh=0,extras=meta)]
 doc['meshes']=[dict(name=title+'_Mesh',primitives=surfaces)]
 doc['buffers']=[dict(byteLength=len(buf))]
 js=pad(json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode(),b' ')
 glb=struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(buf),len(js),0x4e4f534a)+js+struct.pack('<II',len(buf),0x004e4942)+buf
 path=T/f'tieProxy_{stamp[:8]}_{tag}_F{frame:03d}.glb'
 if not path.exists() or path.read_bytes()!=glb:path.write_bytes(glb)
 assert path.read_bytes()==glb
 detail=dict(path=str(path),name=title,size=len(glb),sha256=hashlib.sha256(glb).hexdigest(),triangles=count,vertices=vertices,bounds_m=bb,zero_corner_normals=zero,coincident_index_triplets=duplicates,palette=stats,objects=line,skipped=skipped,**meta)
 print('export',title,count,vertices,len(glb),len(groups),round(time.monotonic()-start,2),flush=True)
 return detail,head
def check_import(results):
 for r in results:
  pre={ob.as_pointer()for ob in B.objects}
  bpy.ops.import_scene.gltf(filepath=r['path'])
  imp=[ob for ob in B.objects if ob.as_pointer()not in pre]
  assert len(imp)==1
  ob=imp[0];m=ob.data
  print('check',ob.name,r['name'],len(m.polygons),r['triangles'],len(m.materials),len(r['palette']),flush=True)
  r['reimport_triangles']=len(m.polygons)
  assert ob.name==r['name'] and len(m.polygons)==r['triangles']-sum(r['coincident_index_triplets'].values()) and len(m.materials)==len(r['palette'])
  assert ob['blend_sha256']==r['blend_sha256']
  bb=np.array(ob.bound_box)
  assert np.max(abs(np.array([bb.min(0),bb.max(0)])-r['bounds_m']))<.00001
  print('reimport OK',ob.name,len(m.polygons),flush=True)
  r['reimport_ok']=True
  B.objects.remove(ob,do_unlink=True)
if __name__=='__main__':
 parser=argparse.ArgumentParser()
 parser.add_argument('--source',default=str(out));parser.add_argument('--trial',default='B1')
 parser.add_argument('--verify-import',action='store_true');parser.add_argument('--frames',nargs='+',type=int,default=[171,37,85,130,160])
 opt=parser.parse_args(sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else [])
 assert opt.trial.isalnum() and all(0<=i<172 for i in opt.frames)
 source=Path(opt.source).resolve()
 h=hashlib.sha256(source.read_bytes()).hexdigest();print(h,flush=True)
 s,o=load541(opt.trial,source)
 head=None;info=[]
 for fr in opt.frames:
  rec,head=one(s,o,fr,h,opt.trial,head)
  info.append(rec)
 if opt.verify_import:check_import(info)
 assert hashlib.sha256(source.read_bytes()).hexdigest()==h
 (T/f'tieProxy_{h[:8]}_{opt.trial}.json').write_text(json.dumps(dict(source=str(source),sha256=h,trial=opt.trial,scope='Static dressed mesh. World-space evaluated positions in metres, split normals, gl541 approximate viewport palette plus iris color. No shader/normal maps, no animation. Accessory 0012 omitted as in gl541.',frames=info),ensure_ascii=False,indent=1),encoding='utf8')
