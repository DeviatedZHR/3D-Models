exec(open(str(__import__('pathlib').Path(__file__).resolve().parent/'hand.py'),encoding='utf-8-sig').read().split("if __name__")[0])
for f in R.pose.bones:
 if 'Finger_' in f.name and f.name.endswith('.L') and f.name.startswith(('DEF','FK')):
  print(f.name, np.round(np.array(f.head)*1000,1), np.round(np.array(f.tail)*1000,1),flush=True)
for a in [10,25,40,55,-5,-20]:
 for b in [21,35,50,5,-10]:
  pose(68,52,51,thumb=(a,b,19,7,20))
  p=R.pose.bones['DEF-Finger_Thumb3.L'].tail
  ds=[(p-R.pose.bones['DEF-Finger_'+k+'.L'].head).length*1000 for k in ['Index2','Index3','Middle2','Middle3']]
  print(a,b,np.round(ds,1),np.round(np.array(p)*1000,1),test(objs[0]),flush=True)
