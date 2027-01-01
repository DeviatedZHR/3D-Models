"""Independent V56 motion audit. blender -b --factory-startup --offline-mode --disable-autoexec -t 2 --python-exit-code 1 -P V56/Tools/check56.py -- input.blend tag first last [step]"""
import bpy,sys,math,time,json,hashlib,re
import numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
from itertools import product
start=time.time()
file,tag,a,b,*opts=sys.argv[sys.argv.index('--')+1:]
assert re.fullmatch(r'[\w.-]+',tag)
file=Path(file).resolve()
dest=Path(__file__).resolve().parents[1]/'Audit'/('check-'+tag+'.json')
step=int(opts[0]) if opts else 1
assert step>=1 and int(a)<=int(b)
frames=list(range(int(a),int(b)+1,step))
if frames[-1]!=int(b):frames.append(int(b))
report={'trial_on_base':tag.startswith('D'),'file':file.name,'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'step':step,'n':len(frames)}
bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
s=next(q for q in bpy.data.scenes if q.get('trial')=='B1');bpy.context.window.scene=s
s.frame_set(354)
arm=next(o for o in s.objects if o.type=='ARMATURE' and len(o.pose.bones)==156)
obj={re.sub(r'\.\d{3}$','',o.name[5:]):o for o in s.objects if o.type=='MESH' and not o.hide_render and o.name.startswith('K2 / ')}
for n,pref in [('Dress','B1 / Dress'),('Trim','S1 / ')]:
 obj[n]=next(o for o in s.objects if o.name.startswith(pref) and o.type=='MESH' and not o.hide_render)
# Separate contact between panels by the shoulder from lower-arm breakthrough.
sleeve=['0938','0939'];cuff=['0935','0936','0941','0942']
skirt=['Dress','Trim','0940','Cascade','Middle','Turn']
shoes=[['0959','0961','0962'],['0960','0963','0964']]
wings=['0612','0635','0658','0681','0704','0729','0752','0775','0798','0821']
pairs=list(product(sleeve+cuff,['0972','0009','0010','0538','0539','F1.SideLocks','0937','0943','0948','0949','0950']+skirt+wings))
pairs+=list(product(skirt,['LegL','LegR','HandL','HandR']+shoes[0]+shoes[1]))
pairs+=list(product(shoes[0]+['CalfL'],shoes[1]+['CalfR']))
pairs+=list(product(wings,['LegL','LegR','HandL','HandR']))
pairs+=list(product(['0938','0935','0941'],['0939','0936','0942']))
pairs+=list(product(sleeve+cuff,['0953','0954']))
pairs += [('0940','Dress'),('0940','0972'),('Dress','0972'),('0943','0940')]
pairs += [('0935','0941'),('0936','0942'),('0935','0938'),('0936','0939')]
virtual={'LegL','LegR','CalfL','CalfR','HandL','HandR'}
used={q for pair in pairs for q in pair}
keys=sorted(used-virtual)
tri={}; indices={}; corners={}; rest={}; count={}
def points(o):
 m=o.data;w=np.asarray(o.matrix_world);v=np.empty((len(m.vertices),3),'f')
 m.vertices.foreach_get('co',v.ravel())
 return v@w[:3,:3].T+w[:3,3]
dg=bpy.context.evaluated_depsgraph_get()
for n in keys:
 o=obj[n].evaluated_get(dg);p=rest[n]=points(o);count[n]=len(p)
 m=o.data;t=tri[n]=np.empty((len(m.loop_triangles),3),'i')
 m.loop_triangles.foreach_get('vertices',t.ravel())
 indices[n]=np.arange(len(p))
 if n=='0972':
  group=[max(((g.weight,o.vertex_groups[g.group].name) for g in v.groups if o.vertex_groups[g.group].name.startswith('DEF-')),default=(0,'?'))[1] for v in m.vertices]
  for key in virtual:
   names={'Leg':('DEF-Thigh','DEF-Knee','DEF-Foot'),'Calf':('DEF-Knee','DEF-Foot'),'Hand':('DEF-Wrist','DEF-Finger')}[key[:-1]]
   mask=np.array([x.endswith('.'+key[-1]) and x.startswith(names) for x in group])
   sub=t[mask[t].sum(axis=1)>=2]
   indices[key],inverse=np.unique(sub.ravel(),return_inverse=True)
   tri[key]=inverse.reshape(-1,3)
   rest[key]=p[indices[key]]
for n in used:
 corners[n]=tri[n].tolist()
# Follow each labelled rest weld separately. Nearest-surface counts also include incidental contacts.
pin_map={}
for n in ('0938','0939','0940'):
 dif=rest['0943'][:,None,:]-rest[n][None,:,:]
 distance=np.linalg.norm(dif,axis=-1)
 col=distance.argmin(axis=1);i=np.flatnonzero(distance.min(axis=1)<1.e-6)
 pin_map[n]=(i,col[i])
report['pin_map']={k:np.column_stack(v).tolist()for k,v in pin_map.items()}
root_zone={n:rest[n][tri[n],2].mean(1)>1.221 for n in sleeve}
trim_zone={n:(np.asarray(group)[tri['0972']]=='DEF-Forearm_2.'+side).all(1) for n,side in zip(('0935','0936'),'LR')}
soles={'L':'0962','R':'0964'}
floor=min(rest[n][:,2].min() for n in soles.values())
report.update(floor_354_m=float(floor),fps=s.render.fps/s.render.fps_base,
 notes='mm, degrees. Bend from straight. Gap relative to static F354 sole minimum. Slide = median XY travel of identical sole vertices <=2 mm above floor at both samples. Rotations = change in absolute bone orientation. Seam = connector touches after excluding common points. Inner = white cuff vs matching distal forearm only, counted separately even in the rest pose. Triangle hits are contact candidates, not visible-pixel counts. Fixed topology. Step>1 samples only, no intra-step guarantee.',
 pairs=['/'.join(k) for k in pairs],meshes={k:obj[k].name for k in keys})
def rnd(x):return round(float(x),5)
def position(v):return np.round(np.asarray(v,dtype=float)*1000,3).tolist()
def pose(dg):
 rig=arm.evaluated_get(dg)
 bones=rig.pose.bones
 qnames=['Head','Spine','Chest']+[n+'.'+side for side in 'LR' for n in ('Thigh_1','Knee_1','Foot','Toes','UpperArm_1','Forearm_1','Wrist')]
 xyz={k:np.array(rig.matrix_world@bones['DEF-'+k].head) for k in qnames}
 quat={k:(rig.matrix_world@bones['DEF-'+k].matrix).to_quaternion() for k in qnames}
 return xyz,quat
def angle(v,w):
 return rnd(math.degrees(math.atan2(np.linalg.norm(np.cross(v,w)),np.dot(v,w))))
def overlaps(coords):
 trees={};bounds={k:(v.min(0),v.max(0)) for k,v in coords.items()}
 def tree(k):
  if k not in trees:trees[k]=BVHTree.FromPolygons(coords[k].tolist(),corners[k],all_triangles=True)
  return trees[k]
 got={};seam={};inner={};samples={}
 for k,l in pairs:
  lo,hi=bounds[k];l2,h2=bounds[l]
  if (lo>h2).any() or (l2>hi).any():continue
  hits=tree(k).overlap(tree(l))
  if not hits:continue
  pair=k+'/'+l
  if (k in sleeve and l=='0943') or k=='0943':
   ii,jj=np.array(hits).T
   t=coords[k][tri[k][ii]];u=coords[l][tri[l][jj]]
   h=(np.linalg.norm(t[:,:,None]-u[:,None],axis=-1).min((1,2))>1e-6)
   if h.any():
    seam[pair]=int(h.sum())
    samples[pair]=dict(triangles=[int(ii[h][0]),int(jj[h][0])],center_mm=position(t[h].reshape(-1,3).mean(0)),faces=[tri[k][ii[h]].tolist()[:5],tri[l][jj[h]].tolist()[:5]])
   continue
  if k in trim_zone and l=='0972':
   keep=[x for x in hits if not trim_zone[k][x[1]]]
   if len(keep)<len(hits):inner[pair]=len(hits)-len(keep)
   hits=keep
  if not hits:continue
  got[pair]=len(hits)
  ir,jr=np.array(hits).T
  p=coords[k][tri[k][ir]].mean(axis=1)
  samples[pair]={'center_mm':position(p.mean(0)),'zmin_mm':rnd(1000*p[:,2].min()),
   'triangles':[int(ir[0]),int(jr[0])]}
 pins={n:sum(tree(n).find_nearest(tuple(v))[3]<1.e-6 for v in coords['0943'])for n in ('0938','0939','0940')}
 more={}
 for k,l in product(('HandL','HandR'),('0538','0539','F1.SideLocks','0010','0009')):
  lo,hi=bounds[k];l2,h2=bounds[l]
  if (lo>h2).any() or (l2>hi).any():continue
  v=tree(k).overlap(tree(l))
  if v:more[k+'/'+l]=len(v)
 return got,seam,samples,inner,pins,more
def peak(d):
 name=max(d,key=d.get);return [name,rnd(d[name])]
cached={};order_keys=('Dress','Trim','0940','0972','0941','0942','0953')
motion=bpy.data.objects['N1 · 步行位移']
cuts=set(map(int,opts[1:]));report['cuts']=sorted(cuts)
prev=None;prevV=None;records=[]
for idx,f in enumerate(frames):
 if f in cuts:prevV=None
 s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
 coords={n:points(obj[n].evaluated_get(dg)) for n in keys}
 assert all(len(coords[n])==count[n] for n in keys)
 for n in virtual:coords[n]=coords['0972'][indices[n]]
 xyz,quat=pose(dg)
 hits,seam,samples,inner,pins,extra=overlaps(coords)
 if tag.startswith('cache') and (f<966 or hits or f%10==0):
  m=np.array(motion.matrix_world.inverted())
  for key in order_keys:
   cached[key+str(f)]=(coords[key]@m[:3,:3].T+m[:3,3]).astype('f')
   cached[key+'t']=tri[key]
   cached[key+'r']=rest[key].astype('f')
 err={key:float(np.linalg.norm(coords['0943'][i]-coords[key][j],axis=-1).max()*1000)for key,(i,j)in pin_map.items()}
 row=dict(f=f,weld_mm=err,anchors=pins,hits=hits,seam=seam,inner=inner,location=samples,spine_mm=position(xyz['Spine']))
 if extra:row['hand_head']=extra
 if f>=3750:
  top=max(coords[k][:,2].max()for k in ('0538','0539','F1.SideLocks'))
  row['fingers_mm']={lr:rnd(1000*(coords['Hand'+lr][:,2].max()-top)) for lr in 'LR'}
  row['yaw_deg']=rnd(math.degrees(float(motion.rotation_euler.z)))
  row['span_mm']={k+'/'+str(i)+'-'+str(j):rnd(1000*np.linalg.norm(coords[k][i]-coords[k][j])) for k,i,j in [('0940',54,953),('0943',98,99),('0940',133,139)]}
 if prev and f not in cuts:
  delta=f-prev['f']
  rot={k:math.degrees(2*math.acos(min(1,abs(sum(float(u)*float(v) for u,v in zip(quat[k],prevQ[k]))/math.sqrt(sum(u*u for u in quat[k])*sum(u*u for u in prevQ[k]))))))/delta for k in quat}
  vel={k:(v-prevP[k])*1000/delta for k,v in xyz.items()}
  row['peak_rot']=peak(rot);row['peak_speed']=peak({k:np.linalg.norm(x) for k,x in vel.items()})
  if prevV:row['peak_dv']=peak({k:np.linalg.norm(v-prevV[k]) for k,v in vel.items()})
  prevV=vel
 for side,n in soles.items():
  hip,knee,ankle,upper,elbow,wrist=[xyz[k+'.'+side] for k in ('Thigh_1','Knee_1','Foot','UpperArm_1','Forearm_1','Wrist')]
  v=coords[n];z=(v[:,2]-floor)*1000;heel=rest[n][:,1]>-.015
  near=z<=2.
  d=row[side]=dict(knee=angle(knee-hip,ankle-knee),elbow=angle(elbow-upper,wrist-elbow),gap=rnd(z.min()),heel=rnd(z[heel].min()),toe=rnd(z[~heel].min()),contact=int(near.sum()),ankle_mm=position(ankle))
  fwd=-np.asarray(motion.matrix_world)[:3,1].copy();fwd[2]=0.;fwd/=max(1e-8,np.linalg.norm(fwd))
  direction=ankle-hip
  knee_proj=hip+direction*np.dot(knee-hip,direction)/np.dot(direction,direction)
  d['bend_mm']=rnd(np.dot(knee-knee_proj,fwd)*1000)
  if prev and f not in cuts:
   u=prevC[n];mask=near&((u[:,2]-floor)<=.002)
   if mask.any():
    slide=np.linalg.norm(u[mask,:2]-v[mask,:2],axis=1)*1000
    d.update(slide=rnd(np.median(slide)),slide_max=rnd(slide.max()),shared=int(mask.sum()))
 records.append(row)
 prevP,prevQ,prevC,prev=xyz,quat,coords,row
 if idx%24==0:print('check',f,round(time.time()-start,1),flush=True)
def ranges(seq):
 out=[]
 for f in seq:
  if not out or f>out[-1][1]+step:out.append([f,f])
  else:out[-1][1]=f
 return out
def counts(key):
 return {k:dict(frames=ranges([x['f'] for x in records if k in x[key]]),n=sum(k in x[key] for x in records),max=max([x[key].get(k,0),x['f']] for x in records)) for k in sorted(set(k for x in records for k in x[key]))}
summary={'hits':counts('hits'),'seam':counts('seam'),'inner':counts('inner'),'airborne':ranges([x['f'] for x in records if not x['L']['contact'] and not x['R']['contact']])}
for side in 'LR':
 d=summary[side]={'ground':ranges([x['f'] for x in records if x[side]['contact']])}
 for key in ('gap','knee','bend_mm','elbow','slide','slide_max'):
  seq=[[x[side][key],x['f']] for x in records if key in x[side]]
  if seq:d[key]=[min(seq),max(seq)]
 d['under_floor_gt_1mm']=ranges([x['f'] for x in records if x[side]['gap']<-1])
 d['contact_drift_mm']=[]
 for lo,hi in d['ground']:
  samples=[x[side] for x in records if lo<=x['f']<=hi][1:]
  d['contact_drift_mm'].append({'frames':[lo,hi],'pairs':len(samples),'with_shared':sum('slide' in x for x in samples),'sum_median':rnd(sum(x.get('slide',0.) for x in samples))})
 for key in ('slide','knee'):
  v=[x[side].get(key,0.) for x in records]
  if key=='slide':d['slide_gt_4mm']=ranges([x['f'] for x in records if x[side].get(key,0)>4])
  elif len(v)>1:d['peak_knee_delta']=max([rnd(abs(y-z)/(frames[i+1]-frames[i])),frames[i+1]] for i,(y,z) in enumerate(zip(v,v[1:])) if frames[i+1] not in cuts)
for k in ('peak_rot','peak_speed','peak_dv'):
 summary[k]=max(([x[k][1],x['f'],x[k][0]] for x in records if k in x),default=None)
summary['anchors']={k:[min(x['anchors'][k] for x in records),max(x['anchors'][k] for x in records)] for k in ('0938','0939','0940')}
summary['pin_max_mm']={key:max(r['weld_mm'][key]for r in records)for key in pin_map}
report.update(summary=summary,frames=records)
dest.write_text(json.dumps(report,ensure_ascii=False,allow_nan=False,indent=1),'utf8')
if cached:
 cached['group']=np.array(group)
 np.savez(dest.parent.parent/'Temp'/('fit'+tag+'.npz'),**cached)
print('result',*[json.dumps(summary[k])for k in ('hits','inner','seam','pin_max_mm')],round(time.time()-start,1),flush=True)

