"""Four-influence export variant of the fixed shortlow fit.
Where needed transfer the smaller of the two upper-leg secondary twists
to its ipsilateral parent. No change to vertex order, triangle indices,
bind-space coordinates, aggregate thigh weighting or pelvis weighting.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shortlow import *
def compress():
 a=np.load(U/'shortlow.npz')
 q=a['p'];ix=a['idx'];w=a['ws']
 assert name[[101,102,109,110]].tolist()==['DEF-Thigh_1.L','DEF-Thigh_2.L','DEF-Thigh_1.R','DEF-Thigh_2.R']
 dense=np.zeros((len(q),len(name)));np.add.at(dense,(np.arange(len(q))[:,None],ix),w)
 touched=np.flatnonzero((dense>1.e-9).sum(1)>4)
 for j in touched:
  while (dense[j]>1.e-9).sum()>4:
   choices=[k for k in [102,110] if dense[j,k]>1.e-9 and dense[j,k-1]>1.e-9]
   small=min(choices,key=lambda k:dense[j,k])
   dense[j,small-1]+=dense[j,small];dense[j,small]=0.
 ix4=np.argsort(-dense,axis=1,kind='stable')[:,:4]
 w4=np.take_along_axis(dense,ix4,axis=1)
 assert np.min(w4)>=0. and np.max(abs(w4.sum(1)-1))<1.e-8
 w4/=w4.sum(1)[:,None];ix4[w4<1.e-10]=0
 np.savez(U/'short4.npz',p=q,idx=ix4.astype('i'),ws=w4)
 print('touched',len(touched),'count',np.unique((w4>0).sum(1),return_counts=True))
 err=[];ratio=[]
 for k in range(len(M)):
  current=pose(q,ix4,w4,k)
  err.append(float(max(norm(current-pose(q,ix,w,k)))))
  ratio.append(float(max(lengths(current)/lengths(q))))
 print('comparison mm',max(err),'max ratio',max(ratio))
 print('transferred',np.percentile(w[touched,4],[50,95,100]))
 (U.parent/'Audit'/'short4_mapping.json').write_text(json.dumps(dict(transferred_vertices=len(touched),vertex_count=len(q),max_influences=int((w4>0).sum(1).max()),max_distance_mm=max(err),n_test_frames=len(M),max_edge_ratio=max(ratio),method='on >4-influence vertices only, combine the smallest secondary thigh twist with its ipsilateral primary. Pose comparison against shortlow for F000..171. Untested opposing thigh twist animations may differ.'),ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':compress()