from pathlib import Path
exec((Path(__file__).parent.parent/'Tools/base.py').read_text('utf8'))
exec(tool('mesh'))
assert mode=='read'
input_motion=base/'Tools'/('probeArmsA.npz' if detail==1 else 'probeArmsB.npz')
srcdata=dict(np.load(input_motion))
first=1062 if detail==1 else 1173
count=len(next(iter(srcdata.values())))
A=src.pose.bones
names=['上半身','下半身']+[side+n for side in '左右'for n in ('足','ひざ','足首','つま先')]
channels={A[n].path_from_id('rotation_quaternion'):q for n,q in srcdata.items()}
for n in names:channels[A[n].path_from_id('rotation_quaternion')]=np.tile(tuple(A[n].rotation_quaternion),(count,1))
channels[A['全ての親'].path_from_id('location')]=np.zeros((count,3))
strip_action(src,'QA',channels,first)

s.frame_end=first+count-1
if len(args)>3 and args[3]=='render':
 exec(tool('render'));cam.parent=None
 for j in map(int,args[4:]):
  sample(first+j)
  shoot('arm-'+tag+'-'+str(j),-19,1.64,(0,-.081,1.132),396,528,5,4)
 raise SystemExit(0)
m=get('0972');skin=evaluate(m).data
group=[max(((g.weight,m.vertex_groups[g.group].name)for g in v.groups if m.vertex_groups[g.group].name.startswith('DEF-')),default=(0,'?'))[1] for v in skin.vertices]
mask=np.array([g.startswith(('DEF-Wrist','DEF-Finger'))for g in group])
p,t=surface('0972');th=t[mask[t].sum(1)>1]
left=['0938','0941','0935'];right=['0939','0942','0936'];skirts=['0940','Dress','Cascade','Trim','Turn','Middle']
heads=['0010','0538','0539','F1.SideLocks','0009','0937','0948','0949','0950','0612','0635','0729','0752','0953']
pairs=[(n,m)for n in left+right for m in skirts+heads]+[(n,m)for n in left for m in right]+[(n,'0972')for n in left[:2]+right[:2]+['0940','Dress']]+[('H',n)for n in heads+skirts]+[('0940','Dress')]
def check(j):
 sample(first+j)
 trees={};vs={};indices={};bounds={}
 for n in set([k for pair in pairs for k in pair]) - {'H'}:
  v,t=surface(n)
  vs[n]=v;indices[n]=t
  bounds[n]=v.min(0),v.max(0)
 vs['H']=vs['0972'];indices['H']=th;bounds['H']=(vs['H'][mask].min(0),vs['H'][mask].max(0))
 def tree(n):
  if n not in trees:trees[n]=bvh(vs[n],indices[n])
  return trees[n]
 issues={}
 for n,m in pairs:
  lo,hi=bounds[n];l,h=bounds[m]
  if (lo>h).any() or (l>hi).any():continue
  hits=tree(n).overlap(tree(m))
  if hits:
   mid=vs[n][indices[n][[a for a,b in hits]]].mean((0,1))
   issues[n+'/'+m]=[len(hits),np.round(mid*1000).astype(int).tolist()]
 if issues:print(j,issues,flush=True)
 return {'j':j,'issues':issues}
fs=list(map(int,args[3:])) if len(args)>3 else range(0,count,max(1,detail))
out=[check(j)for j in fs]
(base/f'Temp/armsSim{detail}.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
