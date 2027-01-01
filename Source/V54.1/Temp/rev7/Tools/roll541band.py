from roll541refine import *
rows={
 1:[139,144,167,168,171],
 2:[143,148,156,164,172],
 3:[147,152,154,159,166],
 4:[150,153,155,95,97],
 5:[158,157,160,93,92],
 6:[834,161,162,91,90],
 11:[224,233,238,240,247],
 12:[230,232,237,360,359],
 13:[228,235,361,358,356],
 14:[363,362,357,354,353],
 15:[366,364,355,352,350]}
def band(g=1,h=.65,z=5,reg=.8):
 W=alter(calc(40,1,1),1,0,1,0)
 Z=np.zeros(len(P))
 for i,j in rows.items():
  for k,idx in enumerate(j):
   w=[1,.96,.89,.60,.29][k]*np.eye(len(rim))[i]
   a=(g if k<3 else h)
   if i in [1,2,11,12] and k>=2:w=w*.88+np.eye(len(rim))[i+1]*.12
   if i in [5,6,14,15]:a*=.65
   W[idx]+=a*(w-W[idx])
   Z[idx]=[0,.25,.57,1,.72][k]*z*(1 if i in [3,4,13,12]else .60)
 W[163]=.2*(W[159]+W[97])
 Z[163]=(.5*Z[159]+.5*Z[97])
 return W,Z
if __name__=='__main__':
 H=[];Z=[]
 for g in (1,.9,.72):
  for h in (.5,.75,1):
   for z in (0,3,5,8,11,14):
    x,y=band(g,h,z);H.append(x);Z.append(y)
 np.save(T/'rollweights.npy',np.array(H));np.save(T/'rolllift.npy',np.array(Z))
 V=np.lib.format.open_memmap(T/'rollvariants.npy','w+',dtype='f',shape=(len(H),*v.shape))
 for j,w in enumerate(H):
  V[j]=evalw(w);V[j,:,:,2]+=Z[j]
