"""Rigid scene placement must not change local garment poses. Read-only, no write to project."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'));exec(tool('mesh'))
ids=['0937','0938','0939','0943','0940','Dress','0941','0942','0953','0972','0612','0821']
frames=[j for seq in json.loads(s['R1_clips']) for j in (seq['start'],(seq['start']+seq['end'])//2,seq['end']-2)]
def scan():
 out={}
 for f in frames:
  sample(f)
  row={}
  for key in ids:
   o=evaluate(get(key)); m=np.array(evaluate(carrier).matrix_world.inverted()@o.matrix_world)
   p=surface(key)[0];row[key]=p@m[:3,:3].T + m[:3,3]
  out[f]=row
 return out
initial=scan()
carrier.delta_rotation_euler[2]+=radians(105.)
carrier.delta_location=(1.45,-1.,0.)
update()
changed=scan()
data={f:{k:float(1000*np.linalg.norm(changed[f][k]-initial[f][k],axis=1).max()) for k in ids} for f in frames}
report={'max_mm':max(max(u.values())for u in data.values()),'samples':data,'yaw_deg':105.,'xy_m':[1.45,-1.]}
print('placement',report['max_mm'],flush=True)
(base/'Audit'/('heading-'+tag+'.json')).write_text(json.dumps(report,indent=1),'utf8')
