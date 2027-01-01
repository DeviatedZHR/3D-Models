"""Paired validation of the specific projected shoulder facet. Run in Blender first and Python second."""
from pathlib import Path
import sys,json,hashlib,numpy as np
R16=Path(__file__).resolve().parents[1]
tags16=('A1','B1')
frames16=(16.625,16.750,57.250,57.375)
az16,el16=np.radians([-45,25])
dir16=np.array([np.sin(az16)*np.cos(el16),-np.cos(az16)*np.cos(el16),np.sin(el16)])
right16=np.array([np.cos(az16),np.sin(az16),0.])
view16=np.array([right16,np.cross(dir16,right16),dir16]).T
assert np.allclose(view16.T@view16,np.eye(3))
sha16=hashlib.sha256(next((R16/'Blender').glob('*.blend')).read_bytes()).hexdigest()
def file16(tag,t):return R16/'Temp'/('pixel541-%s-%d.npz'%(tag,t*8))
if 'bpy' in sys.modules:
 sys.path.insert(0,str(R16/'Tools'))
 from base541 import load541,out,C,B
 from b16 import geom,k,coords
 def get16(tag):
  sc,o=load541(tag,out);return sc,o,None
 from mathutils.bvhtree import BVHTree
 pool=np.load(R16.parent/'V53.14/Temp/showTargetsB1.npz')
 ind=pool['faces'][482]-len(k.v);weights=pool['bary'][482]
 for tag in tags16:
  s,o,src=get16(tag)
  clip=o['0972'].copy()
  for m in list(clip.modifiers):
   if m.type=='MASK':clip.modifiers.remove(m)
  s.collection.objects.link(clip)
  for time in frames16:
   s.frame_set(int(time),subframe=time%1);dg=C.evaluated_depsgraph_get()
   t=coords(clip,dg).astype('f')[ind].astype('d')
   n=np.cross(t[1]-t[0],t[2]-t[0]);n/=np.linalg.norm(n)
   centre=weights@t;xy=(t-centre)@view16
   pool16=[];label16=[];names16=[]
   for ob in s.objects:
    if ob.type!='MESH' or ob==clip or ob.hide_render or ob.get('stool5311'):continue
    p,f=geom(ob,dg)
    if not len(f):continue
    ps=(p.astype('f').astype('d')-centre)@view16
    faces=ps[f]
    m=np.all((faces[:,:,:2].min(1)<=xy[:,:2].max(0)+.1)&(faces[:,:,:2].max(1)>=xy[:,:2].min(0)-.1),axis=1)
    if not m.any():continue
    label16.extend([len(names16)]*m.sum());names16.append(next((key for key,x in o.items() if x==ob),ob.name))
    pool16.extend(faces[m])
   sample=np.array(pool16);names=np.array(names16)[label16]
   delta=np.linalg.norm(sample[:,:,None]-xy[None,None],axis=-1).min(2).max(1)
   z=np.where((names=='0972')&(delta<.0001))[0]
   assert len(z)==1,(z,delta.min(),names[delta.argmin()])
   sample[z[0]]=xy
   print(tag,time,len(sample),'incidence',np.degrees(np.arcsin(n@dir16)),flush=True)
   np.savez(file16(tag,time),sha=sha16,o=centre,source=xy,normal=n@view16,world=t,all=sample,labels=names,idx=z[0])
  B.objects.remove(clip,do_unlink=True)
else:
 import shapely as sh
 from shapely.geometry import Polygon
 def frontclip(q,coeff):
  out=[];dep=q[:,2]-np.c_[q[:,:2],np.ones(3)]@coeff
  for j in range(3):
   a=q[j];b=q[(j+1)%3];u=dep[j];v=dep[(j+1)%3]
   if u>0:out.append(a[:2])
   if (u>0)!=(v>0):out.append((a+(b-a)*u/(u-v))[:2])
  return Polygon(out) if len(out)>2 else Polygon()
 def pixel_detail(poly,uv,world,origin,res,extent):
  if poly.is_empty:return dict(hits=[],strongest_pixel_coverage=0)
  x,y,w,h=poly.bounds; pitch=extent/res
  ix=np.arange(np.floor((x+origin[0])/pitch),np.ceil((w+origin[0])/pitch))
  iy=np.arange(np.floor((y+origin[1])/pitch),np.ceil((h+origin[1])/pitch))
  xs=(ix+.5)*pitch-origin[0];ys=(iy+.5)*pitch-origin[1]
  xx,yy=np.meshgrid(xs,ys)
  mask=sh.contains_xy(poly,xx,yy)
  cells=sh.box(xx-pitch*.5,yy-pitch*.5,xx+pitch*.5,yy+pitch*.5)
  covered=sh.area(sh.intersection(poly,cells))/(pitch*pitch)
  spots=[]
  for j,i in zip(*np.nonzero(mask)):
   x0,y0=xs[i],ys[j]
   wt=np.linalg.solve(np.c_[uv,np.ones(3)].T,np.r_[x0,y0,1])
   spots.append(dict(x=int(ix[i]+res*16/9/2),y=int(res/2-iy[j]-1),projected_distance_to_482_mm=float(np.hypot(x0,y0)),world_distance_to_482_mm=float(np.linalg.norm(wt@world)),fraction=float(covered[j,i])))
  return dict(hits=spots,strongest_pixel_coverage=float(covered.max(initial=0)))
 def counts(poly,origin,res,extent):
  if poly.is_empty:return 0
  x,y,w,h=poly.bounds
  pitch=extent/res
  xs=(np.arange(np.floor((x+origin[0])/pitch),np.ceil((w+origin[0])/pitch))+.5)*pitch-origin[0]
  ys=(np.arange(np.floor((y+origin[1])/pitch),np.ceil((h+origin[1])/pitch))+.5)*pitch-origin[1]
  return int(sh.contains_xy(poly,xs[:,None],ys[None,:]).sum())
 out=dict(sha256=sha16,view='Orthographic; azimuth -45 deg, elevation +25 deg. Double-sided opaque depth on visible evaluated geometry. No ray offset for camera coverage. Sample #482 tested across its full support triangle. Pixel centers, no AA, equal pixel pitch in both axes.',cameras={'full1080':'1920 x 1080, height 1800 mm, target [0,0,850] mm','full2160':'3840 x 2160, height 1800 mm, target [0,0,850] mm','upper1080':'1920 x 1080, height 360 mm, target [0,0,1340] mm','upper2160':'3840 x 2160, height 360 mm, target [0,0,1340] mm'},rows=[])
 for tag in tags16:
  for time in frames16:
   d=np.load(file16(tag,time));assert d['sha'].item()==sha16
   source=d['source'];uv=source[:,:2];subject=Polygon(uv);camera=subject
   coeff=np.linalg.solve(np.c_[uv,np.ones(3)],source[:,2])
   incidence=np.degrees(np.arcsin(d['normal'][2]));blockers={};rays=[]
   assert incidence>0
   for j,(tri,name) in enumerate(zip(d['all'],d['labels'])):
    if j==int(d['idx']):continue
    clip=frontclip(tri,coeff)
    if clip.area>0 and clip.intersects(subject):
     overlap=clip.intersection(subject)
     if overlap.area>0:
      blockers.setdefault(str(name),[]).append(overlap)
      camera=camera.difference(clip)
   for shift in [0,.001,.005,.025,.05]:
    pos=d['normal']*shift;hits=[]
    for j,(tri,name) in enumerate(zip(d['all'],d['labels'])):
     if j==int(d['idx']):continue
     uv3=np.c_[tri[:,:2],np.ones(3)]
     try:weights=np.linalg.solve(uv3.T,np.r_[pos[:2],1])
     except np.linalg.LinAlgError:continue
     depth=weights@tri[:,2]-pos[2]
     if weights.min()>=-1.e-9 and depth>1.e-6:hits.append((float(depth),str(name)))
    rays.append([shift,min(hits)if hits else None])
   occl={key:round(sh.union_all(clips).area/subject.area,9) for key,clips in blockers.items()}
   row=dict(tag=tag,frame=time,point=d['o'].tolist(),angle=float(incidence),surface_triangle_mm2=float(subject.area/d['normal'][2]),projection_mm2=float(subject.area),visible_mm2=float(camera.area),occlusion_fraction_by_object=occl,offset_mm_and_first_occluder=rays,pixels={})
   for crop,z,h in [('full',850,1800.),('upper',1340,360.)]:
    origin=(d['o']-np.array([0,0,z]))@view16
    for res in [1080,2160]:
     q=row['pixels'][crop+str(res)]={'before_occlusion':counts(subject,origin,res,h),'visible':counts(camera,origin,res,h),'area_pixel_equivalent':float(camera.area*(res/h)**2)}
     q.update(pixel_detail(camera,uv,d['world']-d['o'],origin,res,h))
     assert q['visible']==len(q['hits'])
   print(tag,time,row['projection_mm2'],row['visible_mm2'],rays,occl,flush=True)
   out['rows'].append(row)
 (R16/'Audit/pixel541.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
