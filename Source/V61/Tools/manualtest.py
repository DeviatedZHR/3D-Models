from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec(tool('mesh'))
def run():
 script=bpy.data.texts['W1 · 重新解算.py'];assert not script.use_module
 scope={};exec(script.as_string(),scope)
 return scope['result61']
def actionhash(names):
 return [bpy.data.actions[name]['KS61_check'] for name in names]
info=json.loads((base/'Audit'/('build-'+tag+'.json')).read_bytes())
before=actionhash(info['response']['actions'])
solved=run()
after=actionhash(solved['actions'])
print('same',before==after,[j for j,(a,b)in enumerate(zip(before,after))if a!=b],flush=True)
s.frame_preview_start=first+1
try:run()
except RuntimeError as ex:
 assert '区间重叠' in str(ex)
else:raise RuntimeError('invalid overlap accepted')
print('refused partial overlap',flush=True)
ret={'source':info['sha256'],'rebuild_equal':before==after,'reject_overlap':True}
if 'quick' not in args:
 for k,start,f,scale in [('crouch',3834,5400,.80),('arms',3930,5600,1.25),('turn',3750,5900,.82)]:
  for ob in (src,carrier):
   ad=ob.animation_data
   st=next(t.strips[0]for t in ad.nla_tracks if abs(t.strips[0].frame_start-start)<.01)
   t=ad.nla_tracks.new()
   new=t.strips.new('probe',f,st.action);new.action_slot=st.action_slot;new.extrapolation='NOTHING'
   new.action_frame_start=st.action_frame_start;new.action_frame_end=st.action_frame_end
   new.frame_start=f;new.scale=scale
   n=int(new.frame_end-f)+1
  s.frame_end=f+n;s.frame_preview_end=f+n-1;s.frame_preview_start=f
  result=run();assert result['n']==n
  hit={};ids='0948 0949 0950 0953 0940 0001 0002 0003 0004 0005 0006 0007 0008'.split()+['Dress']
  pairs=[(a,b)for j,a in enumerate(ids[:3])for b in ids[j+1:5]+['Dress']]+[(a,'0940')for a in ids[5:-1]]
  for frame in range(f,f+n):
   sample(frame)
   g={i:bvh(*surface(i))for i in ids}
   item={a+'/'+b:len(h) for a,b in pairs if (h:=g[a].overlap(g[b]))}
   if item:hit[frame]=item
  ret[k]=dict(frame=f,start=start,n=n,scale=scale,pairs=pairs,hits=hit,hem=result['hem'],silk=result['ribbon'],wing=result['wing'])
  print(k,n,scale,len(hit),flush=True)
assert hashlib.sha256(path.read_bytes()).hexdigest()==info['sha256']
(base/'Audit'/('manual-'+tag+'.json')).write_text(json.dumps(ret,indent=1,ensure_ascii=False),'utf8')
assert before==after
