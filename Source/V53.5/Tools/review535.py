from kit535 import *
import hashlib,base64,cv2
dest=R/'Delivery'
source=R/'Review'
read=lambda name:json.loads((A/(name+'.json')).read_text('utf8'))
verify=read('verified535');surface=read('surface');cuts=read('cross')
assert verify['sha256']==hashlib.sha256(next((R/'Blender').glob('*.blend')).read_bytes()).hexdigest()
assert not verify['T1']['hits']
data={}
for n in ('S1','X1','T1'):
 for key,rr in {'g':range(0,360,45),'p':range(9),'l':[0,1,3,4,6],'a':range(1,171),'w':range(0,360,45),'c':range(0,360,45),'d':range(9),'m':range(1,171)}.items():
  if n=='X1'and key in 'wcdm':continue
  for j in rr:
   i=f'{n}-{key}{j}';b=(source/(i+'.webp')).read_bytes()
   assert cv2.imdecode(np.frombuffer(b,'u1'),-1).shape[2]==4,i
   data[i]='data:image/webp;base64,'+base64.b64encode(b).decode()
print('frames',len(data))
assert len(data)==966
H=np.arange(652,868,2);ANG=np.arange(-180,180,5)
r0=np.array(cuts['X1']['radii']);r1=np.array(cuts['T1']['radii'])
groups=[]
for z in (794,727):
 depth=.5*(r0[:,:-26]+r0[:,26:])-r0[:,13:-13]
 zc=z+11.7*np.sin(np.radians(ANG))+3.1*np.cos(np.radians(ANG))
 depth[:,abs(H[13:-13,None]-zc)>14]=-999
 i,h,a=np.unravel_index(depth.argmax(),depth.shape)
 groups.append({'angle':int(ANG[a]),'leg':int(i),'z':int(H[h+13]),'old':r0[i,:,a].tolist(),'new':r1[i,:,a].tolist()})
print('graphs',[(v['leg'],v['angle'],v['z']) for v in groups])
stats={k:{n:list(v.values()) for n,v in a.items()} for k,a in surface.items()}
s=(R/'Tools/panel535.html').read_text('utf8')
for t,v0 in [('ASSETS',data),('LINES',groups),('HITS',stats)]:
 s=s.replace('@@'+t+'@@',json.dumps(v0,separators=(',',':')))
(U/'model.html').write_text(s,'utf8')
print(len(s))

