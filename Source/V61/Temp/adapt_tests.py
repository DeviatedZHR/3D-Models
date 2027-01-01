from pathlib import Path
__file__=str(Path("V61/Tools/adapt61.py").resolve())
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec(tool('mesh'))
exec(tool('adapt61'))
sources=[3750,3834,3930,4097,4350]
def dup(start,f):
 for ob in (src,carrier):
  ad=ob.animation_data
  st=next(t.strips[0]for t in ad.nla_tracks if abs(t.strips[0].frame_start-start)<.01)
  t=ad.nla_tracks.new()
  new=t.strips.new('probe',f,st.action);new.action_slot=st.action_slot;new.extrapolation='NOTHING'
  new.action_frame_start=st.action_frame_start;new.action_frame_end=st.action_frame_end
  new.frame_start=f;new.frame_end=f+st.frame_end-start
  assert new.scale==1.
  n=int(new.frame_end-f)+1
 return n
def hashpose(f):
 sample(f);r=evaluate(ks)
 return hashlib.sha256(np.asarray([r.matrix_world]+[b.matrix for b in r.pose.bones],'f').tobytes()).hexdigest()
before=[hashpose(k) for k in [354,3809,4445,4860]]
result={}
for start in sources:
 n=dup(start,first);t=time.time()
 stats=install_adapt61(first,n)
 print('take',start,first,n,'install',round(time.time()-t,2),'s',len(stats['actions']),stats['hem'],stats['ribbon'],stats['wing'],flush=True)
 result[start]={k:v for k,v in stats.items() if k not in ('root','focus')}
 ids='0948 0949 0950 0953 0940 0010 0001 0002 0003 0004 0005 0006 0007 0008'.split()+['Dress']
 check=[]
 peaks=[]
 frames=range(first,first+n) if start in (3834,4097) else np.unique(np.linspace(first,first+n-1,19,dtype=int))
 for f in frames:
  sample(int(f))
  g={}
  for k in ids:
   v,tri=surface(k)
   g[k]=bvh(v,tri)
  pairs=[(a,b)for a in ids[:3]for b in ids[:5]+['Dress']if b!=a]+[(a,'0940')for a in ids[6:14]]
  hit={a+'/'+b:len(h) for a,b in pairs if (h:=g[a].overlap(g[b]))}
  if hit:check.append((int(f),hit))
  r=evaluate(ks);b=r.pose.bones['DEF-Head'];M=r.matrix_world@b.matrix@b.bone.matrix_local.inverted()
  peaks.append(float(np.linalg.norm(np.array(M@Vector((0,-.072,1.515)))-stats['focus'][f-first])*1000))
 result[start]['samples']=len(frames);result[start]['hits']=check;result[start]['focus_error_mm']=max(peaks)
 print('partial',check,'focus',max(peaks),flush=True)
 first+=n+1
assert [hashpose(k) for k in [354,3809,4445,4860]]==before
(base/'Audit/adapt61-trials.json').write_text(json.dumps(result,ensure_ascii=False,indent=1),'utf8')
print('preserved',before)
