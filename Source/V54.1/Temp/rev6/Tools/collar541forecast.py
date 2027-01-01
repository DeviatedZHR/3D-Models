from pathlib import Path
import sys,hashlib,numpy as np,json
R=Path(__file__).resolve().parents[1];T=R/'Temp';sys.path.insert(0,str(R/'Tools'))
if 'bpy'in sys.modules:
 from base541 import load541,b16,C,out
 for tag in ('B1',):
  s,o=load541(tag,out)
  dg=C.evaluated_depsgraph_get()
  v,t=b16.geom(o['0972'],dg)
  vs=[v];fs=[t];idx=len(v)
  for ob in s.objects:
   if ob.hide_render or ob.type!='MESH' or ob==o['0972']:continue
   p,f=b16.geom(ob,dg)
   if not len(p)or p[:,2].max()<1225:continue
   vs.append(p);fs.append(f+idx);idx+=len(p)
  pv,pf=b16.geom(o['0937'],dg)
  np.savez(T/f'collarFormal{tag}.npz',v=np.vstack(vs),f=np.vstack(fs),skin=len(t),collar=pv,sha=hashlib.sha256(out.read_bytes()).hexdigest())
else:
 import open3d as od
 obj={}
 for tag in ('B1',):
  data=np.load(T/f'collarFormal{tag}.npz');v=data['v'];f=data['f'];n=int(data['skin'])
  ix=np.linalg.norm(v-data['collar'][129],axis=1).argmin();v[ix,1]+=8.5
  s=od.t.geometry.RaycastingScene(nthreads=2);s.add_triangles(np.ascontiguousarray(v,'f'),np.ascontiguousarray(f,'u4'))
  b=od.t.geometry.RaycastingScene(nthreads=2);b.add_triangles(np.ascontiguousarray(v,'f'),np.ascontiguousarray(f[:n],'u4'))
  print(tag,data['sha'].item(),flush=True)
  q=data['collar'][[133,138,142,146,151,220,223,227,229,236]]
  md=b.compute_distance(q.astype('f')).numpy()
  print(md,'median',np.median(md),flush=True)
  obj[tag]={'sha':data['sha'].item(),'inner_rim_mm':md.tolist(),'views':{}}
  for angle in [-70,-58,-45,-39,-32,-20,0,20,32,39,45,58,70]:
   for el in [25,40,43,50,60,72]:
    az,pr=np.deg2rad([angle,el]);r=np.array([np.cos(az),np.sin(az),0]);u=np.array([np.sin(az)*np.cos(pr),-np.cos(az)*np.cos(pr),np.sin(pr)]);y=np.cross(u,r)
    box=np.stack(np.meshgrid([-158,158],[-140,0],[1230,1315]),-1).reshape(-1,3)-[0,0,1350]
    x0,x1=np.clip([np.floor((box@r).min()*2),np.ceil((box@r).max()*2)],-360,360)
    y0,y1=np.clip([np.floor((box@y).min()*2),np.ceil((box@y).max()*2)],-360,360)
    xx,yy=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1))
    pts=((xx[...,None]*r+yy[...,None]*y)*.5+u*600+[0,0,1350]).astype('f')
    rays=np.concatenate([pts,np.broadcast_to(-u,pts.shape)],axis=-1).astype('f')
    ans=s.cast_rays(rays,nthreads=2);mask=ans['primitive_ids'].numpy()<n
    skin=pts[mask]-u*ans['t_hit'].numpy()[mask,None]
    x,ym,z=skin.T;hits=skin[(np.abs(x)>65)&(np.abs(x)<158)&(ym<0)&(ym>-140)&(z<1315)&(z>1230)]
    obj[tag]['views'][f'{angle}/{el}']=len(hits)
    if tag=='B1' and len(hits)>0: print('flag',angle,el,len(hits),hits[:3],flush=True)
  vals=obj[tag]['views']
  print(tag,vals['39/40'],vals['58/43'],sum(vals.values()),flush=True)
 obj['scope']='F171 selected shoulder skin patch |X| 65..158, Y -140..0, Z 1230..1315 mm. Orthographic, 0.5 mm per pixel, 360x360 mm field centred at (0,0,1350). Opaque geometry, no AA. 13 headings by 6 positive elevations. Rim points 133 138 142 146 151 220 223 227 229 236.'
 (R/'Audit/collarForecast.json').write_text(json.dumps(obj,indent=1),'utf8')
