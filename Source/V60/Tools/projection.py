"""Neutral head reference for the pre-B1 masks. Shared transformation follows the evaluated head."""
def map_masks():
 nt=obj('0010').data.materials[0].node_tree
 orig={n.name:n.object.name for n in nt.nodes if n.type=='TEX_COORD' and n.object}
 print('coords',orig,flush=True)
 empties=[]
 for j,offset in enumerate([(0,0,1.56),(0,0,0)]):
  ob=bpy.data.objects.new('U1 · 局部光影 '+str(j),None);s.collection.objects.link(ob);ob.empty_display_size=.04
  empties.append(ob)
  ob.parent=ks;ob.parent_type='BONE';ob.parent_bone='DEF-Head'
  b=ks.data.bones['DEF-Head']
  rest=b.matrix_local.copy();rest.translation=b.tail_local
  ob.matrix_parent_inverse=rest.inverted()
  ob.location=offset
 for k,name in orig.items():nt.nodes[k].object=empties[int(name.startswith('Game_'))]
 update()
if 'remap' in args:map_masks()
