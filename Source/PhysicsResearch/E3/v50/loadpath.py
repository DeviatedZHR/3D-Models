"""Diagnostic decomposition with the final V50 poses. No model or weight edits."""
import probe as p
import numpy as np
import csv, time
def endpoint_values(k,ab,R,T,z):
    ids=p.gl.sel(k).start+ab
    x=p.gl.xyz[ids]
    w=np.zeros((2,len(T)))
    for i,h in enumerate(ids):np.add.at(w[i],p.gl.ids[h],p.gl.w[h])
    midpoint=x.mean(0)
    allbones=np.einsum('ijk,ik->ij',R,midpoint-p.gl.bind)+T
    rigid=1000*np.einsum('i,ijk,k->j',w.mean(0),R,x[1]-x[0])
    mixed=1000*((w[1]-w[0])@allbones)
    final=z[k][ab[1]]-z[k][ab[0]]
    residual=final-rigid-mixed
    direction=final/p.norm(final)
    terms=np.array([rigid,mixed,residual])@direction
    assert abs(sum(terms)-p.norm(final))<1e-6
    return dict(rest_mm=p.norm(x[1]-x[0])*1000,final_mm=p.norm(final),base_lbs_length_mm=p.norm(rigid+mixed),ratio=p.norm(final)/p.norm(x[1]-x[0])/1000,coefficient_l1=abs(w[1]-w[0]).sum(),mean_weight_proj_mm=terms[0],weight_gradient_proj_mm=terms[1],fit_and_contact_proj_mm=terms[2])
def exit_surface(point,b):
    # Independent scalar nearest-point witness. Prune by lower bounds against box.
    F=p.body['faces'];x=b[F]
    dist=np.maximum(0,np.maximum(x.min(1)-point,point-x.max(1)))
    best=1.e6
    for j in np.argsort(p.norm(dist)):
        if p.norm(dist[j])>best:break
        t=x[j];a,c,d=t
        u=c-a;v=d-a;n=np.cross(u,v)
        cand=[]
        if n@n>1e-15:
            on=point-n*((point-a)@n)/(n@n)
            uv=np.linalg.lstsq(np.column_stack((u,v)),on-a,rcond=None)[0]
            if min(uv)>=0 and sum(uv)<=1:cand.append(on)
        for i in range(3):
            h=t[i];e=t[(i+1)%3]-h
            cand.append(h+e*np.clip((point-h)@e/max(e@e,1e-16),0,1))
        for q in cand:
            if p.norm(q-point)<best:best=p.norm(q-point);pos=q;tr=j
    return dict(triangle=tr,body_vertices=p.ids(F[tr]),body_regions=p.ids(p.body['region'][F[tr]]),point_mm=p.ids(point),nearest_mm=p.ids(pos),toward_surface_mm=p.ids(pos-point),distance_mm=best)
def main():
    data=p.load(p.P/'data/summary.json');assert data['fingerprints']==p.fingerprints and data['probe_sha256']==p.sha(p.P/'probe.py')
    rows=[];witness=[]
    for c,i in p.clips.items():
        b,x,z=p.replay(c,i-1)
        anim=np.fromfile(p.V/p.catalog[c]['path'],'<f4').reshape(-1,156,7)
        R,T=(a[0] for a in p.gl.matrices(anim[[i-1]]))
        for k in (938,939,943):
            e,d,l=p.peak_edges(z,k)
            for side in ('L','R'):
                mask=(p.rest[k][e[:,0],0]>0)==(side=='L')
                if not np.any(mask):continue
                idx=np.where(mask)[0][np.argmax((l/d)[mask])]
                ab=e[idx];s=endpoint_values(k,ab,R,T,z)
                rows.append(dict(clip=c,index=i,side=side,piece=k,edge_glb=p.ids(ab),**s))
        for t in data['measurements']:
            if t['clip']!=c:continue
            h=int(t['strip_glb'].split()[0]);q=z[943][h];w=exit_surface(q,b)
            assert abs(w['distance_mm']-abs(t['clearance_min_mm']))<1.e-6
            witness.append(dict(clip=c,index=i,side=t['side'],strip_glb=t['strip_glb'],signed_mm=t['clearance_min_mm'],sign_scope=t['sign_scope'],**w))
    assert p.hashes()==p.fingerprints
    p.output=p.P/'witness'
    if p.output.exists():p.output=p.P/('recheck-witness-'+str(time.time_ns()))
    p.output.mkdir()
    p.writeout('edge_terms.csv',rows);p.writeout('nearest_body.csv',witness)
    p.tojson('repro.json',dict(loadpath_sha256=p.sha(p.Path(__file__)),probe_sha256=p.sha(p.P/'probe.py'),source=p.sha(p.P/'data/summary.json')))
if __name__=='__main__':main()
