from pathlib import Path
exec(Path(__file__).with_name('seamTune.py').read_text('utf8').split("if __name__")[0])
for group in [[2226,2230],[117,121,122,125]]:
 for axis in range(3):
  for s in [1,-1,2,-2,3,-3,5,-5]:
   v=np.eye(3)[axis]*s
   calc(.24,.48,.77,0,v.tolist(),group)
