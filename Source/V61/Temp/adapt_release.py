from pathlib import Path
__file__=str(Path('V61/Tools/adapt61.py').resolve())
exec((Path(__file__).parent/'ribcheck.py').read_text('utf8').split("if mode=='base':")[0])
exec(tool('mesh'));exec(tool('flex61'))
patch="""
  if key=='0950':
   # The front of the skirt rides up as the two thighs lift together.
   # Keep the mid-span under the shorter silk layer, free only the tail.
   pitch=np.arctan2(-leg[:,:,1],-leg[:,:,2]).min(axis=1)
   clear=smooth((pitch-.70)/.46)
   far[:,1]+=clear*(np.minimum(far[:,1],-.90*L)-far[:,1])
   far[:,2]+=clear*(L-np.sqrt(np.maximum(0.,L*L-far[:,0]**2-far[:,1]**2))-far[:,2])
"""
code=tool('adapt61').replace("  curves=xyz(g,'中段'",patch+"  curves=xyz(g,'中段'")
exec(code)
start=int(args[3]);scale=float(args[4]);first=5400
for ob in (src,carrier):
 ad=ob.animation_data
 st=next(t.strips[0]for t in ad.nla_tracks if t.strips and abs(t.strips[0].frame_start-start)<.01)
 t=ad.nla_tracks.new()
 new=t.strips.new('probe',first,st.action);new.action_slot=st.action_slot;new.extrapolation='NOTHING'
 new.action_frame_start=st.action_frame_start;new.action_frame_end=st.action_frame_end
 new.frame_start=first;new.scale=scale
 n=int(new.frame_end-first)+1
s.frame_end=first+n
r=install_adapt61(first,n)
print('take',start,scale,n,r['ribbon']['0950'],flush=True)
hits={}
import random
x=list(range(n))
x.sort(key=lambda i:abs(i-.5*n))
for i in x:
 _,h=scan(first+i)
 if h:
  hits[i]=h
  if len(hits)<17:print(i,h,flush=True)
 if i%18==0:print('checking',i,'n',len(hits),flush=True)
print('result',start,n,len(hits),flush=True)
(base/'Temp'/('adapt_release_'+str(start)+'_'+str(scale)+'.json')).write_text(json.dumps(dict(start=start,scale=scale,n=n,hits=hits,patch=patch)),'utf8')
