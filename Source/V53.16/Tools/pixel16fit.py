"""A local in-memory alternative for the C1/D1 shoulder binding after closure16."""
def apply(s,o):
 ob=o['Facing']
 if ob.data.users>1:ob.data=ob.data.copy()
 me=ob.data
 for i,v in [(178,.987),(181,.84)]:
  me.attributes['mix5311'].data[i].value=v
  me.attributes['lay5311'].data[i].value=.0000009
 me.update();ob.update_tag()

