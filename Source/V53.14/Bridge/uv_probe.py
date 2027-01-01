"""Blender background only, no saves. Build raw PMX topology and material-slot accounting in memory."""
import bpy,io,zipfile,struct,json,sys,hashlib,numpy as np
from pathlib import Path
R=Path(__file__).resolve().parent
ROOT=R.parents[1]
db=json.loads((R/'pmx_slots.json').read_text('utf8'))
def geometries(p,uv,wh):
 e=p[:,1]-p[:,0];g=p[:,2]-p[:,0]
 area3=np.linalg.norm(np.cross(e,g),axis=1)*.5
 # All 3D units in mm, with project PMX scaling; count per mesh face, including folded UV regions.
 u=uv*np.array(wh);e=u[:,1]-u[:,0];g=u[:,2]-u[:,0]
 area2=np.abs(e[:,0]*g[:,1]-e[:,1]*g[:,0])*.5
 big=area3>1.e-7;bad=area2<.5e-11*wh[0]*wh[1];ok=big & ~bad
 assert np.isfinite(area2).all() and np.isfinite(area3).all()
 ts=np.sqrt(area2[ok]/area3[ok])*10
 order=np.argsort(ts)
 a=area3[ok][order]
 qq=np.interp([.1,.5,.9],(np.cumsum(a)-.5*a)/max(a.sum(),1e-7),ts[order]).round(4).tolist() if len(a) else None
 return {'triangles':len(p),'UV_zero_triangles':int(bad.sum()),'UV_zero_area_share':round(float(area3[bad].sum()/max(1e-7,area3.sum())),6),'cm2':round(float(area3.sum()/100),3),'px_per_cm_area_P10_50_90':qq,'dimensions':list(wh)}
def prepare(tag):
 q=db[tag]
 cache=np.load(ROOT/f'V52.9/Temp/ref/{tag}.npz')
 for pkg in (Path.home()/'Downloads').glob('*终末地*'+('女管理员' if tag=='D'else '小刻')+'*茶叶味香皂*.zip'):
  with zipfile.ZipFile(pkg) as z:data=z.read(q['file'])
  if hashlib.sha256(data).hexdigest()==q['sha256']:break
 else:raise FileNotFoundError
 st=io.BytesIO(data);st.seek(8);enc,ext,wv,tx,mt,bn,mb,rb=st.read(st.read(1)[0])
 def i():return struct.unpack('<i',st.read(4))[0]
 for _ in range(4):st.seek(i(),1)
 count=i();raw=np.empty((count,8),'f')
 for j in range(count):
  raw[j]=struct.unpack('<8f',st.read(32))
  st.seek(16*ext,1);mode=st.read(1)[0]
  st.seek((bn,2*bn+4,4*bn+16,2*bn+40,4*bn+16)[mode]+4,1)
 idx=i();f=np.frombuffer(st.read(idx*wv),dtype='<u'+str(wv)).reshape(-1,3)
 uv=raw[:,6:8].copy();uv[:,1]=1-uv[:,1]
 assert np.array_equal(np.sort(f,axis=1),np.sort(cache['f'],axis=1))
 r=raw[:,[0,2,1]].astype('d')*float(cache['scale']);ref=cache['p']
 assert np.max(np.abs((r-r[0])-(ref-ref[0])))<.002
 m=bpy.data.meshes.new('PMX In-Memory '+tag)
 m.from_pydata((ref/1000.).tolist(),[],f[:,::-1].astype('i').tolist())
 m.update()
 for row in q['slots']:m.materials.append(bpy.data.materials.new('PMX-'+tag+'-'+row['name']))
 ix=np.repeat(np.arange(len(q['slots']),dtype='i'),[row['triangles']for row in q['slots']])
 m.polygons.foreach_set('material_index',ix);u=m.uv_layers.new(name='UV0');v=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',v)
 u.data.foreach_set('uv',uv[v].ravel())
 m.update();arr=np.empty((len(v),2),'f');m.uv_layers.active.data.foreach_get('uv',arr.ravel())
 assert np.allclose(arr,uv[v])
 im=np.empty(len(m.polygons),'i');m.polygons.foreach_get('material_index',im);assert np.array_equal(ix,im)
 out={}
 for row in q['slots']:
  if not row['main']:continue
  tex=q['textures'][row['main']];ind=im==row['slot'];wh=(tex['width'],tex['height'])
  out[row['name']]=geometries(ref[v.reshape(-1,3)[ind]],arr.reshape(-1,3,2)[ind],wh)
 return {'slots':len(m.materials),'vertices':len(m.vertices),'triangles':len(m.polygons),'UV_and_slots_verified':True,'metrics':out}
def ks(tag):
 blend=next((ROOT/('V53.13' if tag=='A1' else 'V53.14')/'Blender').glob('*.blend'))
 bpy.ops.wm.open_mainfile(filepath=str(blend),load_ui=False)
 sc=next(s for s in bpy.data.scenes if s.get('trial')==tag)
 bpy.context.window.scene=sc;sc.frame_set(171);dg=bpy.context.evaluated_depsgraph_get()
 out={}
 for ob in sc.objects:
  if ob.type!='MESH' or ob.hide_render:continue
  key=ob.get('id524',ob.get('id523',''))
  if key not in ['0972','0973','0940','0943','Dress','Facing','Cascade'] and not ob.get('waist13') and not ob.get('binding13') and '14'not in ob.name and 'B1'not in ob.name:continue 
  ev=ob.evaluated_get(dg);m=ev.data;m.calc_loop_triangles()
  if not len(m.loop_triangles):continue
  x=np.array([ev.matrix_world@v.co for v in m.vertices],dtype='d')*1000
  it=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('loops',it.ravel())
  ix=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',ix)
  t=x[ix[it]];data={}
  for uv in m.uv_layers:
   arr=np.empty((len(m.loops),2),'f');uv.data.foreach_get('uv',arr.ravel())
   data[uv.name]=geometries(t,arr[it],(2048,2048))
  out[ob.name]={'key':key,'triangles':len(it),'planes':data}
 return out
mode=sys.argv[sys.argv.index('--')+1]
if mode=='reference':
 out={tag:prepare(tag)for tag in ['D','X']}
else:out=ks(mode)
(R/(mode+'_UV.json')).write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
print('verified',mode,list(out))

