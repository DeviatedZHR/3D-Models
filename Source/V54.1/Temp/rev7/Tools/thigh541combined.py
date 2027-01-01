from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from b16 import geom, selfcheck, tree, hits
from base541 import ROOT541,out,load541,src
R=ROOT541; T=R/'Temp'; A=R/'Audit'
ch=hashlib.sha256(out.read_bytes()).hexdigest()
print(ch,flush=True)
s,o=load541('B1',out)
skin=o['0972'].copy()
for m in list(skin.modifiers):
 if m.type=='MASK':skin.modifiers.remove(m)
s.collection.objects.link(skin)
p0=np.load(T/'yoke541opt6_dress.npz')
d0=p0['p'];f0=p0['f']
D=[];S=[];res=[];leg=[]
ob=o['0972']
assert ob.get('KS541Thigh')and not ob.data.has_custom_normals
control=np.load(T/'thigh541before.npz')
reference=np.load(T/'thigh541after.npz')
def capture(tag):
 b16.activate(s,171);dg=C.evaluated_depsgraph_get()
 p,f=geom(ob,dg);m=ob.evaluated_get(dg).data
 n=np.array([x.vector[:]for x in m.corner_normals])
 i=np.array([x.vertex_index for x in m.loops])
 assert np.array_equal(f,control['f'])and np.array_equal(i,control['i'])
 np.savez(T/'thigh541formal.npz',p=p,f=f,n=n,i=i)
 motion=np.linalg.norm(p-control['p'],axis=1);sel=motion>.0001
 dn=np.linalg.norm(n-reference['n'],axis=1)
 return dict(max_trial_normal_delta=float(dn.max()),max_trial_mm=float(np.max(np.abs(p-reference['p']))),moved_over_0001=int(sel.sum()),moved_max_mm=float(motion.max()),moved_median_mm=float(np.median(motion[sel])),xyz_min=p[sel].min(0).tolist(),xyz_max=p[sel].max(0).tolist())
import ring541
frames=np.load(T/'ring541timeline.npz')
orig=frames['ring'];old_hand=frames['p'];sf=frames['f']
formal=True
tag='formal' if formal else 'trial'
if not formal:ring541.apply(s,o)
assert o['0845'].get('KS541_Ring')
rows=[];new=[];bodyerr=[]
summary=capture('formal')
print('formal comparison',summary,flush=True)
for i in range(172):
 b16.activate(s,i);dg=C.evaluated_depsgraph_get()
 fv=[];ft=[]
 for k in ring541.ids:
  p,f=geom(o[k],dg);ft.append(f+sum(map(len,fv)));fv.append(p)
 p=np.vstack(fv);f=np.vstack(ft)
 if i==171:print('center',p.mean(0),np.max(np.abs((orig[171]-ring541.origin)@ring541.A+ring541.center-p)),flush=True)
 hv,hf=geom(o['0972'],dg)
 delta_body=float(np.max(np.abs(hv[frames['ids']]-old_hand[i])))
 assert delta_body<.0005,delta_body
 bodyerr.append(delta_body)
 bt=tree(hv,hf)
 old=hits(tree(orig[i],f),bt)
 after=hits(tree(p,f),bt)
 if i%30==0 or len(after):print('result',i,len(old),len(after),flush=True)
 rows.append([i,len(old),len(after)])
 new.append(p);ringfaces=f
 p,f=geom(o['Dress'],dg);q,t=geom(skin,dg)
 D.append(p);S.append(q)
 assert np.array_equal(f,f0)
 td=tree(p,f);row={'f':i,'self':len(selfcheck(td,f)),'body':len(hits(td,tree(q,t))),'max_delta_mm':float(np.max(abs(d0[i]-p)))}
 for key in ['0940','0937','Facing','0938','0939','0943']:
  row[key]=len(hits(td,tree(*geom(o[key],dg))))
 res.append(row)
 tb=tree(q,t);r=dict(f=i,self=len(selfcheck(tb,t)),Dress=row['body'],shorts=len(hits(tb,tree(*geom(o['0973'],dg)))),coat=len(hits(tb,tree(*geom(o['0940'],dg)))))
 ml=ob.evaluated_get(dg).data
 sn=np.empty((len(ml.loops),3),'f');ml.corner_normals.foreach_get('vector',sn.ravel())
 bad=np.flatnonzero(np.linalg.norm(sn,axis=1)<.99);r['non_unit']=len(bad);r['bad_corners']=bad[:10].tolist()
 leg.append(r)
 if sum(r[k]for k in ['self','Dress','shorts','coat','non_unit']):print('check',r,flush=True)
 if i%30==0 or i in [37,171]:print(row,flush=True)
assert ch==hashlib.sha256(out.read_bytes()).hexdigest()
np.savez(T/'yoke541formal_dress.npz',p=np.asarray(D,dtype='f'),f=f)
np.savez(T/'yoke541formal_body.npz',p=np.asarray(S,dtype='f'),f=t)
(A/'yoke541formal.json').write_text(json.dumps(dict(sha256=ch,samples=172,rows=res),indent=1))

(T/'thigh541formal.json').write_text(json.dumps(dict(sha256=ch,frame171=summary,allframes=leg),indent=1))

stamp=hashlib.sha256(out.read_bytes()).hexdigest()
np.savez(T/f'ring541{tag}.npz',sha=stamp,p=np.array(new),f=ringfaces,rows=np.array(sorted(rows)),max_hand_drift_mm=max(bodyerr))

