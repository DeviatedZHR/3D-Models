"""Import additional whole Bandai captures with frozen shoulder calibration."""
from pathlib import Path
from arms58 import transfer
import numpy as np,json
base=Path(__file__).resolve().parents[1]
for label,stem,report in [('Test','both-hands_normal_001','extraArm'),('Left','left-hand_active_001','leftArm')]:
 src=base/'Motion'/('arms-dataset-2_raise-up-'+stem+'.bvh')
 v,t=transfer(src)
 np.savez_compressed(base/'Tools'/('probeArms'+label+'.npz'),**v)
 (base/'Audit'/(report+'.json')).write_text(json.dumps(t,indent=2),'utf8')
