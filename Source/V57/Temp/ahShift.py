from pathlib import Path
exec(Path(__file__).with_name('ahSim.py').read_text('utf8').split('if __name__')[0])
def shift(v,d0,d1,r=0.,relief=0.,ext=None):
 for k,sign in zip(a[:2],[1,-1]):
  amp=smooth((rest[k][:,2]-1160.)/86.)*smooth((237.-abs(rest[k][:,0]))/70.)
  dis=d0 if sign==1 else d1
  v[k]+=amp[:,None]*np.array([sign*dis[0],*dis[1:]])[None,:]
 h=v['0940'];ii=np.array([3,5,8,2169,2170]);jj=np.array([20,22,24,73,76])
 h[ii]+=(v['0943'][jj]-h[ii])*r
 if relief:
  h[[167,168,169]]+=np.array([0,-1,1])*relief
 if ext:ext(v)
def test(fr,ds,r=0.,rl=0.,ex=None,verb=False):
 for f in fr:
  print('F',f,end=' ')
  for x in ds:
   v=get(f);shift(v,x,x,r,rl,ex)
   print(x,contacts(v,verbose=verb),end='; ')
  print()
if __name__=='__main__':
 for r in [0,1]:
  test([24,32,34,36,42],[(0,0,0),(2,0,0),(3,2,0),(2,-2,0),(0,3,0),(1,0,-3)],r)
 test([126,130,132,134,140,150],[(4,0,0),(4,2,0),(4,4,0),(4,-2,0),(4,-4,0),(4,0,3),(4,0,-3)],rl=1.)
