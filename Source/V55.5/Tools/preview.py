from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec((base/'Tools/render.py').read_text('utf8'))
carrier=bpy.data.objects['N1 · 步行位移']
cam.parent=None
for item in args[3:]:
 i,a=map(int,item.split('/'));s.frame_set(i);update()
 shoot('%s_%03d_%d'%(tag,i,a),a,1.925,(0,carrier.location.y-.05,.83),detail*3,detail*4,4,5)
