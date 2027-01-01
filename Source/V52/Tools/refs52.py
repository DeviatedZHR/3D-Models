from pathlib import Path
import sys,bpy,numpy as np,math,zipfile,json
sys.dont_write_bytecode=True
d=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(d/'Tools'),str(d.parent/'V51/Tools')]
from reference import read_refs,zn,zpaths
from render52 import *
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;claylight(sc)
refs={};base={}
def mtl(n,im):
 ma=B.materials.new(n);ma.use_nodes=True;t=ma.node_tree;t.nodes.clear();l=t.links.new
 def nd(name):return t.nodes.new('ShaderNode'+name)
 tex=nd('TexImage');tex.image=im
 diff=nd('BsdfDiffuse');em=nd('Emission');em.inputs[1].default_value=.89
 for f in [em,diff]:l(tex.outputs[0],f.inputs[0])
 mix=nd('MixShader');mix.inputs[0].default_value=.72 if n in ('目','面','睫眉','口内','目白','目HL') else .38
 l(diff.outputs[0],mix.inputs[1]);l(em.outputs[0],mix.inputs[2]);out=mix.outputs[0]
 if n in ('睫眉','目HL','Cloth1Alpha','Cloth2Alpha'):
  trans=nd('BsdfTransparent');blend=nd('MixShader');l(tex.outputs['Alpha'],blend.inputs[0]);l(trans.outputs[0],blend.inputs[1]);l(out,blend.inputs[2]);out=blend.outputs[0]
 l(out,nd('OutputMaterial').inputs[0]);return ma
for z,(k,p,f,m,bon,s) in zip(zpaths,read_refs()):
 me=B.meshes.new('Ref.'+k);ob=B.objects.new('Ref.'+k,me);sc.collection.objects.link(ob)
 keep=np.ones(len(f),bool);ids=np.zeros(len(f),'i');tex={}
 with zipfile.ZipFile(z)as arc:
  paths={zn(n):n for n in arc.infolist()}
  for nm,tx,i,j,diff,flag in m:
   if nm in ['发影','目影'] or not tx:keep[i:j]=False;continue
   if tx not in tex:
    file=D/'Temp'/('Ref-'+k+'-'+Path(tx).name)
    file.write_bytes(arc.read(paths[tx]));tex[tx]=B.images.load(str(file),check_existing=False);tex[tx].pack();file.unlink()
   ids[i:j]=len(me.materials);me.materials.append(mtl(nm,tex[tx]))
 faces=f[keep,::-1].astype('i')
 v=p[:,[0,2,1]].astype(float)*s*.001
 me.from_pydata(v.tolist(),[],faces.tolist());me.update()
 me.polygons.foreach_set('use_smooth',np.ones(int(keep.sum()),bool));me.normals_split_custom_set_from_vertices(p[:,[3,5,4]].tolist())
 me.polygons.foreach_set('material_index',ids[keep])
 uv=me.uv_layers.new();src=p[faces.ravel(),6:8].copy();src[:,1]=1-src[:,1];uv.data.foreach_set('uv',src.ravel())
 ob.location.x=-.68 if k=='D' else .68;refs[k]=ob
 base[k]=dict(faces=len(faces),source=z.name,texture_names=list(tex),scale_mm=s,stance='PMX rest')
(D/'Audit/references.json').write_text(json.dumps(base,ensure_ascii=False,indent=2),'utf8')
studio(sc,2);gpu(sc)
opts=sys.argv[sys.argv.index('--')+1:]
for a in opts:
 if a=='trial':continue
 for k,o in refs.items():o.rotation_euler.z=-math.radians(int(a))
 shot(sc,'ref-'+a,'trial'in opts)

