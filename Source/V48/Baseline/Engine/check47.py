"""A quick comparison of component refits from a locally cached solve."""
from build import *
from refit import refit
def load(file,base):
 b=gzip.decompress(file.read_bytes());i=4+int.from_bytes(b[:4],'little')
 a,z,groups=json.loads(b[4:i]);out={}
 for tag,k,rows,n in groups:
  oid=int(k[5:]);col=np.frombuffer(b,'<u4',n,i)-sel(oid).start;i+=n*4
  size=len(rows)*n*3;d=np.frombuffer(b,'<i2',size,i).reshape(len(rows),n,3)*.00001;i+=size*3
  out[oid]=np.zeros_like(base[oid]);out[oid][np.ix_(rows,col)]=d
 assert i==len(b)
 return out
if __name__=='__main__':
 a=read('seat');n=len(a);R,B=matrices(a)
 raw={k:skin(R,B,k)for k in [937,938,939,940,941,942,944,946,948,949,950,951,952,953,955,956]}
 p=load(root/'Scratch/seat-pose.gz',raw);q=load(root/'Scratch/seat-collision.gz',raw)
 mid={k:raw[k]+p.get(k,0)for k in raw}
 X={k:mid[k]+q.get(k,0)for k in raw}
 for k,y in refit(a,X,np.load(root/'Engine/seat.npz')).items():q[k]+=y
 print('peak',[(k,round(length(q[k]).max(),4))for k in q])
 packet('collision',mid,q,n,'seat')

