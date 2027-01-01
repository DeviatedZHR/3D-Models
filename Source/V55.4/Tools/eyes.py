"""Reuse the four L1 shape sets and its eyelid response for the greeting."""
def express():
 def event(i):
  near=band(0,19,64,88,i); hello=band(5,25,57,84,i)
  bow=band(91,111,138,163,i)
  live=band(0,11,156,174,i)
  blink=band(7,9.8,10.5,15,i)+band(73,75.5,76.3,81,i)+band(102,108,134,142,i)
  shut=blink+(1.-blink)*(.007*live+.038*hello+.061*bow)
  h=shut*(.27+.097*near+.192*bow)
  sx=(.122*band(0,4,6,11,i)-.052*near+.044*band(65,69,81,91,i)-.02*live)*(1-blink)
  sy=(.064*near-.23*bow+.031*live)*(1-blink)
  return dict(Blink=shut,LidArc=1.-abs(2*shut-1),HappyLid=h,Smile=.141*live+.254*hello-.024*bow,Joy=.064*live+.131*hello,LookRight=max(0.,sx),LookLeft=max(0.,-sx),LookUp=max(0.,sy),LookDown=max(0.,-sy))
 for k in ('0010','0012','0422','0423'):
  keys=obj(k).data.shape_keys
  assert not keys.animation_data.action
  anim={keys.key_blocks[v].path_from_id('value'):[[event(i)[v]] for i in range(nt)] for v in event(0) if v in keys.key_blocks}
  strip_action(keys,'M1 · 问好时的视线和浅笑 / '+k,anim)
 s.frame_set(first);update()
