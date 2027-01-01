from pathlib import Path
__file__=str(Path('V61/Tools/adapt61.py').resolve())
exec((Path(__file__).parent/'ribcheck.py').read_text('utf8').split("if mode=='base':")[0])
exec(tool('mesh'));exec(tool('flex61'))
exec((base/'Temp/adapt_release_source.py').read_text('utf8'))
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

check=tool('check56').replace('bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)','pass')
sys.argv=['probe','--',str(path),'Dflex'+str(start),str(first),str(first+n-1),'1',str(first)]
exec(check,dict(__file__=str(base/'Tools/check56.py'),__name__='test'))
