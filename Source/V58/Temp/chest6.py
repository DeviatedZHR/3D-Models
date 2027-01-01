from pathlib import Path
__file__=str(Path(__file__).resolve().parents[1]/'Tools'/'build.py')
import sys
sys.argv=['x','--','Dchest','0','test','foldD6','foldDeepD6','probeArmsHigh','probeArmsReach']
exec(Path(__file__).read_text('utf8').split('if detail:')[0])
print(order)
keys=['0940','0943','0937','0938','0939','Dress']
data={}
fs=[354,130,37,691,2500,2628,2810,3504]+list(range(3760,3830,3))+list(range(3920,3992,3))
fs+=list(range(4028,order[-1]['end']+1,5))
for fi,f in enumerate(fs):
 sample(f)
 for k in keys:
  v,t=surface(k)
  if fi==0:data['t'+k]=t
  data.setdefault(k,[]).append(v.astype('f'))
 if fi%8==0:print('storing',fi,f,flush=True)
np.savez(base/'Temp/chest6.npz',fs=fs,**data)
