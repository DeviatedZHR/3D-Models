from pathlib import Path
root=Path(__file__).resolve().parent
exec((root.parents[1]/'v395'/'common.py').read_text())
s=load(root.parents[1]/'v395'/'approved.blend');r=s.objects['RIG_FEMEND'];B=r.pose.bones
hands=[sel('手掌与前臂.'+ss)for ss in 'LR'];legs=[sel('双腿 ·'),sel('35 · 安全')];O=hands+legs+[sel('31 · '+n)for n in ['挂颈内裙','侧裙','钴蓝']]
tag=args[0];q=runpy.run_path(str(root/'final.py'))
if tag!='orig':print(q['apply'](s,701,1276,root/(tag+'.npz')),flush=True)
dg=bpy.context.evaluated_depsgraph_get()
T=list(range(1076,1091))+list(range(1065,1076))+list(range(891,933))+list(range(802,809))+list(range(882,890))+[1147,1148,1157,1172,1173,1197,1198,1207,1224,1225,1000,970,980,990,1010,1025,950,945,1034,1046,1057,1064,1061,1062,1063,1099,1104]
T=[802,803,804,887,888,975,983,990,1000,1018,1023,1067,1068,1084];
if 'all'in args:T=T+[i for i in range(701,1277)if not i in T]
def get(t,i):
 if i not in t:t[i]=BVHTree.FromObject(O[i],dg)
 return t[i]
d={};samples={}
for idx,f in enumerate(T):
 s.frame_set(f);trees={};n=[len(get(trees,i).overlap(get(trees,j)))for i,j in [(0,2),(0,3),(1,2),(1,3),(0,1)]]
 if sum(n)>0 or f%20==0:print(f,n,flush=True)
 d[f]=n
 if 940<=f<=1056:
  samples[f]=[sum(len(get(trees,i).overlap(get(trees,j)))for j in [4,5,6])for i in range(2)]
 if 940<=f<=1056 and (f%3==0 or f in (1000,945,1034)):
  for i,h in enumerate('LR'):
   H=P(O[i])[::7];M=np.array(B['Wrist.'+h].matrix);Q=(H-M[:3,3]*1000)@M[:3,:3]
   T1=[get(trees,k)for k in [4,5,6]]
   a=np.min(np.array([[t.find_nearest(v)[3]*1000 for v in (H*.001).tolist()]for t in T1]),0)
   region=[(Q[:,1]>6)&(Q[:,1]<34),(Q[:,1]>34)&(Q[:,1]<78)&(Q[:,2]>-26),(Q[:,1]>102)&(Q[:,2]>-25),(Q[:,1]>32)&(Q[:,2]<-25)]
   d[f].append([[float(a[b].min()),float(np.percentile(a[b],10)),float(np.median(a[b]))]for b in region])
   print(f,h,'gaps',np.round(d[f][-1],1)[:,0].tolist(),flush=True)
(root/(tag+'_contact.json')).write_text(json.dumps(samples))
(root/(tag+'.json')).write_text(json.dumps(d))

