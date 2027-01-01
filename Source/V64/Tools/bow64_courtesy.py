"""Blender, --factory-startup --offline-mode -t 7 -P V64/Tools/bow64_courtesy.py.
Create an independent alternative for the bow, from the same recorded trunk,
face, shoulder rhythm and weight transfer. Retain the first bow unmodified."""
from pathlib import Path
import sys
tools=Path(__file__).resolve().parent
revision='courtesy2' if '--' in sys.argv and 'courtesy2' in sys.argv else 'courtesy'
source=(tools/'takes_export.py').read_text('utf8')
body=(tools/'motion64.py').read_text('utf8')
def replace_once(text,anchor,replacement):
 assert text.count(anchor)==1,anchor
 return text.replace(anchor,replacement)
body=replace_once(body,'  faces=[]','''  # Retain the same stance and facial phrasing. Distal motion is now
  # controlled by the trunk and a delayed gravity reference for each hand.
  pitch=filter_signal([math.degrees((net(row,'上半身1')@net(row,'上半身2')).to_euler().x)for row in poses],1.6)
  active={side:.11*gesture+.15*lean for side in '左右'}
  faces=[]''')
body=replace_once(body,'    lift=active[side][i]','''    lift=active[side][i]
    # A falling shoulder leads the wrist. On recovery the forearm lingers
    # briefly before hanging again. The hands need not touch or mirror.
    lag=max(0,i-(3 if sign>0 else 4))
    reach=float(lean[i])
    delayed=float(lean[lag])
    flow=pitch[i]-pitch[lag]
    for name in ('腕','腕捩','ひじ','手捩','手首'):
     p[side+name]=idle[side+name].copy()
    p[side+'肩']=idle[side+'肩'].slerp(p[side+'肩'],.31)
    arm=degrees3(-pitch[i]+(4.6+sign*.67)*reach+.29*flow+1.17*g,
                 sign*(.43*g+3.88*reach),sign*(1.55*delayed))
    elbow=degrees3(-1.9*g+1.31*reach+.26*flow,sign*1.14*reach,-sign*(2.9*g+1.76*delayed))
    hand=degrees3(1.7*delayed-.22*flow,sign*(1.84*g+1.28*delayed),sign*(-2.18*g))
    for part,rotation in [('腕',arm),('ひじ',elbow),('手首',hand)]:
     name=side+part
     p[name]=local(name,rotation)@p[name]''')
if revision=='courtesy2':
 # Lower the elbow along gravity. Let the wrist hang slightly ahead of
 # the hip when folding forward. Retain the same shoulder width in the bow.
 body=replace_once(body,'(4.6+sign*.67)*reach+.29*flow+1.17*g','(-.9+sign*1.32)*reach+.17*flow+.35*g')
 body=replace_once(body,'sign*(.43*g+3.88*reach)','sign*(.16*g-.94*reach)')
source=replace_once(source,"exec((here/'Tools/motion64.py').read_text('utf8'))","exec(body)")
source=replace_once(source," row.update(first=lo,",''' key=revision
 row.update(variant='Gravitational arm swing with compliant elbows and relaxed palms; same bow capture, body and expressions.',first=lo,''')
sys.argv=['bow64','--','bow']
exec(source)
