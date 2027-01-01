"""Check actual frozen Game_0943, without sleeve quantization. Run once, independent of candidate."""
from quality import self_intersections
from experiment import *
from surface import ray_hits,query
dirs=((.37,-.83,.17),(.96,.34,-.16),(-.77,.52,.37),(-.49,-.41,-.89),(.36,.79,.85))
def main():
    rows=[];nodes=[];mesh={k:Mesh(k) for k in parts}
    for c,(a,b) in [('bind',(0,0)),*spans.items()]:
        indices=np.arange(a,b+1)
        xyz=reader.read(c,indices,keys=(943,0)) if c!='bind' else {k:reader.rest(k)[None] for k in [0,943]}
        for t,f in enumerate(indices):
            S=scene((0,),{0:xyz[0][t]*1e3})
            n,l=self_intersections(*S)
            for k,m in mesh.items():
                u=xyz[943][t,m.dest]*1e3
                d=-query(u,*S,150.,True)[:,0]
                j=d.argmax()
                votes=sum(int(ray_hits(*S,0,tuple(u[j]),r,False))%2 for r in dirs)
                info=dict(clip=c,frame=f,side=k)
                rows.append(dict(**info,body_self_pairs=n,body_self_mm=l,anchors_inside=int((d>0).sum()),pin_peak_depth_mm=max(0.,d[j]),min_depth_if_gap_1mm=max(0.,d[j]-1.),glb943=m.dest[j],sleeve_glb=m.ix[m.pin[j]],votes=votes))
                for i,v in enumerate(d):nodes.append(dict(**info,glb943=m.dest[i],sleeve_glb=m.ix[m.pin[i]],inward_mm=v))
    csvout(P/'anchors.csv',rows);csvout(P/'anchor_nodes.csv',nodes)
    print(rows[:2]);r=rows[2:]
    print('F749',[z for z in r if z['frame']==749])
    for rs in [r,[z for z in r if not z['body_self_pairs']]]:
        for lim in [-1,0,1,2,3]:
            bad=[z for z in rs if z['pin_peak_depth_mm']>lim]
            print('threshold',lim,len(bad),len(set((z['clip'],z['frame']) for z in bad)),sum(z['votes']!=5 for z in bad))
        print(max(rs,key=lambda z:z['pin_peak_depth_mm']))
if __name__=='__main__':main()
