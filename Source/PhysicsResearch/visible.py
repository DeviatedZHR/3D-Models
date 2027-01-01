"""Orthographic first-hit side-view diagnostic. Run separately from the solver.

Reconstruct the V48 website team's seam/side.py measurement at the same sampling
pitch and window from immutable V49 meshes. No lights, materials or texture alpha.
python -B -X utf8 PhysicsResearch/visible.py [--e0]
NPZ rows increase with Z, columns increase with Y. Cells encode object IDs.
"""
import os,sys,time,json,csv,argparse
from pathlib import Path
sys.dont_write_bytecode=True
import risk
import numpy as np
from scipy.ndimage import label
from numba import njit
from reader import gl

HERE=risk.HERE
RELIEF = os.environ.get('E2_VARIANT','')=='relief'
OUT = HERE/'relief' if RELIEF else HERE
DATA = HERE/'relief' if RELIEF else HERE/'results'

OBS={'legacy':[748,749,750],'happy':[92]}
N=560

@njit(cache=True)
def raster(v,tri,tag):
    out=np.zeros((N,N),np.int16)
    zbuf=np.full((N,N),-1e7)
    for j in range(len(tri)):
        a,b,c=tri[j]
        x0,y0,z0=v[a]
        x1,y1,z1=v[b]
        x2,y2,z2=v[c]
        xmin=max(0,int(min(x0,x1,x2)))
        xmax=min(N-1,int(max(x0,x1,x2)))
        ymin=max(0,int(min(y0,y1,y2)))
        ymax=min(N-1,int(max(y0,y1,y2)))
        if xmax<xmin or ymax<ymin:continue
        dx,dy=x1-x0,y1-y0
        ex,ey=x2-x0,y2-y0
        det=dx*ey-dy*ex
        if abs(det)<1e-7:continue
        for y in range(ymin,ymax+1):
            for x in range(xmin,xmax+1):
                u=((x-x0)*ey-(y-y0)*ex)/det
                w=((y-y0)*dx-(x-x0)*dy)/det
                if u<0 or w<0 or u+w>1:continue
                depth=z0+u*(z1-z0)+w*(z2-z0)
                if depth>zbuf[y,x]:
                    zbuf[y,x]=depth
                    out[y,x]=tag[j]
    return out

def mesh(scene):
    z,q,_,_=scene
    g=gl.I.astype(np.int32)
    ids=z['obj'][g[:,0]]
    keep=~np.isin(ids,[559,844,848,849,850])
    body=q[3][(q[4][q[3][:,0]]!=16)]+len(z['p'])
    tri=np.vstack([body,g[keep]]).astype(np.int32)
    tags=np.r_[np.full(len(body),972,dtype=np.int16),ids[keep]].astype(np.int16)
    return tri,tags

def draw(v,geom,center):
    uv=v[:,[1,2,0]].copy(order='C')
    uv[:,:2]=(uv[:,:2]-center)*2+N//2
    return raster(uv,*geom)

def hist(x):
    u,c=np.unique(x,return_counts=True)
    return {str(int(i)):int(j) for i,j in zip(u,c)}

def bbox(zone,center):
    y,x=np.where(zone)
    if len(y)==0:return None
    return [float((x.min()-N//2)/2+center[0]),float((x.max()-N//2)/2+center[0]),
            float((y.min()-N//2)/2+center[1]),float((y.max()-N//2)/2+center[1])]

def one(scene,geom,clip,ts,e0only,fields,records,meta):
    xy0=np.array([-20.,1320.])
    frame=risk.decode(scene,clip)
    z=scene[0]
    suffix='overlay' if clip=='legacy' else 'collision'
    frames=(risk.MOTION/(clip+'.bin')).stat().st_size//4368
    block,_=risk.a.decode(risk.CACHE/'SolverOutput'/f'{clip}-{suffix}.gz',z['obj'],frames)
    if not e0only:
        source=DATA/(clip+'.npz')
        risk.fingerprint(source)
        with np.load(source,allow_pickle=False) as f:
            delta={k:f[k] for k in f.files if k=='frames' or k.startswith(('E1_','E2_'))}
    for t in ts:
        i=t-(701 if clip=='legacy' else 1)
        v=frame(i)
        base=v.copy()
        for jj,dx in block.get(i,[]):
            if len(jj) and z['obj'][jj[0]]==938:
                base[jj]-=dx*.01
        center=xy0 if clip=='legacy' else np.rint(v[gl.sel(943)][:,[1,2]].mean(0)*2)/2
        e0=draw(v,geom,center)
        off=draw(base,geom,center)
        lbl,count=label(e0==972)
        comps=np.argsort(np.bincount(lbl.ravel())[1:])[::-1]+1
        # Identify a fixed baseline component before loading any modified positions.
        # The historical window uses the website's largest component. For the new
        # action avoid equating a visible shoulder with a seam opening: only select
        # a component that responds to the left sleeve diagnostic.
        assert count>0
        j=comps[0] if clip=='legacy' else next(j for j in comps if np.any((lbl==j)&(off==938)))
        zone=lbl==j
        sensitive=zone&(off==938)
        assert sensitive.any()
        name=f'{clip}_{t}'
        fields[name+'_E0_zone']=zone
        fields[name+'_sensitive']=sensitive
        meta[name]={'center_YZ_mm':center.tolist(),'bbox_Ymin_Ymax_Zmin_Zmax_mm':bbox(zone,center),
                    'full_window_E0_skin':int((e0==972).sum()),
                    'largest_E0_component':int((lbl==comps[0]).sum()),
                    'largest_component_offIDs':hist(off[lbl==comps[0]]),
                    'chosen_component_rank':int(np.flatnonzero(comps==j)[0])+1,
                    'stages':{}}
        states={'E0':e0,'off938':off}
        if not e0only:
            ix,=np.flatnonzero(delta['frames']==t)
            for stage in ('E1','E2'):
                y=v.copy()
                for k in (938,939):
                    d=delta[f'{stage}_{k}'][ix]
                    assert d.dtype==np.int16 and d.shape==y[gl.sel(k)].shape
                    y[gl.sel(k)]+=d*.01
                states[stage]=draw(y,geom,center)
        for stage,out in states.items():
            fields[name+'_'+stage]=out
            # Counts track 0972 on the same sight lines. A mask that vanishes
            # cannot hide newly exposed 0972 pixels outside that original mask.
            left=zone&(out==972)
            new=(e0!=972)&(out==972)
            lost=(e0==972)&(out!=972)&~zone
            comps2,n2=label(left)
            res=dict(clip=clip,timeline=t,stage=stage,
                     zone_n=int(zone.sum()),skin_n=int(left.sum()),
                     skin_mm2=round(float(left.sum())*.25,2),
                     residual_component_max_n=int(np.bincount(comps2.ravel())[1:].max(initial=0)),
                     occluded_pct=round(100.*(1.-left.sum()/zone.sum()),4),
                     occluded_938_n=int((zone&(out==938)).sum()),
                     sensitive_n=int(sensitive.sum()),sensitive_skin_n=int((sensitive&left).sum()),
                     full_window_new_skin_n=int(new.sum()),full_window_new_skin_mm2=float(new.sum())*.25,
                     full_window_other_skin_lost_n=int(lost.sum()),
                     full_window_skin_n=int((out==972).sum()))
            records.append(res)
            meta[name]['stages'][stage]={'zone_first_hit':hist(out[zone]),
                'sensitive_first_hit':hist(out[sensitive]),'new_skin_replaces':hist(e0[new]),
                'bbox_remaining_skin_mm':bbox(left,center)}
            print(clip,t,stage,'skin',res['skin_n'],'/',res['zone_n'],'sensitive',
                  res['sensitive_skin_n'],'/',res['sensitive_n'],'new',res['full_window_new_skin_n'])
        if clip=='legacy' and t==749:
            assert round(100.*sensitive.sum()/zone.sum())==98

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--e0',action='store_true')
    e0only=ap.parse_args().e0
    start=time.perf_counter()
    for file in (Path(__file__).resolve(),HERE/'reader.py',HERE/'risk.py',risk.V49/'Physics/engine/skin.py'):
        risk.fingerprint(file)
    scene=risk.load_scene()
    geom=mesh(scene)
    fields={};records=[];meta={}
    for clip,ts in OBS.items():one(scene,geom,clip,ts,e0only,fields,records,meta)
    prev=HERE/'visible_e0.npz'
    check=False
    if not e0only and prev.exists():
        with np.load(prev,allow_pickle=False) as f:
            for k in f.files:
                if not np.array_equal(f[k],fields[k]): raise RuntimeError(f'E0 changed {k}')
        check=True
    prefix='visible_e0' if e0only else 'visible'
    np.savez_compressed(OUT/(prefix+'.npz'),**fields)
    with (OUT/(prefix+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(records[0]))
        writer.writeheader();writer.writerows(records)
    notes=[
        '复核网页组 seam/side.py 的 90° 正交双面首物件定义。+X 方向看向原点，横轴 Y、竖轴 Z，步距 0.5 mm，560×560。以 V49 冻结缓存重建，不使用贴图、透明度或光照。',
        '历史观察窗中心 YZ=(-20,1320) mm。happy 单独以 0943 顶点平均 YZ 四舍五入至 0.5 mm 定位，不能同历史做面积横比。',
        'zone 为历史 E0 首物件 0972 的最大四连通区域。happy 选撤销左袖接触修正后有变化的最大 E0 露肤连通区域。只在同帧跨分支保持同一靶区。区域可能包含设计露肩。',
        'off938 只撤销历史 0938 叠加层或普通 0938 接触层，保留原动捕、其他物件和基础姿态。sensitive 是 zone 中此前由 0938 遮挡的点。它可定位对袖筒修正敏感的范围，不能单独判定误露。',
        'skin_n 是原靶区中仍首见身体的采样点，full_window_new_skin_n 为整窗 E0 未见而当前首见身体的点，独立保留，不用净值抵消。mm² 为正交投影面积估算。',
        '需与相同侧向着装实渲核对，着色、材质剔除、相机透视及灯光都可能改变观感。这项检查不能替代设计边界确认与 V50 验收。']
    detail=dict(method=notes,seed_verified=check,sha256=risk.SOURCES,observations=meta,
                seconds=round(time.perf_counter()-start,4))
    (OUT/(prefix+'.json')).write_text(json.dumps(detail,ensure_ascii=False,indent=1),'utf8')
