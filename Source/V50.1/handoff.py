"""Generate V50.1 engineering handoff from the actual local-index meshes; does not bless any source data."""
from audit import *
from collections import Counter
import hashlib
M=D/'Mapping';H=R.parent/'工程管理'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def renderindex(k):return np.arange(sel(k).start,sel(k).stop)
def binding():
 p=read(H/'interfaces.json');catalog=read(R/'Motion/catalog.json')
 src=p['motion']['clips']
 assert len(src)==21 and sum(x['frames']for x in src)==2611
 assert len(s.rig)==156 and len(s.meta['fitNames'])==366
 assert p['base_pins']['Rig/rig156.json']==sha(R/'Rig/rig156.json')
 for item in src:
  f=R/item['path']
  assert sha(f)==item['sha256'] and f.stat().st_size==item['frames']*4368
  assert next(a for a in catalog['clips'] if a['id']==item['id'])['timeline']==item['timeline']
 ss=read(R/'Rig/seams50.json')
 rows=[]
 for a in ss['rows']:
  k=a['piece'];p0=Q[sel(k)][a['local']]
  assert np.ptp(np.r_[p0,Q[sel(943)][a['strip']]],axis=0).max()<.0000001
  rows.append(dict(a,mm=(p0[0]*1000).round(6).tolist()))
 save(M/'seams501.json',dict(version='50.1-G1',units='mm',rows=rows,pairs=ss['pairs'],strip=943,source=sha(R/'Rig/seams50.json'),profile=sha(M/'profile.npz'),patch=sha(D/'patch.npz'),anchors={str(j):[[i,int(h)] for i,h in enumerate(extra[j]['anchors'])if h>=0]for j in [974,975]}))
 fixed=set(pairs.ravel())|set(extra[974]['anchors'])|set(extra[975]['anchors'])
 zones=[];spl=[];ef=[]
 for k in [937,938,939,940,943,947,974,972]:
  if k in extra:
   pp=Q[extra[974]['anchors']]if k==974 else extra[k]['pos']
   tt=extra[k]['faces'];glob=extra[974]['anchors']if k==974 else np.full(len(pp),-2)
  else:pp=Q[sel(k)];tt=tris(k);glob=renderindex(k)
  u,inv=np.unique(pp,axis=0,return_inverse=True);inv=inv.reshape(-1)
  ed=np.concatenate([tt[:,[i,(i+1)%3]]for i in range(3)])
  orig=Counter(map(tuple,np.sort(ed,1)));weld=Counter(map(tuple,np.sort(inv[ed],1)))
  lock=np.isin(glob,list(fixed))
  if k in (938,939):
   for h,l in edges(tt):
    ef.append(dict(mesh=k,a=h,b=l,paired_ends=int(glob[h] in set(pairs[:,0]))+int(glob[l] in set(pairs[:,0])),support_pins=int(lock[h])+int(lock[l]),old_length=1000*length(xyz[glob[h]]-xyz[glob[l]]),new_length=1000*length(pp[h]-pp[l]),old112=int(min(z0[str(k)+'_mm'][[h,l]])<=112),new112=int(min(z1[str(k)+'_mm'][[h,l]])<=112)))
  for i,t in enumerate(tt):
   x,y,z=pp[t].mean(0);side='L'if x>=0 else 'R';X=abs(x)
   classes=[]
   for a,b in zip(t,np.roll(t,-1)):
    geo=weld[tuple(sorted((inv[a],inv[b])))]
    if lock[a]and lock[b]:c='fixed'
    elif orig[tuple(sorted((a,b)))]==1 and geo==2:c='split'
    elif geo>=3:c='junction-review'
    elif geo==1:
     if k in (937,947)and z>1.29 and X<.175:c='design-rim'
     else:c='overlap-slide'
    else:c='inside'
    classes.append(c)
   sector={937:'hood',947:'yoke',938:'sleeve',939:'sleeve',943:'common-tape',974:'shoulder-infill',940:'coat',972:'body'}[k]
   cover='covered';allow='0972;cloth' if k!=972 else 'cloth'
   if k==972:
    reg=extra[972]['region'][t];grp=int(np.bincount(reg).argmax())
    if grp in (8,9):cover='hand'
    elif grp>=10:cover='leg-separate'
    elif z>1.375:cover='neck'
    elif z>1.29 and y<-.02 and X<.029:cover='neckline-review'
    elif z>1.315 and X<.14 and X>.031 and grp in [1,2,4,5]:cover='shoulder-review'
    elif z>1.18 and X>.073 and y>.005:sector='posterior-axilla'
    elif grp in (4,5,6,7):sector='arm'
   elif k in (938,939):
    h=z1[str(k)+'_mm'][t].mean()
    sector=('sleeve-free'if h>112 else ('cap' if z>=1.30 else ('posterior-axilla'if y>.012 else 'anterior-axilla')))
   elif k==940:
    if z>1.17 and X>.08 and y>.01:sector='posterior-axilla'
    elif z<1.09:sector='lower-coat'
   if 'design-rim'in classes:cover='design-boundary'
   zones.append(dict(mesh=k,tri=i,a=t[0],b=t[1],c=t[2],side=side,sector=sector,coverage=cover,ab=classes[0],bc=classes[1],ca=classes[2],pins=int(sum(lock[t])),slip='between-pins' if lock[t].any()else 'tangential',allowed_touch_only=allow))
 for k in pieces:
  tt=tris(k);E=edges(tt);p=xyz[sel(k)];_,inv=np.unique(p,axis=0,return_inverse=True);inv=inv.reshape(-1)
  neig=[set() for i in range(len(p))]
  for x,y in E:neig[x].add(inv[y]);neig[y].add(inv[x])
  for h,i in split[k].T:
   spl.append(dict(panel=k,i=i,j=h,common_adjacent_groups=len(neig[i]&neig[h]),same_weight=bool(np.array_equal(w[sel(k)][h],w[sel(k)][i])and np.array_equal(ids[sel(k)][i],ids[sel(k)][h])),use='coincident-position-only',index_weld=False))
 csvout(M/'faces.csv',zones);csvout(M/'splits.csv',spl);csvout(M/'edges.csv',ef)
 summary=dict(version='50.1-G1',scope='local-test-only',source='V50',reference='V48',interface=sha(H/'interfaces.json'),bone_count=156,tracks=21,bone_frames=2611,fit_slots=366,clips=src,coverage_faces=dict(Counter(a['mesh']for a in zones)),split_rows=len(spl),sleeve_edges=len(ef),reference_pins={k:sha(R/k)for k in ['Model/Blender/game.blend','Model/Blender/master.blend','Rig/rig156.json','Model/Web/character-static.glb.gz','Rig/cloth50.json','Rig/seams50.json','Model/Web/garments50.json','Physics/reference.json','Motion/catalog.json','Cache/Web/full-contact.gz','Cache/Web/turn-contact.gz','Motion/Clips/full.gz','Motion/Clips/turn.gz']})
 affected=[str(x.relative_to(R).as_posix())for x in (R/'Cache').rglob('*.gz') if any(s in x.name for s in ['-pose','collision','-overlay','-contact'])]
 summary['retired_on_candidate']=sorted(affected)
 summary['retired_semantics']=['V50 cloth pose, final contact, displacement normals and previews for all clips','V50 Fit geometric response on changed local weights; retain addressing only','V50 support distances and raw 0975 body transfer','entire V50 web cache must not be used as candidate']
 summary['candidate_inputs']={str(x.relative_to(D).as_posix()):sha(x)for x in [D/'patch.npz',D/'Inner/patch.npz',D/'Inner/support.npz',D/'Inner/fix.py',D/'calibrate.py',D/'solve.py',D/'tailor.py',D/'Blender/bridge.npz',*M.glob('*.csv'),M/'profile.npz',M/'seams501.json']}
 summary['solver_readonly']={f.name:sha(f)for f in (R/'Physics/engine').glob('*.py')}
 summary['evidence']={f.name:sha(f)for f in F.glob('*.npz')}
 save(M/'handoff.json',summary)
 print(len(spl),len(ef),len(zones),len(affected));print([a for a in spl if a['panel']==940 and a['j']==661 or a['panel']==946 and a['j']==4])
if __name__=='__main__':binding()
