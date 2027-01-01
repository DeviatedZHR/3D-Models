from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec((base/'Tools/actions.py').read_text('utf8'))
exec((base/'Tools/seam555.py').read_text('utf8'))
from mathutils.bvhtree import BVHTree
def checks(f):
 s.frame_set(f);update()
 def tree(o):
  m=evaluate(o).data
  return BVHTree.FromPolygons([v.co[:] for v in m.vertices],[p.vertices[:] for p in m.polygons])
 c=tree(obj('0940'))
 return [len(c.overlap(tree(o))) for o in (obj('0938'),obj('0939'),obj('0972'),next(q for q in s.objects if q.name.startswith('B1 / Dress') and not q.hide_render))]
frames=[395,445,448,450,453,455,458,461,466,473,480,487,494,501,508,512,515,522]
old=[checks(i)for i in frames]
coat=obj('0940')
coat.modifiers.remove(coat.modifiers['V55.5 · 腋下侧缝余量'])
seam555(s,360,531)
for f,orig in zip(frames,old):print(f,orig,checks(f),flush=True)
