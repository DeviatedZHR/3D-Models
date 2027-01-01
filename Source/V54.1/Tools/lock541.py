"""V54.1 B1 vs V54 A1. Use the existing 172-frame eval16/eval15 caches only."""
from pathlib import Path
import sys,hashlib,json
import numpy as np
from scipy.spatial import cKDTree
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R.parent/'V53.11/FoldStudy/Tools'))
from measure import k,lines,lens
versions={'A1':R,'B1':R}
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while b:=f.read(2097152):h.update(b)
 return h.hexdigest()
def load(name):
 return tuple(np.load(p/'Temp'/(tag+name),mmap_mode='r')for tag,p in versions.items())
def movement(a,b):
 assert a.shape==b.shape and len(a)==172
 # Peak norm per vertex and frame on the complete sampled motion.
 dd=np.zeros(a.shape[:2])
 for i in range(172):dd[i]=np.linalg.norm(a[i].astype('d')-b[i],axis=1)
 assert np.isfinite(dd).all()
 return dd
def report(dd):
 f,i=np.unravel_index(np.argmax(dd),dd.shape)
 return dict(vertices=dd.shape[1],exact=not np.any(dd),changed=int(np.sum(dd.max(0)>0)),over_1micron=int(np.sum(dd.max(0)>.001)),peak_mm=float(dd.max()),peak_frame=int(f) if dd.max() else None,peak_index=int(i) if dd.max() else None)
def skirt(v,t):
 # V53.15 match15 conventions: follow F000 edge-interpolated cross-sections on the material.
 v=v.astype('d'); ll=lines(v[0],t); measured=lens(v,ll);e=k.edges(t);a,b=e.T
 lengths=np.linalg.norm(v[:,a]-v[:,b],axis=-1)
 select=(v[0,e,2].mean(1)<1080)&(lengths[0]>1.)
 strain=lengths[:,select]/lengths[0,select]
 rows={'n':int(sum(select)),'P95':np.percentile(strain,95,axis=1),'P99':np.percentile(strain,99,axis=1),'max':strain.max(1)}
 for d in ['V','H']:
  g={n:ar for n,ar in measured.items()if n.startswith(d) and ar[0]>150}
  m=np.array(list(g.values()))
  rows[d]=m.sum(0)/m[:,0].sum()-1
  rows[d+'abs']=abs(m/m[:,0,None]-1).max(0)
  rows[d+'lines']=g
 return rows
def peaks(rows,start,end):
 summary={}
 for d in ['V','H']:
  g=rows[d+'lines'];a=rows[d];m=np.stack(list(g.values()))
  ch=(m/m[:,0,None]-1)[:,start:end+1]
  i,j=np.unravel_index(np.argmax(abs(ch)),ch.shape)
  peak=int(np.argmax(abs(a[start:end+1])))+start
  summary[d]={'lines':len(g),'peak_total_signed_pct':float(100*a[peak]),'peak_total_frame':peak,
             'peak_line_signed_pct':float(100*ch[i,j]),'peak_line_id':list(g)[i],'peak_line_frame':int(j+start),
             'F160_total_pct':float(100*a[160]),'F165_total_pct':float(100*a[165])}
 return summary
def convert(x):
 if isinstance(x,dict):return {k:convert(v) for k,v in x.items()}
 if isinstance(x,np.ndarray):return x.round(9).tolist()
 if isinstance(x,np.generic):return x.item()
 return x
def run():
 d={'frames':list(range(172)),'source':'Archived A1 V54 vs B1 V54.1. Evaluated geometry from the existing caches only. Coordinates and norm differences in mm. The legacy Dress, 0972 and 0973 slots in the base mesh are excluded: use _dress.npz and the actual body/shorts slices appended by eval16.py. No material, UV, bone roll, weight or subframe equality is inferred.',
 'skirt_method':'V53.15 match15 / V53.11 FoldStudy. F000 material segments at azimuth step 15° (+0.69°), Z < 1080 for V, Z 845..1070 (+0.31) every 25 mm for H. Retain lines >150 mm. V/H = total length divided by F000 total, minus one (fractions); Vabs/Habs = largest individual absolute fraction. P95/P99/max edge ratios start from F000, edge midpoint Z<1080, edge length >1 mm. Summary keys ending _pct are in %.','blend':{},'cache':{}}
 for tag,r in versions.items():
  p=next((r/'Blender').glob('*.blend'))
  d['blend'][p.name]=sha(p)
  d['cache'][tag]={p.name:sha(p)for p in sorted((r/'Temp').glob(tag+'*.np*'))}

 main=load('.npy');ma,mb=main
 assert ma.shape==mb.shape==(172,len(k.v)+len(k.q)+2088,3)
 dist=movement(ma,mb);base=dist[:,:len(k.v)];labels=np.asarray(k.lab)
 pin=~np.isin(labels,['0972','0973','Dress','0940','0943','0955','0956','0937'])
 arms=np.isin(labels,['0938','0939','0941','0942','0845','0846','0847'])
 ids=sorted(set(labels[pin]))
 dif=d['dif']={}
 dif['body']=report(dist[:,len(k.v):len(k.v)+len(k.q)])
 rest=ma[171,len(k.v):len(k.v)+len(k.q)];x,y,z=rest.T
 req=(x<0)&(x>-191)&(z>665)&(z<862)&(y<65)
 bd=dist[:,len(k.v):len(k.v)+len(k.q)]
 dif['body_outside_thigh']=report(bd[:,~req])
 dif['thigh']=report(bd[:,req])
 dif['shorts']=report(dist[:,len(k.v)+len(k.q):])
 dif['head']=report(base[:,k.select(k.head)])
 dif['other_parts']=report(base[:,pin & ~arms])
 dif['ring_updates']={n:report(base[:,labels==n])for n in ['0845','0846','0847']}
 dif['sleeve_updates']={n:report(base[:,labels==n])for n in ['0938','0939','0941','0942']}
 dif['unchanged_parts']=report(base[:,pin])
 dif['unchanged_parts']['mesh_count']=len(ids)
 dif['unchanged_parts']['per_mesh']={str(n):report(base[:,labels==n])for n in ids}
 ba,bb=load('_bones.npz')
 assert ba.files==bb.files and np.array_equal(ba['frames'],np.arange(172))
 dif['bones']={'counts':[len(ba['names']),len(ba['src_names'])], 'same':{n:np.array_equal(ba[n],bb[n])for n in ba.files}}
 for n in ['heads','tails','src_heads','src_tails']:dif['bones'][n]=report(movement(ba[n],bb[n]))
 ext=load('_extra.npz');a,b=ext;split=int(a['waist_start'])
 assert split==int(b['waist_start'])==429
 dif['extra_connectivity']=np.array_equal(a['f'],b['f'])
 ed=movement(a['p'],b['p']);dif['waist']=report(ed[:,split:]);dif['facing']=report(ed[:,:split])
 wa,wb=load('_dress.npz');vec=wa['p'];k0=vec.shape[1];w=wb['p'];f=wa['f'];fw=wb['f']
 hem=np.load(R.parent/'V53.14/Tools/dress14.npz')['base'][:,2]<1078
 g=movement(vec,w[:,:k0]);dif['hem']=report(g[:,:len(hem)][:,hem]);dif['white_old_ids']=report(g)
 dif['white_old_ids'].update(added_vertices=w.shape[1]-k0,added_triangles=len(fw)-len(f),old_faces_preserved=np.array_equal(f,fw[:len(f)]),min_F000_Z_changed=float(vec[0,g.max(0)>0,2].min()) if g.max()>0 else None,min_F000_Z_added=float(w[0,k0:,2].min()))
 ca,cb=load('_coat.npz');p,q=ca['p'],cb['p'];ta,tb=ca['f'],cb['f']
 cd=movement(p,q);dif['coat']=report(cd);dif['blue_hem']=report(cd[:,p[0,:,2]<1080])
 changed=(ta!=tb).any(2)
 flips=True
 for j in range(172):
  tri=ta[j,changed[j]];other=tb[j,changed[j]]
  if len(tri)%2:flips=False;continue
  for n in range(0,len(tri),2):
   aa=np.unique(tri[n:n+2]);zz=np.unique(other[n:n+2]);flips&=len(aa)==4 and np.array_equal(aa,zz)
 dif['coat'].update(triangulation_diff_frames=np.flatnonzero(changed.any(1)).tolist(),changed_face_records=int(changed.sum()),quad_vertex_sets_preserved=bool(flips),min_F000_Z_difference=float(p[0,ta[changed],2].min())if changed.any()else None,min_F000_Z_changed=float(p[0,cd.max(0)>0,2].min()))
 seam=base[:,labels=='0943'];moving=seam.max(0)>0
 diff=dif['seam0943']=report(seam)
 for tag,surf,source in [('A1',p,ma),('B1',q,mb)]:
  ids=np.flatnonzero(labels=='0943')[moving]
  if not len(ids):continue
  mismatch=[cKDTree(surf[j]).query(source[j,ids])[0].max()for j in range(172)]
  diff[tag+'_moving_seam_max_distance_to_nearest_coat_vertex_mm']=float(max(mismatch))
 d['skirt']={};d['summary']={}
 for name,x,y,ta0,tb0 in [('Dress',vec,w,f,fw),('0940',p,q,ta[0,ta[0].any(1)],tb[0,tb[0].any(1)])]:
  v0,v1=skirt(x,ta0),skirt(y,tb0)
  d['skirt'][name]={'A1':v0,'B1':v1}

  lineMismatch={dir:max(float(abs(v0[dir][m]-v1[dir][m]).max()) for m in v0[dir])for dir in ['Vlines','Hlines']}
  cross={}
  lineSources=lines(x[0].astype('d'),ta0)
  for z in ['Vlines','Hlines']:
   for line in v0[z]:
    err=np.abs(v1[z][line]-v0[z][line])
    if not err.any():continue
    a,b,_=lineSources[line]
    vs=np.unique(np.r_[a,b])
    if name=='0940':vs=vs[cd[:,vs].max(0)>0]
    cross[line]=dict(max_delta_mm=float(err.max()),peak=int(err.argmax()),differing_frames=np.flatnonzero(err>0).tolist(),moved_endpoint_ids=vs.tolist(),min_F000_Z=float(x[0,vs,2].min()))
  d['summary'][name]={'max_frame_length_difference_mm':lineMismatch,
  'changed_lines':cross,'same_F130_171':all(np.array_equal(v1[z][line][130:],v0[z][line][130:])for z in ['Vlines','Hlines']for line in v0[z])and all(np.array_equal(v1[lab][130:],v0[lab][130:])for lab in ['V','H','Vabs','Habs','P95','P99','max']),
  'max_total_delta_percentage_points':{z:float(np.max(abs(v0[z]-v1[z]))*100)for z in ['V','H']},
  'max_fraction_delta':{lab:float(np.max(abs(v0[lab]-v1[lab])))for lab in ['V','H','Vabs','Habs','P95','P99','max']},
  'B1_F130_171':peaks(v1,130,171),'B1_F145_171':peaks(v1,145,171),'B1_F150_171':peaks(v1,150,171)}
  print(name,d['summary'][name])
 for n,z in dif.items():print(n,{a:c for a,c in z.items() if a not in ['per_mesh','heads','tails','src_heads','src_tails']}if isinstance(z,dict)else z)
 d['locked_geometry_matches']=all(dif[n]['exact']for n in ('body','shorts','head','unchanged_parts','waist','hem','blue_hem')) and all(dif['bones']['same'].values()) and all(not any(x['max_frame_length_difference_mm'].values())for x in d['summary'].values())
 d['locked_vertices_and_sampled_bones_match']=all(dif[n]['exact']for n in ('body','shorts','head','unchanged_parts','waist','hem','blue_hem')) and all(dif['bones']['same'].values())
 d['sit_rise_lengths_match']=all(v['same_F130_171']for v in d['summary'].values())
 d['full_motion_all_lines_match']=all(not any(x['max_frame_length_difference_mm'].values())for x in d['summary'].values())
 d['locked_except_requested_edits']=all(dif[x]['exact']for x in ('body_outside_thigh','shorts','head','other_parts','waist','hem','blue_hem')) and all(dif['bones']['same'].values()) and d['full_motion_all_lines_match'] and dif['thigh']['peak_mm']<.35
 d['max_tracked_delta_mm']=max(x for v in d['summary'].values()for x in v['max_frame_length_difference_mm'].values())
 d['geometry_within_contact_tolerance']=all(dif[x]['exact']for x in ('body_outside_thigh','shorts','head','other_parts','hem','blue_hem')) and all(dif['bones']['same'].values()) and dif['thigh']['peak_mm']<.3 and dif['waist']['peak_mm']<=.0005 and d['max_tracked_delta_mm']<=.0005
 d['contact_tolerance_mm']=.0005
 d['criterion']='locked_geometry_matches combines locked_vertices_and_sampled_bones_match AND full_motion_all_lines_match. The latter is a stricter diagnostic, comparing even section segments whose interpolation uses a moving endpoint above the hem cutoff. F130–171 sit/rise equality is reported separately. Changes to individual blue jacket lines and their moving source vertices are listed in changed_lines.'
 print('locked with full motion lines',d['locked_geometry_matches'],'locked vertices and sampled bones',d['locked_vertices_and_sampled_bones_match'],'sit/rise',d['sit_rise_lengths_match'])
 (R/'Audit/lock541.json').write_text(json.dumps(convert(d),indent=1,ensure_ascii=False,allow_nan=False),'utf8')
if __name__=='__main__':run()
