"""Listen. Generate a loop on the X2 rig with contact-preserving leg IK and eyelid shapes."""
from pathlib import Path
import sys, bpy, hashlib, json
poise='poise' in sys.argv
here=Path(__file__).resolve().parents[1]
project=here.parent
old=project/'V62/Tools'
temp=here/'Temp'
sys.argv=['idle','--','X2','0','read']
__file__=str(old/'base.py')
exec((old/'base.py').read_text('utf8'))
exec(tool('mesh'))
origin=hashlib.sha256(path.read_bytes()).hexdigest()
assert origin=='5449c747567b60cb1260b7f2ae2a211f12498e710b795994d71c8712c3200bd3'
exec((project/'V63/Tools/takesPose.py').read_text('utf8'))
exec(tool('stance62').replace('X=.0255*press','press*=.79; X=.0255*press'))
exec(tool('wave62').replace('wave=cue(u,80,94,208,226);raise_arm=cue(u,88,108,188,214)','wave=0.;raise_arm=0.').replace('extend=cue(u-j*1.4,88,107,188,211) if sign<0 else .0','extend=0.').replace('sin(4*t','sin(3*t'))
first=7600
sample(354)
module=tool('hello').replace('n=384','n=288').replace('sin(4*t','sin(3*t')
module=module[:module.index(' cues=')]+""" cues=[(0,.25,.05,'meet'),(22,-.92,.8,'meet'),(47,-3.5,1.45,'listen'),(61,.4,-.4,'look'),
 (91,-.6,.1,'meet'),(110,1.,.2,'meet'),(132,11.3,5.9,'think'),(153,12.7,6.3,'think'),
 (165,1.,-.18,'return'),(190,-.8,.2,'meet'),(208,-1.,-.6,'yes'),(237,-4.,.23,'listen'),(251,.25,.05,'meet')]
"""+module[module.index(' aims='):]
module=module[:module.index(' blinks=')]+""" blinks=[(35.5,37.8,38.5,42.8,.983),(128.4,130.6,131.4,135.3,.99),
 (162,164.1,164.6,168.2,.61),(207,209.6,210.8,215.7,1.)]
"""+module[module.index(' notes='):]
module=module[:module.index('  notice=')]+"""  notice=.52*c(19,28,34,52);warm=.76*c(36,62,69,103);greet=.0;salute=0.
  catch=.44*c(131,154,160,187);nod=.67*c(199,211,212,226);returning=.66*c(219,233,243,282)
  smile=.158+.018*breath+.365*warm+.06*catch+.386*c(189,213,224,263)+.074*returning
  joy=.035+.118*warm+.13*c(189,205,223,257)
"""+module[module.index('  surprised='):]
module=module[:module.index('  oh=')]+"""  oh=.089*c(21,32,36,57)+.077*c(166,179,188,201)
  aa=0.;ee=.071*c(213,222,230,249)
"""+module[module.index('  faces.append'):]
module=module.replace('248,264,273,292','200,209,213,232')
module=module[:module.index(' return dict(count=')]+' return notes'
if poise:
 # Reposition one forearm during the weight transfer. Lift from the elbow,
 # let the palm rotate inward later, and let the shoulder settle first.
 module=module.replace('  rel=trunk.inverted()',"""  lift=c(82,141,179,255)
  turnin=c(105,151,181,239)
  settle=c(135,162,194,238)
  for k,q in [('右腕',E(-3.6*lift,1.7*lift,.85*turnin)),
              ('右ひじ',E(-30*lift+3.5*settle,2.8*turnin,28*turnin)),
              ('右手首',E(10*lift,-3.8*settle,-6.6*turnin)),
              ('左ひじ',E(-4.9*c(52,102,113,165),1.5*lift,-2.*lift))]:
   curves[k][i]=tuple((local(k,q)@Q(curves[k][i])).normalized())
  rel=trunk.inverted()""")
exec(module)
n=288
notes=install_hello()
sample(354)
source=(project/'V63/Tools/takes_export.py').read_text('utf8')
exec(source[source.index('obs=sorted'):source.index('order,_=perform')])
key='poise' if poise else 'idle';lo=first
row=dict(frames=n,fps=24,role='listen',attention=notes)
exec('if True:\n'+source[source.index(' row.update(first='):source.rindex('\nif audit:')].replace(' if audit:continue',''))
assert origin==hashlib.sha256(path.read_bytes()).hexdigest()
