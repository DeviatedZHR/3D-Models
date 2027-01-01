"""Continuous body validation: adjacency exclusions, joint categories, topology and strain."""
from motion import *
from geometry import cloth
from details import shape as measure_shape
from collections import Counter
def old_shell():
    p,i,w,t,z=read_surface(Q/'Body/support.npz','body')
    return p,i,w,t,np.array([0,2,4,5,3,10,11],'i')[z]
def ring_areas(v,J):
    a=v[J]
    b=a-a.mean(1,keepdims=True)
    return np.linalg.norm(np.cross(b,np.roll(b,1,axis=1)).sum(1),axis=1)*.5
def stats_q(s):
    p,i,w,t,z=s
    a,b,c=p[t].transpose(1,0,2);n=np.cross(b-a,c-a)
    area=np.linalg.norm(n,axis=1)
    assert area.min()>0
    n0=np.c_[n/area[:,None],area]
    e=t[:,[(0,1),(1,2),(2,0)]].reshape(-1,2)
    u=np.unique(np.sort(e,axis=1),axis=0)
    L=np.linalg.norm(p[u[:,0]]-p[u[:,1]],axis=1);keep=L>=1.
    edges={};hinges=[]
    for j,(x,y)in enumerate(e):
        if (y,x) in edges:
            k=edges[y,x]
            if np.dot(n0[k,:3],n0[j//3,:3])>np.cos(np.pi/12):hinges.append((k,j//3))
        edges[x,y]=j//3
    return t,n0,np.array(hinges,'i').reshape(-1,2),u[keep],L[keep]
zones=['shoulder','forearm','hip','elbow','knee','hand_leg','hand_other','leg_pair','other','body_shorts','hand_shorts','shorts']
def group(i,j):
    if j==16:return 'shorts' if i==16 else 'hand_shorts' if i in [8,9] else 'body_shorts'
    if i in [8,9] and j>=10:return 'hand_leg'
    if i in [8,9] or j in [8,9]:return 'hand_other'
    if i in [1,2] and j in [4,5]:return 'shoulder'
    if i in [1,2] and j in [6,7]:return 'forearm'
    if (i in [2,3] and j in [10,11])or i==j==3:return 'hip'
    if (i,j) in [(4,6),(5,7)]:return 'elbow'
    if (i,j) in [(10,12),(11,13)]:return 'knee'
    if i>=10 and i%2!=j%2:return 'leg_pair'
    return 'other'
SCORES=['thin','flat','back','fold90','fold150','areaRatio','minAreaRatio','maxAreaRatio','litres','edgeMin','edgeMax','e150','e200','e50','e10']
def grouped(stats):
    out=np.zeros((len(stats),len(zones),3))
    for i,j in zip(*np.where(stats[:,:,:,0].sum(0)>0)):
        k=zones.index(group(i,j))
        out[:,k,:2]+=stats[:,i,j,:2]
        out[:,k,2]=np.maximum(out[:,k,2],stats[:,i,j,2])
    assert np.allclose(stats[:,:,:,:2].sum((1,2)),out[:,:,:2].sum(1))
    return out
def model_check(q,files):
    base=files['body'];p,i,w,t,z=base
    audit={}
    for k,s in files.items():
        d=dict(np.load(Q/'Anatomy'/(k+'.npz')))
        Qf=d['quad'];T=d['tri'];v=s[0]
        qa=topo(s)
        qa['nquads']=len(Qf);qa['ntris']=len(T)
        qa['quad_ratio']=len(Qf)/(len(Qf)+len(T))
        if 'old_index'in d:
            # Use the character's own hand index solely to verify correspondence, never as an index into a pose cache.
            ids=d['old_index']
            m=ids>=0
            mesh=model.load()
            sel=ids[m]
            err=np.linalg.norm(mesh['p'][sel]-s[0][m],axis=1)
            oldW=np.zeros((len(sel),156));newW=np.zeros_like(oldW)
            np.add.at(oldW,(np.arange(len(sel))[:,None],mesh['ids'][sel]),mesh['w'][sel])
            np.add.at(newW,(np.arange(len(sel))[:,None],s[1][m]),s[2][m])
            qa['mappedHands']=dict(n=len(sel),peak_pos_mm=float(err.max()),peak_weight=float(abs(oldW-newW).max()))
        audit[k]=qa
    slots=np.zeros((len(p),156))
    np.add.at(slots,(np.arange(len(p))[:,None],i),w)
    slopes={}
    for name,b,rad in [('clavicle',36,82),('shoulder',37,60),('elbow',39,56),('wrist',41,40),
                       ('waist',2,126),('hip',101,104),('knee',103,73),('ankle',105,50)]:
        for side,bone in [('L',b),('R',b+27 if b<100 else b+8)]if b>2 else [('',b)]:
            keep=np.linalg.norm(p-pivot[bone]*1000,axis=1)<rad
            val=slots[keep]
            assert len(val)>0
            mu=val.mean(0);a=(val>.01).sum(1)
            slopes[name+side]=dict(radius_mm=rad,n=len(val),mixed=int((a>=2).sum()),three=int((a>=3).sum()),top={int(j):round(float(mu[j]),6)for j in np.argsort(-mu)[:5]if mu[j]>1e-6})
    audit['joints']=slopes
    return audit
class RigAudit:
    def __init__(self,kind):
        self.kind=kind
        self.root=Q/'Anatomy'
        if kind=='Old':
            self.q=old_shell();self.files={'shell':self.q}
            self.ranges={'shell':slice(0,len(self.q[0]))}
            self.rings={}
        else:
            self.q,self.files,self.ranges=surfaces(self.root)
            self.rings=dict(np.load(self.root/'rings.npz'))
        self.tree=prepare(self.q)
        self.rest=intersect(self.q[0],*self.tree)
        self.shapes={k:stats_q(v)for k,v in self.files.items()}
        self.selected={}
        for ring,bone in [('arm0',39),('arm1',66),('leg0',103),('leg1',111)]:
            if ring not in self.rings:continue
            a=self.rings[ring]
            p=self.q[0]
            j=np.argmin(np.linalg.norm(p[a].mean(1)-pivot[bone]*1000,axis=1))
            J=a[max(0,j-1):j+2]
            self.selected[ring]=J,ring_areas(p,J)
        self.fingers=np.where(np.isin(self.q[4],[8,9]))[0]
    def calc(self,clip,out,workers=6):
        start=time.perf_counter()
        path,anim=read_anim(clip)
        mats=matrices(anim)
        d=deltas(self.root,clip,self.ranges,len(mats))if self.kind=='Auto'else {}
        q=self.q
        files={'motion':path}
        if self.kind=='Old':
            files['shell']=Q/'Body/support.npz'
        else:
            files.update({k:self.root/(k+'.npz')for k in ['body','shorts','rings']})
            if d:files['delta']=self.root/'Delta'/(clip+'.npz')
        inputs={k:sha(p)for k,p in files.items()}
        def frame(i):
            m=mats[i]
            v=skin(q[0],q[1],q[2],m)
            x=shape(v.copy(),d,i)
            u=np.linalg.norm(x-v,axis=1)
            row={}
            for k,s in self.files.items():
                sub=x[self.ranges[k]];t,n,adj,e,L=self.shapes[k]
                stats=cloth(sub,t,m,s[1],s[2],n,adj)+measure_shape(sub,t,n,e,L)
                row.update({k+'_'+j:w for j,w in zip(SCORES,stats)})
                row[k+'_peakDelta']=u[self.ranges[k]].max()
                if k=='body':
                    row['hand_peakDelta']=u[self.fingers].max()
                    for side,h,foot in [('L',101,14),('R',109,15)]:
                        row[side+'_ankle_floor']=sub[q[4][:len(sub)]==foot,2].min()
                        row[side+'_knee']=np.degrees(np.arccos(np.clip(np.dot(anim[i,h+2,4:]-anim[i,h,4:],anim[i,h+4,4:]-anim[i,h+2,4:])/
                            np.linalg.norm(anim[i,h+2,4:]-anim[i,h,4:])/np.linalg.norm(anim[i,h+4,4:]-anim[i,h+2,4:]),-1,1)))
                    for k,(J,r0) in self.selected.items():
                        v=ring_areas(sub,J)/r0
                        row[k+'_cross']=v.min()
            return row,intersect(x,*self.tree)
        with ThreadPoolExecutor(workers) as pool:
            result=[frame(0),*pool.map(frame,range(1,len(mats)))]
        groups=np.array([x[1]for x in result]);totals=grouped(groups)
        assert inputs=={k:sha(p)for k,p in files.items()},'changed asset'
        out.mkdir(exist_ok=True,parents=True)
        dest=out/(clip+'.npz')
        np.savez_compressed(dest,source=json.dumps(inputs),regions=reg,zones=zones,groups=groups,
            totals=totals,rest=self.rest,**{k:np.asarray([r[0][k]for r in result])for k in result[0][0]})
        print(self.kind,clip,len(anim),round(time.perf_counter()-start,1),int((groups[:,1:16,1:16,0].sum((1,2))>0).sum()),
              'regions',(totals[:,:,0]>0).sum(0).tolist(),'peak',totals[:,:,1].max(0).round(1).tolist(),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('kind',choices=['Old','LBS','Auto'])
    ap.add_argument('clips',nargs='+')
    ap.add_argument('--out',type=Path,default=P/'Results')
    ap.add_argument('--workers',type=int,default=6)
    args=ap.parse_args()
    rig=RigAudit(args.kind)
    out=args.out/args.kind;out.mkdir(exist_ok=True,parents=True)
    if args.kind=='Auto':
        report=model_check(rig.q,rig.files)
        (out/'topology.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    for s in args.clips:
        for key,c in clips().items():
            if s==key or s=='main' and key not in ['legacy','reach','squat','twist','pivot'] or s=='stress' and key in ['reach','twist','squat']:
                rig.calc(key,out,args.workers)

