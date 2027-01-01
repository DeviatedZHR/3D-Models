from pathlib import Path
exec(Path(__file__).with_name('common.py').read_text('utf8'))
s=load(v/(args[0]+'.blend'));at(1)
out=args[1];summary={}
summary['shoulder']=mod('shoulder/final')['apply'](s,701,1276)
print('Armhole',summary['shoulder'],flush=True)
summary['palm']=mod('palm/final')['apply'](s,701,1276,cache=v/'palm'/args[2] if len(args)>2 else None)
print('Contact',summary['palm'],flush=True)
save(out,summary);at(701)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(v/(out+'.blend')),compress=True,relative_remap=False)
mod('collect')['sample'](s,701,1276,v/(out+'.npz'))

