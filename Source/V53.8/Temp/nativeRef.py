import bpy,pathlib
for p in list(pathlib.Path('References').glob('*.blend'))+list((pathlib.Path.home()/'Downloads').glob('Perlica*.blend')):
 try:
  with bpy.data.libraries.load(str(p.resolve()))as (a,b):
   print('found',p,'Actions',len(a.actions),a.actions[:30],len(a.armatures))
 except Exception as e:print(str(e))

