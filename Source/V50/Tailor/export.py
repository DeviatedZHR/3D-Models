"""Independent local-index assets, no inherited blend file animation data."""
from pattern import *
def export():
 meshes=[]
 pieces={k:sel(k) for k in [937,938,939,940,943,946,947]}
 seams=json.loads((R/'Rig/seams50.json').read_bytes())
 look=np.load(R/'Rig/Blender/split.npz')
 remap={str(k):look[key(k)].tolist() for k in pieces if k!=943}
 src=np.load(R/'Rig/Blender/strip50.npy') if (R/'Rig/Blender/strip50.npy').exists() else None
 if src is not None:
  z,h=cKDTree(src).query(xyz[sel(943)])
  print('strip error',z.max(),len(np.unique(h)))
  assert z.max()<.00001 and len(np.unique(h))==208
  remap['943']=h.tolist()
 write(R/'Rig/cloth50.json',dict(mapping=remap,ranges={str(k):[v.start,v.stop] for k,v in pieces.items()},GLB=meta['assetHash']))
 for k,src in [(974,'Tailor/facing.npz'),(975,'Lining/lining.npz')]:
  ar=np.load(R/src);a=ar['anchors'];p=ar['pos'];f=ar['faces']
  assert np.allclose(ar['weights'].sum(1),1) and ar['ids'].max()<156 and f.min()>=0 and f.max()<len(p)
  print(k,len(p),len(f),np.max(abs(p[a>=0]-xyz[a[a>=0]])))
  b=dict(name=key(k),**{i:ar[i].ravel().tolist() for i in ('pos','ids','weights','faces','anchors','body_index','body_weight','fade_index','fade_weight') if i in ar})
  if k==974:b['seamPairs']=seams['pairs']
  meshes.append(b)
 write(assets/'garments50.json',meshes)
if __name__=='__main__':export()

