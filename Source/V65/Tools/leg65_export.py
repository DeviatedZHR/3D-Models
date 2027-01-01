"""Blender 5.3.1. Reuse the audited V64 capture, source rig only, no production save."""
from pathlib import Path
import sys
project=Path(__file__).resolve().parents[2]
script=(project/'V64/Tools/takes_export.py').read_text('utf8')
script=script.replace("wanted=['raise','guide','squat','bow']","wanted=['turn','seat']")
script=script.replace("exec((here/'Tools/motion64.py').read_text('utf8'))", """exec((v58/'stance.py').read_text('utf8'))
exec((here/'Tools/leg65_seated.py').read_text('utf8'))
motion=(v58/'takes.py').read_text('utf8')
motion=motion.replace("base/'Tools'/'rig.npz'","v58/'rig.npz'").replace("base/'Tools'/(kind+'.npz')","here/'Temp'/('takes-'+kind+'.npz')")
# Carry the horizontal trajectory and the rotation of the ground frame separately.
motion=motion.replace("track=d['root'];heading=d['yaw']", "track=d['root'].copy();track[:,:2]=0.;heading=d['yaw']*0.")
motion=motion.replace("np.zeros_like(d['root']),d['yaw'],seated", "d['root']*[0.,0.,1.],d['yaw']*0.,seated")
motion=motion.replace("(force[1]['root']-root)@np.array(rot('全ての親').to_matrix()) if len(force)>1 else ","")
motion=motion.replace("   # Lateral arm allowance",'''   # Shoulder pendulum from contralateral thigh excursion; rotating palm lags the arm.
   other='R' if code=='L'else 'L'
   def phase(k):
    return float(.5*(d['thigh'+code][k,1]-d['thigh'+other][k,1]))
   beat=.18*phase(max(0,i-2))+.47*phase(max(0,i-1))+.35*phase(i)
   activity=smooth(float(np.linalg.norm(d['root'][min(len(d['yaw'])-1,i+3),:2]-d['root'][max(0,i-3),:2]))/.15)
   swing=.78*swing+.063+.51*activity*beat
   flex=.68*flex+.094+.035*sg+.16*activity*phase(max(0,i-3))
   dt[side+'肩']=local(side+'肩',Q(z,.04*sg*beat)@Q(x,-.045*beat))@idle[side+'肩']
   # Lateral arm allowance''')
motion=motion.replace("eye=.1*sin(.049*(lo+i))*(1-blink)",'''eye=(.085*sin(.049*(lo+i))+.20*math.tanh(2.3*(yaw[min(nt-1,i+6)]-yaw[i])))*(1-blink)
     down=(.036+.13*smooth((-root[i,2]-.02)/.20)+.032*sin(.11*i))*(1.-blink)
     blink+=.062*(1-blink)''').replace("'Blink':blink","'Blink':blink,'LookDown':down,'Aa':.025+.023*sin(i*.153),'Ee':.018+.015*sin(i*.2)")
exec(motion)""")
script=script.replace("ledger/'takes-sources.json'","ledger/'leg65_sources.json'")
exec(script)
