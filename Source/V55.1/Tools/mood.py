from pathlib import Path
exec((Path(__file__).parent/'shoot55.py').read_text('utf8').split('record={}')[0])
view('closed')
for i,(j,m,h) in enumerate([(.0,1.,.91),(.55,.0,.85),(.1,.7,.52),(.75,0.,.95),(.18,.28,.55),(.14,.08,.47)]):
 face(1,m,j)
 for id in ('0010','0012','0422','0423'):
  ks=obj(id).data.shape_keys.key_blocks
  if 'HappyLid' in ks:ks['HappyLid'].value=h
 update()
 r.filepath=str(base/'Temp'/('mood-%d.png'%i));bpy.ops.render.render(write_still=True,scene=s.name)
