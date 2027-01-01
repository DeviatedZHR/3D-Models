"""L1. Reuse F1's painted channels, expression keys and existing light sources. No mesh writes."""
def response(t,x,y):
 n=node(t,'Value','553 · 合眼量',x,y)
 drv(n.outputs[0],[('b',obj('0010').data.shape_keys,'key_blocks["Blink"].value')],'min(1.0,max(0.0,b))')
 return n.outputs[0]
def lash553():
 for j,lit,rest,w in [(2,(1.09,1.028,1.155),(.92,.831,1.093),.925),(6,(.668,.598,.906),(.311,.265,.672),.83)]:
  for t in {tree('0422',j),tree('0423',j)}:
   n=label(t,'37 · 靛紫与霜银')
   x,y=n.location;L=Layer(t,x-735,y-480)
   v=L.ramp(response(t,x-735,y-480),.18,.93,0.,1.,'睫面翻转',1)
   seti(n,2,L.mix('MIX',v,c3(*rest),c3(*lit),'折面承接天光',2));seti(n,0,w)
 # Fade just the eyelid occlusion as the exposed upper lid turns toward the light.
 n=label(cheek,'眼窝淡紫半影');x,y=n.location;L=Layer(cheek,x-730,y-900)
 v=L.ramp(response(cheek,x-730,y-900),.12,.946,0.,1.,'上睑受光',1)
 seti(n,2,L.mix('MIX',v,c3(.994,.932,.968),c3(1.085,1.102,1.077),'合眼浅暖反射',2))
 param(cheek,'眼窝与衣缘接触',2,c3(.977,.884,.896))
 t=tree('0010',0)
 param(t,'睫下暖色',2,c3(1.,.929,.948))
 param(t,'15 · 双颊暖反射',2,c3(1.014,.984,.983))
 param(t,'下睑血色',2,c3(1.002,.962,.966))
 param(t,'24 · 外眼角薄紫过渡',2,c3(.972,.929,1.0))
 # Keep the pupil radius, ink, iris UVs and reflection positions. Cool the saturated gold transition.
 t=tree('0010',1)
 param(t,'琥珀外晕',2,c3(1.028,.81,.504))
 param(t,'24 · 琥珀透光',2,c3(1.18,.844,.083))
 param(t,'24 · 金色透光',1,c3(1.224,.953,.115))
 param(iris,'瞳面折光',2,c3(.565,.547,.806))
 t=tree('0010',10)
 param(t,'15 · 唇角',1,c3(.182,.052,.048))
 param(t,'15 · 唇峰',1,c3(.612,.349,.321))
 n=label(t,'18 · 微笑留白');x,y=n.location;L=Layer(t,x-26,y-423)
 # Preserve the VioletSky control, with a fractional lift for daylight.
 old=n.inputs[1].links[0].from_socket
 seti(n,1,L.op('MAXIMUM',old,.45,'日光下的唇中留白',0))
lash553()
s['V553_半闭']={'Blink':.482,'LidArc':.964,'HappyLid':.238,'Smile':.10,'Joy':.044}
s['V553_闭眼']={'Blink':1.,'LidArc':0.,'HappyLid':.465,'Smile':.125,'Joy':.075}
s['V553_说明']+=' 睫面和睑下反射由 0010 的 Blink 驱动，未修改眼型。'
s.frame_set(171);update()
