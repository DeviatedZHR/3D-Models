from sections import *
def process(key,c,z,q,ranges,config,folder,workers=6,frames=None,fast=False,baseline=False,old=False):
    started=time.perf_counter()
    packs=site/'v47' if old else OUT
    anim,parts,tracks,source,fit_info=load48(z,c,packs)
    n=len(anim);m=matrices(anim)
    origin,cam=cameras(anim)
    root=Q/('Baseline/Anatomy' if old else 'Anatomy')
    D={} if baseline else deltas(root,key,ranges,n)
    if not D and not baseline and 'Trial' not in str(folder):raise FileNotFoundError('new body cache required '+key)
    paths=[root/'body.npz',root/'shorts.npz']
    if D:paths.append(root/'Delta'/(key+'.npz'))
    for path in paths:source[path.name]=sha(path)
    pack,view,cut,materials,self_t=config
    classes,objects=sections(z,pack)
    first=len(z['p'])
    def one(i):
        M=m[i]
        p=fit(z['p'],parts,i)
        v=skin(p,z['ids'],z['w'],M)
        base=v.copy()
        model.apply(v,tracks.get(i,[]))
        b=shape(skin(q[0],q[1],q[2],M),D,i)
        x=np.vstack((v,b))
        ro=raster(x,*view,origin[i],cam[i],W,H,step,cut)
        disp=np.linalg.norm(v-base,axis=1)
        row={'peakDelta':disp.max(),'peakObj':z['obj'][disp.argmax()]}
        for label,(t,norm,adj,e,L)in materials.items():
            scores=cloth(v,t,M,z['ids'],z['w'],norm,adj)+rig.measure_shape(v,t,norm,e,L)
            row.update({label+'_'+a:b for a,b in zip(rig.SCORES,scores)})
        if fast:return row,ro,None,None
        for k,vals in zip((940,944,946),collisions(x,*self_t)):
            row['self'+str(k)+'_pairs']=int(vals[0])
            row['self'+str(k)+'_mm']=vals[1]
        geo,vis=eval_sections(x,*pack,classes,objects)
        assert np.max(np.abs(geo[5,:2]-geo[len(grp):len(grp)+3,:2].sum(0)))<.0001
        assert np.max(np.abs(vis[5,:,0]-vis[len(grp):len(grp)+3,:,0].sum(0)))<.0001
        return row,ro,geo,vis
    fr=np.arange(n) if not frames else np.asarray(frames)-1
    assert min(fr)>=0 and max(fr)<n
    with ThreadPoolExecutor(workers) as pool:
        rows=[one(fr[0]),*pool.map(one,fr[1:])]
    for p in paths:assert sha(p)==source[p.name],'Body input changed'
    if key!='legacy':
        packpath=packs
        for layer in ('pose','collision'):
            p=packpath/(key+'-'+layer+'.gz')
            assert sha(p)==source[p.name],'Garment input changed'
    dest=folder/('Fast'if fast else 'Layers')
    dest.mkdir(exist_ok=True,parents=True)
    columns={k:np.array([r[0][k] for r in rows])for k in rows[0][0]}
    proj=np.array([r[1] for r in rows])
    data={'source':json.dumps(source),'frames':fr+1,'projections':proj,'angles':angles,'viewlabels':view_labels,
          'groups':grp+list(extra),'mode':('LBS' if baseline else 'auto'),'cloth':len(tracks)}
    description=[]
    if not fast:
        geo=np.array([r[2]for r in rows]);vis=np.array([r[3]for r in rows])
        data.update(geometry=geo,visibility=vis)
        description=[int((geo[:,:8,0].sum(1)>0).sum()),int((vis[:,:8,:,0].max((1,2))>=12).sum()),'bodyShorts',int((geo[:,15,0]>0).sum()),int((vis[:,15,:,0].max(1)>=12).sum())]
    np.savez_compressed(dest/(key+'.npz'),**data,**columns)
    if fit_info is not None:(dest/'legacy-fit.json').write_text(json.dumps(fit_info,indent=1),'utf8')
    print('extra',key,[(n,int((geo[:,i,0]>0).sum()),int(geo[:,i,0].sum()),int((vis[:,i,:,0].max(1)>=12).sum())) for i,n in enumerate(extra,len(grp))][:7],flush=True)
    target=proj[:,1].sum(0);allviews=proj.sum((0,1));rear=proj[:,-1].sum(0)
    report=[100*target[5]/target[4],100*target[20]/target[19],100*allviews[3]/allviews[0],100*rear[3]/rear[0]]
    print(key,len(fr),round(time.perf_counter()-started,2),'coverage/target/show/rear',np.round(report,3),'intersections',description,
          'ROI uncovered',allviews[9],allviews[10],'clip',int(allviews[13]),flush=True)

def run():
 ap=argparse.ArgumentParser();ap.add_argument('clips',nargs='+')
 ap.add_argument('--old',action='store_true')
 ap.add_argument('--layers',action='store_true')
 ap.add_argument('--body',action='store_true')
 ap.add_argument('--force',action='store_true')
 ap.add_argument('--workers',type=int,default=6)
 ap.add_argument('--dest',type=Path)
 args=ap.parse_args();old=args.old
 output=args.dest or (P/'Baseline' if old else P/'Final')
 z=model.load()
 root=Q/('Baseline/Anatomy' if old else 'Anatomy')
 q,files,ranges=surfaces(root)
 config=build(z,q)
 if not old and not args.layers:
  audit=rig.RigAudit('Auto')
  check=rig.model_check(q,files)
  (output/'Auto').mkdir(parents=True,exist_ok=True)
  (output/'Auto/topology.json').write_text(json.dumps(check,indent=1),'utf8')
 picks=tracks48()
 standard=[k for k in clips() if k not in ['legacy','reach','squat','twist','pivot']]
 selected=list(dict.fromkeys(y for x in args.clips for y in (standard if x=='main' else list(clips())if x=='previous' else [x])))
 for k in selected:
  if k not in picks:
   f=Q/'Blind'/(k+'.bin')
   if not f.is_file():raise FileNotFoundError(str(f))
   picks[k]={'id':k,'folder':f.parent,'frames':f.stat().st_size//4368,'fps':24}
  c=picks[k]
  if not old and not args.layers and (args.force or not (output/'Auto'/(k+'.npz')).exists()):
   rig.read_anim=lambda key:anim48(picks[key])
   audit.calc(k,output/'Auto',args.workers)
  if not args.body and (args.force or not (output/'Layers'/(k+'.npz')).exists()):
   process(k,c,z,q,ranges,config,output,args.workers,old=old)
if __name__=='__main__':run()
