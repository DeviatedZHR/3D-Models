from pathlib import Path
import sys,numpy as np,json,hashlib,bpy
from mathutils import Vector
R=Path(__file__).resolve().parents[1];T=R/'Temp'
sys.path.insert(0,str(R/'Tools'))
from base541 import load541,out,b16,C
import hood541
sha=hashlib.sha256(out.read_bytes()).hexdigest()
print(sha,flush=True)
expected=np.load(T/'hoodr6.npz')['0937']+np.load(R/'Tools/fitNeck.npz')['delta']
obs=['0972','Facing','0940','Dress','0943']
report=dict(sha=sha,objects=['0937 self',*obs,'0943 distinct contact (>0.0005 mm closest seam vertex pair)','0943 self'],frames={})
vByTag={}
anchors={'0937':[559,447,441,437,450,578,575,576,579,580,582,583],'0940':[15,985]}
old=next((T/'rev5').glob('*.blend'))
prev=hashlib.sha256(old.read_bytes()).hexdigest();assert prev.startswith('9dea762c')
hood={'hash':sha,'reference':prev,'anchors':anchors,'scope':'172 integer frames. Unsigned closest 3-D distance in mm to Dress from twelve 0937 hood vertices and two 0940 rear-neck corners. Seam gap = maximum of corresponding sewn corner distances. Existing 0943 overlap excluded from new ten-face audit. Shared vertex contacts <=0.0005 mm excluded only for 0943 to sewn sides.','checks':['0937 self','0937 body','0937 Dress','0940 self','0940 body','0940 Dress','0943 self','0943 body','0943 Dress','0937 to 0940','0943 new to 0940','0943 new to 0937'],'data':{},'frames':{},'seam_mm':[]}
for tag in ('B1','A1','9dea762c'):
 s,o=load541('A1' if tag=='A1' else 'B1',old if tag=='9dea762c' else out)
 values=np.zeros_like(expected);fr=report['frames'][tag]={} if tag!='9dea762c' else {}
 dst={k:np.zeros((172,len(idx)))for k,idx in anchors.items()}
 for j in dict.fromkeys([171,37,130,16,145,150,160,*range(172)]):
  s.frame_set(j);dg=C.evaluated_depsgraph_get()
  verts={};fs={};tr={}
  for k in (['0937','0940','Dress'] if tag=='9dea762c' else ['0937',*obs]):
   verts[k],fs[k]=b16.geom(o[k],dg)
   if tag!='9dea762c' or k=='Dress':tr[k]=b16.tree(verts[k],fs[k])
  v,f=verts['0937'],fs['0937'];values[j]=v
  if tag!='A1':
   for k,ii in anchors.items():dst[k][j]=[tr['Dress'].find_nearest(Vector(vv))[3] for vv in verts[k][ii]]
  if tag=='9dea762c':continue
  def pairs(k,l,new=False):
   x=np.asarray(b16.hits(tr[k],tr[l]),int).reshape(-1,2)
   if new:x=x[x[:,0]>=199]
   D=np.linalg.norm(verts[k][fs[k][x[:,0]]][:,:,None]-verts[l][fs[l][x[:,1]]][:,None,:],axis=3)
   return len(x),int(np.sum(D.min((1,2))>.0005))
  checks=[len(b16.selfcheck(tr['0937'],f)),*[len(b16.hits(tr['0937'],tr[k]))for k in obs[:-1]],*pairs('0937','0943'),len(b16.selfcheck(tr['0943'],fs['0943']))]
  fr[j]=checks
  if tag=='B1':
   c=[]
   for k in ('0937','0940','0943'):
    c.extend([len(b16.selfcheck(tr[k],fs[k])),*[len(b16.hits(tr[k],tr[l]))for l in ('0972','Dress')]])
   c.extend([checks[3],pairs('0943','0940',True)[1],pairs('0943','0937',True)[1]])
   u=verts['0943'];assert len(u)==216 and len(fs['0943'])==209
   seam=np.vstack([u[[33,208,209,210,211,212,63]]-verts['0940'][[15,*hood541.B,985]],u[[32,213,214,215,62]]-v[[559,*hood541.U,450]]])
   hood['frames'][j]={'intersection_counts':c,'seam_mm':float(np.linalg.norm(seam,axis=1).max())}
  if j in [171,37,130,160,150]:print('sample',tag,j,checks,flush=True)
 if tag!='A1':
  vals={}
  for k,z in dst.items():
   vals[k]={'F171':z[171].tolist(),'F037':z[37].tolist(),'F171_median':float(np.median(z[171])),'F037_median':float(np.median(z[37])),'all_median':float(np.median(z)),'all_range':[float(z.min()),float(z.max())]}
  hood['data'][tag]=vals
  print('dist',tag,vals,flush=True)
 if tag=='9dea762c':
  del report['frames'][tag];continue
 np.save(T/f'rollFinal{tag}.npy',values)
 vByTag[tag]=values
 report[tag]={'intersection_counts':np.sum(np.asarray(list(fr.values())),axis=0).tolist()}
 if tag=='B1':
  report[tag]['max_prediction_error_mm']=float(np.abs(expected-values).max())
  hood['seam_mm']=max(row['seam_mm']for row in hood['frames'].values())
  hood['total']=np.sum([row['intersection_counts']for row in hood['frames'].values()],0).tolist()
  print('hood',hood['total'],hood['seam_mm'],flush=True)
  (T/'hoodCurrent.json').write_text(json.dumps(hood,indent=1),'utf8')
 if tag=='A1':af=f.copy()
f=af
a=vByTag['A1'];b=vByTag['B1']
e=np.unique(np.sort(np.vstack([f[:,[j,(j+1)%3]] for j in range(3)]),axis=1),axis=0)
moved=np.linalg.norm(a-np.load(T/'rollPred.npy'),axis=-1).max(0)>.002
e=e[moved[e].any(1)]
keep=np.ones(len(e),bool)
for v in (a,b):keep&=np.linalg.norm(v[171,e[:,0]]-v[171,e[:,1]],axis=1)>1.
e=e[keep]
report['comparison_scope']='Same anterior edges changed by original profile before dynamic guard; the full 87-edge guard has its own table.'
report['edges']=len(e)
report['changed']=int(moved.sum())
report['scope']='Saved project. 0937 lapel. Edges incident to vertices moved >0.002mm by original front profile, both neutral lengths >1mm. Denominator per version F171. A1 F171 triangles. Intersection counts for 172 integer frames; 0943 includes construction overlap.'
for tag,p in vByTag.items():
 l=np.linalg.norm(p[:,e[:,0]]-p[:,e[:,1]],axis=2);r=l/l[171]
 report[tag].update(all_peak=float(r.max()),F037_peak=float(r[37].max()),F037_p95=float(np.percentile(r[37],95)),F037_p50=float(np.percentile(r[37],50)))
 print(tag,report[tag],flush=True)
assert hashlib.sha256(out.read_bytes()).hexdigest()==report['sha']
(R/'Audit/collarAnim.json').write_text(json.dumps(report,indent=1),'utf8')
(R/'Audit/hood.json').write_text(json.dumps(hood,indent=1),'utf8')

