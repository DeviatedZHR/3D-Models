"""V52.12. Restore the reverse sleeve crease without separating its seam."""
from mathutils import Vector
def apply(sc,ob):
    o=ob['0939']
    m=o.data
    assert len(m.vertices)==924 and len(m.polygons)==1146
    idx=597
    # On the back of the upper sleeve the middle ridge point was folding over
    # the opposite lip. Slide only the ridge across the local fabric tangent.
    # Translate every key equally so the sculpted deltas are unchanged.
    mm=(-.80,0.,-.32)
    shift=Vector(mm)*.001
    start=m.shape_keys.key_blocks[0].data[idx].co.copy()
    for k in m.shape_keys.key_blocks:k.data[idx].co+=shift
    m.vertices[idx].co=start+shift
    m.shape_keys.update_tag()
    m.update()
    return {'object':'0939','vertex':idx,'offset_mm':mm,'keys':len(m.shape_keys.key_blocks)}

