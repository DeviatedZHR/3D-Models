from pathlib import Path
exec((Path('V59/Tools/identity59.py')).read_text('utf8').split('paths = {')[0].replace('Path(__file__)','Path("V59/Tools/identity59.py")'))
scene=load(parent)
obj=next(o for o in scene.objects if o.type=='MESH' and not o.hide_render and o.get('id524')=='0010')
for f in [3750,3752,3770,3829]:
    scene.frame_set(f)
    C.view_layer.update()
    ks=obj.evaluated_get(C.evaluated_depsgraph_get()).data.shape_keys
    if ks is None:ks=obj.data.shape_keys
    print('check',f,[(k.name,round(k.value,5)) for k in ks.key_blocks if k.name in ('Blink','Smile','LookLeft','Joy','LookRight')], flush=True)
