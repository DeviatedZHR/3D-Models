from pathlib import Path
sysargs=__import__('sys').argv
karg=sysargs.index('--')+1
result_name=sysargs[karg];sysargs[karg]=result_name.split('-')[0]
exec((Path(__file__).parent/'base.py').read_text('utf8'));exec(tool('mesh'))
def world(o):
 m=evaluate(o);v=m.data;w=np.asarray(m.matrix_world)
 p=np.empty((len(v.vertices),3),'f');v.vertices.foreach_get('co',p.ravel())
 t=np.empty((len(v.loop_triangles),3),'i');v.loop_triangles.foreach_get('vertices',t.ravel())
 return p@w[:3,:3].T+w[:3,3],t
sample(int(globals().get('start_support',540)))
chair=[]
for o in bpy.data.collections['P1 · 道具 / 矮凳'].objects if mode=='read' and 'P1 · 道具 / 矮凳' in bpy.data.collections else ():
 if o.type=='MESH':
  v,t=world(o);chair.append((v,t))
vv=[];tt=[]
for v,t in chair:tt.extend(t+len(vv));vv.extend(v)
support=bvh(np.asarray(vv),np.asarray(tt)) if vv else None
def intersect(n,m):
 pairs=trees[n].overlap(trees[m])
 return len(pairs)
keys=['0940','Dress','Trim','0972','0938','0939','0943','0937','Cascade','Turn','Middle','0953']+['%04d'%k for k in range(612,823,23) if any(o.name.startswith('K2 / %04d'%k) for o in s.objects)]+['0729','0752','0775','0798','0821','0941','0942','0935','0936','0962','0964']
keys=list(dict.fromkeys(keys)) if 'wave' not in result_name else keys[:8]
fs=range(540,864,max(1,detail)) if len(args)<4 else [int(a)for a in args[3:]]
report=[]
for f in fs:
 sample(f)
 vs={};ts={};trees={};stool={};gap={}
 for k in keys:
  p,t=world(get(k));vs[k]=p;ts[k]=t
  if k in ['Dress','0940','0938','0939','0943','0972','0937'] or p[:,2].min()<.516:
   a=trees[k]=bvh(p,t)
   if support and p[:,2].min()<.516:
    overlap=support.overlap(a)
    if overlap:stool[k]=len(overlap)
  if k in ('Dress','0940','0972'):
   q=p[(abs(p[:,0])<.164)&(abs(p[:,1]-.354)<.093)]
   gap[k]=round(1000*float(q[:,2].min()-.51485),4) if len(q) else None
 interfaces={}
 for n,m in [('0938','0940'),('0939','0940'),('0940','Dress'),('0940','0972'),('Dress','0972'),('0938','0972'),('0939','0972'),('0938','0937'),('0939','0937')]:
  pairs=trees[n].overlap(trees[m])
  if pairs:
   z=vs[n][ts[n][[k for k,j in pairs]]].mean(1)[:,2]
   interfaces[n+'/'+m]=[len(pairs),round(float(min(z)),3),round(float(max(z)),3)]
 seam=[int((nearest(vs['0943'],trees[k])<.000001).sum())for k in ('0938','0939','0940')]
 def seamhits(n):
  pairs=trees[n].overlap(trees['0943'])
  if not pairs:return 0
  i,j=np.array(pairs).T;v=vs[n][ts[n][i]];w=vs['0943'][ts['0943'][j]]
  return int((np.linalg.norm(v[:,:,None]-w[:,None],axis=-1).min((1,2))>1e-6).sum())
 binding=[seamhits(k)for k in ('0938','0939','0940')]
 row=dict(f=f,stool=stool,interfaces=interfaces,gap=gap,anchors=seam,tab=binding)
 report.append(row)
 if stool or interfaces or f%24==0:print(row,flush=True)
(base/'Audit'/('contact-'+result_name+'.json')).write_text(json.dumps(dict(keys=keys,report=report),indent=1),'utf8')
