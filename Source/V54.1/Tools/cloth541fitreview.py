from pathlib import Path
import numpy as np, json,hashlib
R=Path(__file__).resolve().parents[1];T=R/'Temp'
D=np.load(T/'clothFitFinal.npz')
sha=str(D['sha256'])
assert sha==hashlib.sha256(next((R/'Blender').glob('*.blend')).read_bytes()).hexdigest()
result={'sha256':sha,'prior_sha':'6d1626b7587519d3e9725fe462aec32d36b06641fb5efa66d8ba9dfd1b25fc41','method':'Actual 172 evaluated poses and triangulation. Changed range = triangles touching vertices differing by >0.001 mm at F171. Tangent is dP/dU projected against evaluated normals, sampled at five frames. Area fractions reference the entire garment mesh. No claim of rendered pixel values.'}
norm=lambda x:np.linalg.norm(x,axis=-1)
def unit(v):return v/np.maximum(norm(v)[...,None],1e-15)
def edges(v):return norm(v-np.roll(v,1,-2))
for k in ('0937','0940'):
 p=D[k];f=D[k+'f'];normal=D[k+'b']
 g=np.load(T/f'clothFormal_{k}.npz');old=np.load(T/f'cloth6d_{k}.npz')
 attr=g['li'];moved=norm(g['p']-old['p'])>.001
 c=np.load(T/('clothUV_'+str(g['atlas_tag'])+'.npz'))
 chest=k=='0940'and bool(g.get('chest_fit',False))
 u0=c['uv'] if k=='0937' else np.load(R/'Tools/fitWeave.npz' if chest else T/'clothFlow_0940.npz')['attribute'][:,:2]
 u=u0.astype('d')*(float(c['res'])/float(c['ppm']))
 assert np.array_equal(f[171],g['idx'])
 vi=attr[f];keep=moved[vi].any(-1);v=p[np.arange(172)[:,None,None],vi];t=u[f]
 dp=edges(v);du=edges(t);rr=du/dp
 N=np.cross(v[:,:,1]-v[:,:,0],v[:,:,2]-v[:,:,0]);area=norm(N)*.5
 bad=((rr<.5)|(rr>2)).any(-1)
 wt=(area*(bad&keep)).sum(1)/area.sum(1)*100.
 wtfull=(area*bad).sum(1)/area.sum(1)*100.
 r0=du[171]/edges(old['p'][vi[171]])
 z=keep[171]&bad[171]&((r0>=.5)&(r0<=2)).all(1)
 checks={}
 for l,j in enumerate((37,122,130,160,171)):
  uv=c['uv'][f[j]];dv=uv[:,1:]-uv[:,:1];P=v[j][:,1:]-v[j][:,:1]
  deriv=np.linalg.inv(dv)@P
  n=normal[l][f[j]];tan=deriv[:,None,0]
  ortho=tan-(n*tan).sum(-1)[...,None]*n
  agreement=(n*unit(N[j])[:,None]).sum(-1)
  checks[j]=dict(min_normal_length=norm(n)[keep[j]].min(),min_normal_face_dot=agreement[keep[j]].min(),invalid_tangents=int((norm(ortho[keep[j]])<1e-8).sum()),min_projected_tangent_norm=norm(ortho)[keep[j]].min(),invalid_uv_jacobians=int((np.linalg.det(dv[keep[j]])<=0).sum()))
 locs=np.flatnonzero(keep[171]&bad[171]);narrow=sorted(set(tuple(sorted([int(x[q]),int(x[q-1])])) for i in locs for x in [vi[171,i]] for q in range(3) if rr[171,i,q]<.5 or rr[171,i,q]>2))
 items=[]
 for a,b in narrow:
  lengths=norm(p[:,a]-p[:,b]);mn=lengths.min();mx=lengths.max()
  items.append(dict(verts=[a,b],physical_mm=[mn,mx],required=[.5*mx,2*mn],possible=bool(.5*mx<=2*mn),frame_min=int(np.argmin(lengths)),frame_max=int(np.argmax(lengths))))
 a=dict(changed_points=int(sum(moved)),changed_faces=int(sum(keep[171])),affected_range_min_scale=rr[keep].min(),affected_range_max_scale=rr[keep].max(),affected_peak_bad_area=wt.max(),affected_peak_frame=int(np.argmax(wt)),affected_bad_frames=int(sum(wt>0)),all_peak_bad_area=wtfull.max(),all_peak_frame=int(np.argmax(wtfull)),bad_standing=locs.tolist(),new_bad_f171=np.flatnonzero(z).tolist(),F171_risky_area_percent=wt[171],F171_full_bad_area_pct=wtfull[171],new_risky_area_mm2=area[171,z].sum(),new_bad_area_pct=area[171,z].sum()/area[171].sum()*100.,max_face_rotation_between_frames_deg=np.degrees(np.arccos(np.clip((unit(N)[1:]*unit(N)[:-1]).sum(-1),-1,1)))[:,z].max(initial=0),min_area_internal=area[keep].min(),new_edges=items,normal_tangent=checks)
 if chest:
  previous=np.load(T/'clothFit3c66.npz')
  assert np.array_equal(previous[k],p) and np.array_equal(previous[k+'f'],f)
  assert np.array_equal(previous[k+'b'],normal)
  oldmap=np.load(T/'cloth3c66_0940.npz')
  assert np.array_equal(g['uv'],oldmap['uv']) and np.array_equal(g['uv0'],oldmap['uv0'])
  pack=np.load(R/'Tools/fitWeave.npz')
  original=pack['orig_attribute'][:,:2].astype('d')*(float(c['res'])/float(c['ppm']))
  on=original[f];before=edges(on)/dp
  prev_bad=((before<.5)|(before>2)).any(2)
  assert not (bad&~prev_bad).any()
  assert (np.linalg.det(t[:,:,1:]-t[:,:,:1])>0).all()
  region=[143,262,436,2890,3823,4047,4048]
  assert not bad[:,region].any()
  olduv=pack['orig_attribute'];newuv=pack['attribute']
  assert np.array_equal(np.unique(olduv,axis=0,return_inverse=True)[1].shape,np.unique(newuv,axis=0,return_inverse=True)[1].shape)
  ids=np.unique(olduv,axis=0,return_inverse=True)[1].ravel()
  orig=np.unique(newuv,axis=0,return_inverse=True)[1].ravel()
  assert len(np.unique(np.c_[ids,orig],axis=0))==len(np.unique(ids))==len(np.unique(orig))
  a['static_trial']=dict(prior_sha=str(previous['sha256']),before_face_frames=int(prev_bad[:,region].sum()),after_face_frames=int(bad[:,region].sum()),min_scale=rr[:,region].min(),max_scale=rr[:,region].max(),new_bad_face_frames=int((bad&~prev_bad).sum()),changed_corners=int(np.count_nonzero((olduv!=newuv).any(1))),seam_changes=0,geometry_changes=0,atlas_changes=0)
  a['target_max_face_rotation_between_frames_deg']=np.degrees(np.arccos(np.clip((unit(N)[1:]*unit(N)[:-1]).sum(-1),-1,1)))[:,region].max()
  view=json.loads((T/'clothfitvisible.json').read_text('utf8'))
  pn=np.array([r['cn'] for r in view]);avg=unit(pn.mean(1))
  a['f133to134_same_geometry_3823']=dict(avg_normal_degrees=np.degrees(np.arccos(np.clip(avg[4]@avg[5],-1,1))),corner_max_degrees=np.degrees(np.arccos(np.clip((pn[4]*pn[5]).sum(1),-1,1))).max(),method='Corner normals read from the geometrically identical 3c665ed7 model. No rendered-pixel inference.')
 result[k]=a
 print(k,json.dumps({i:j for i,j in a.items() if i!='normal_tangent'}))
 print(min(q['min_normal_face_dot'] for q in checks.values()),sum(q['invalid_tangents'] for q in checks.values()))
(R/'Audit/cloth541fitreview.json').write_text(json.dumps(result,indent=1,default=float),'utf8')
