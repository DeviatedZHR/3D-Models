"""Reopen V44 editions with Auto Run disabled. Compare world transforms against recorded source data."""
import sys, json, bpy, numpy as np, hashlib
from pathlib import Path
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
import baseline,pack,collar,split
frames,cor=split.collect(trial='--trial' in sys.argv)
def setctl(c,k=None):
 for n in [pack.GT,pack.GS,pack.GW,pack.GC]:c[n]=float(k=='all' or k==n)
 c.update_tag();bpy.context.view_layer.update()
def summarize(x):return {'mean':float(np.mean(x)),'peak':float(np.max(x)),'p95':float(np.percentile(x,95)),'peak_frame':int(frames[np.argmax(x)]) if len(x)==len(frames)else None}
def verify(role):
 G='游戏' in role
 tag='game' if G else 'master'
 s,arms,bones,items,fit,args=baseline.dataset(False,role)
 c=s.objects[pack.CONTROL]
 before=np.load(p/'Frames'/('baseline_'+tag+'0.npz'))
 previous={n:before[n]for n in items if n in before.files}
 if G and 'Game_0948' not in previous:previous['Game_0948']=np.concatenate([np.load(p.parent/'Drape/Scratch/mesh.npz')['p948'][None],np.load(p.parent/'Drape/Scratch/948.npy')])
 assert np.array_equal(bones,before['bones'])
 assert all(float(c[n])==1 for n in [pack.GT,pack.GS,pack.GW,pack.GC])
 ref=before['pose'];nbody=ref.shape[1]
 if not G:
  trn=np.load(p.parents[1]/'_work/v40/extra/hold.npz')
  assert np.array_equal(trn['names'],[b.name for b in arms[0].pose.bones])
  ref[-97:,:1017]=trn['mat']
 pose=[];ks=[];err=[];A=[];rows=[]
 peaks={n:[]for n in cor}
 for i,f in enumerate(frames):
  s.frame_set(int(f));dg=bpy.context.evaluated_depsgraph_get()
  vst=baseline.poses([a.evaluated_get(dg)for a in arms])
  vs=nbody if G or f<=1276 else 1017
  delta=vst[:vs]-ref[i,:vs]
  pose.append(float(np.max(abs(delta))))
  A.append(float(np.max(np.linalg.norm(delta[:,:3,3],axis=1)))*1000)
  if G:ks.append([x.value for x in fit])
  if i%100==0:print('VERIFY',role,int(f),pose[-1],A[-1],flush=True)
  if G or f<1301:
   for n in cor:
    if not G and n in ('Game_0947','Game_0948'):continue
    res=collar.world(items[n])-previous[n][i]-cor[n][i]
    peaks[n].append(float(np.max(np.linalg.norm(res,axis=-1)))*1000)
  if f in {1,719,750,792,796,844,893,1057,1058,1065,1182,1192,1344}:
   def obs():return {k:collar.world(o)for k,o in items.items()}
   full=obs();setctl(c)
   off=obs()
   residual=max(np.linalg.norm(off[k]-previous[k][i],axis=-1).max()for k in off if k in previous)*1000 if G or f<1301 else None
   offset={n:float(np.linalg.norm(full[n]-off[n],axis=-1).max())*1000 for n in cor}
   parity={n:float(np.linalg.norm(full[n]-off[n]-cor[n][i],axis=-1).max())*1000 for n in cor}
   setctl(c,'all');again=obs()
   repeat=float(max(np.linalg.norm(again[n]-full[n],axis=-1).max()for n in full))*1000
   rows.append(dict(frame=int(f),offVsOriginal_mm=float(residual)if residual is not None else None,onReturn_mm=repeat,peakMotion_mm=offset,cmdResidual_mm=parity))
   assert repeat<.002
   if residual is not None:assert residual<.002
 curve=np.asarray(ks)
 if G:assert np.array_equal(curve,before['fit'])
 missing=[x.name for x in bpy.data.images if x.source=='FILE' and not x.packed_file and x.filepath and not Path(bpy.path.abspath(x.filepath)).is_file()]
 report={'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'bones':nbody,'frames':[701,1276,1301,1397],'samples':len(A),'bodyTurnSource':'V43' if G else 'V40 HOLD / 1017 body matrices','pose_matrix_peak':max(pose),'translation_mm':summarize(A),'control_tests':rows,'miss':missing,'effective':{k:summarize(v) for k,v in peaks.items() if len(v)},'fit_delta':float(np.abs(curve-before['fit']).max())if G else None,'fit_count':len(fit)}
 (p/(tag+'-QA.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
 print('DONE',role,report['translation_mm'],max(pose),missing,flush=True)
 assert max(pose)<.00001 and not missing
 assert all(x['peak']<.002 for x in report['effective'].values())
for role in ['游戏运行版','制作母版']: verify(role)
