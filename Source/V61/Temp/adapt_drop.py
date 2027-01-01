from pathlib import Path
__file__=str(Path('V61/Tools/flex61.py').resolve())
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec(tool('mesh'));exec(tool('adapt61'));exec(tool('flex61'))
print('base',ks.animation_data.nla_tracks[0].strips[0].action.name)
for a,b in [(4900,5235),(5400,5468),(5469,5545),(5546,5651)]:
 d=adapt_sample61(a,b-a+1)
 pitch=np.arctan2(-d['legs'][:,:,1],-d['legs'][:,:,2])
 q=flex61(d)
 print('drop',a,np.round(d['root'][:,2].min(),5),np.round(d['root'][::3,2],4))
 print('check',a,b,'pitch',pitch.min(axis=1).max(),pitch.mean(axis=1).max(),'n',len(q),flush=True)
 if q:
  strip_action(ks,'ADAPT trial',q,a)
  print('channels',list(q)[:4])
  print('heads',[(k,arr[0,:].tolist(),arr[-1,:].tolist())for k,arr in list(q.items())[:3]])
  print('samples',np.round(pitch.mean(axis=1)[::3],3))
if 'skip' not in args:
 check=tool('check56').replace('bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)','pass')
 sys.argv=['probe','--',str(path),'DflexA','5469','5545','1','5469']
 exec(check,dict(__file__=str(base/'Tools/check56.py'),__name__='test'))
