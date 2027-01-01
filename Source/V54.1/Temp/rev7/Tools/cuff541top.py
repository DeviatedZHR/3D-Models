from cuff541rings import *
def data(k):
 v=d[k+'171'];f=d[k+'F'];side=1 if k=='0941'else -1
 remap=np.arange(len(v))
 for i,j in cKDTree(v).query_pairs(.001):remap[j]=i
 for i in range(4):remap=remap[remap]
 p=v-[270*side,-30,985];a=np.array([.30*side,-.21,-.93]);z=p@a
 t=v[f];n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);n/=np.linalg.norm(n,axis=1)[:,None]
 radial=p[f].mean(1)-z[f].mean(1)[:,None]*a
 score=(n*radial).sum(1)
 faces=(z[f].min(1)<-28)&(z[f].max(1)>-20)
 return v,f,z,score,faces,remap
def ring(k):
 v,f,z,score,faces,remap=data(k)
 result={}
 for idx in np.where(faces&(score<0)&((z[f]<-28).sum(1)==2))[0]:
  t=f[idx];j=np.argmax(z[t]);i=t[(j+1)%3];m=t[(j+2)%3];result[remap[i]]=remap[m]
 out=[next(iter(result))]
 while out[-1]in result and len(out)<50:
  out.append(result[out[-1]])
  if out[0]==out[-1]:break
 return np.array(out[:-1]),result
if __name__=='__main__':
 for k in ['0941','0942']:
  v,f,z,score,faces,remap=data(k);u,r=ring(k);print(k,len(u),len(r),set(r)-set(r.values()),set(r.values())-set(r))
  print(u)
  print('center',v[u].mean(0),'z',z[u].min(),z[u].max())
  print('faces',[(int(a),int(b),int(score[i])) for i in np.where(faces&(score<0)&((z[f]<-28).sum(1)==2))[0]for a,b in [remap[f[i][z[f[i]]<-28]]]])
