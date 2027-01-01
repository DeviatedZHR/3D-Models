"""V36 inner halter. The body patch uses Chest and Neck in these rings.
Shoulder and arm motion belongs to the outer jacket and its contact seams.
Give both embroidery and its base sheet exactly the same continuous field.
Positions in posed A-space mm. No changes to scene data in this helper."""
def neck(q):
 def step(lo,hi,x):
  t=max(0.,min(1.,(x-lo)/(hi-lo)))
  return t*t*(3.-2.*t)
 x,y,z=q
 w=step(1356.,1414.,z)*step(79.,38.,abs(x))
 return {k:t for k,t in [('DEF-Neck',w),('DEF-Chest',1.-w)] if t>1e-8}
