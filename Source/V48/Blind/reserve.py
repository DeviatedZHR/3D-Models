"""Precommit source labels and intervals before downloading any new trials. No pose or BVH parser runs here."""
import json,datetime,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
dest=p/'reserve.json'
if dest.exists():raise FileExistsError(dest)
rows=[]
for id,label,actor,trial,description in [('lowreach','座椅坐下与起身',113,15,'Sit in chair and get up'),('across','屈肘饮水',13,9,'drink soda')]:
 file=f'{actor}_{trial:02d}.bvh'
 rows.append(dict(id=id,label=label,subject=actor,trial=trial,description=description,source='cmu/'+file,
  url=f'https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/{actor:03d}/'+file,
  original=f'https://mocap.cs.cmu.edu/search.php?subjectnumber={actor}',credit='CMU Graphics Lab, NSF EIA-0196217. BVH conversion by Bruce Hahne. Mirror by una-dinosauria. No resale of motion data.',license='sources/cmu/READMEFIRST.txt',inclusive=[1,'end'],sampling='all samples after conversion T-pose; original native 120Hz; resample to 24Hz'))
dest.write_text(json.dumps(dict(locked_at=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),rows=rows,policy='Labels only, first sample after calibration to final sample, inclusive. No retargeting, test, descriptor computation or tuning before freeze. If unavailable mark as untested.'),ensure_ascii=False,indent=1),'utf-8')
print(hashlib.sha256(dest.read_bytes()).hexdigest())
