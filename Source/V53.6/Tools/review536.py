from ctx536 import *
import hashlib,base64,cv2
read=lambda n:json.loads((A6/(n+'.json')).read_text('utf8'))
M={n:read(n) for n in ['U1','T1']}
assert M['U1']['sha256']==M['T1']['sha256']==hashlib.sha256(P6.read_bytes()).hexdigest()
j=read('joints536')
print('check',j['count'],j['peaks'])
assert not M['U1']['clips'] and all(j['peaks'][n][0]==0 for n in j['peaks'] if n.startswith('hardware'))
M['summary']='上述组合未检出相交。接缝检测涉及 '+str(j['count'])+' 个点对，最大间距 %.4f mm。'%max(v[0]for n,v in j['peaks'].items() if n.startswith('joint_'))
dim=read('dim536');low=read('calf536');ks=['S1','T1','U1']
L=[]
for t,z,attr in [('胸前位置 · 1250','chest1250','front'),('腰宽 · 1100','waist1100','width'),('髋宽 · 880','hip880','width'),('大腿宽 · 760','thigh760','width')]:
 L.append([t,*['%.1f'%dim['body'][n][z][attr]for n in ks]])
for z in ['415','365','300','240']:L.append(['小腿宽 · '+z,*['%.1f'%low[n][z][0]for n in ks]])
for i,t in [('dress','白裙半宽偏差'),('coat','外衣半宽偏差')]:
 L.append([t,'基准',*['%.2f'%dim['relative_to_S1'][i][n]['halfwidth_mae']for n in ks[1:]]])
M['width']=L
M['cuts']=read('sections536')
data={}
def add(n,suffix):
 name=n+'-'+suffix
 root=(B5 if n in ('S1','T1')and(suffix[0]in 'gwcma' or (suffix[0]=='d' and int(suffix[1:])<9)) else R6)
 b=(root/'Review'/(name+'.webp')).read_bytes()
 img=cv2.imdecode(np.frombuffer(b,'u1'),-1)
 assert img is not None and img.shape[2]==4 and img[:,:,3].max()>100,name
 data[name]=base64.b64encode(b).decode()
for n in ks:
 for key,r in {'g':range(0,360,45),'w':range(0,360,45),'c':range(0,360,45),'b':range(8),'lq':[0,2,3,4]}.items():
  for i in r:add(n,key+str(i))
for n in ks[1:]:
 for i in range(17):add(n,'d'+str(i))
 for i in range(1,171):
  for h in 'ma':add(n,h+str(i))
 for i in (0,37,130,140,145,150,160,163):
  for a in [18,158]:add(n,'h'+str(i)+'x'+str(a))
for n in ['D','T1','U1','X']:
 for i in [0,1,13,25,37,85,120,130,140,150,160]:add(n,'r'+str(i))
s=(R6/'Tools/panel536.html').read_text('utf8').replace('@@ASSETS@@',json.dumps(data)).replace('@@INFO@@',json.dumps(M,ensure_ascii=False))
assert '@@'not in s
(U6/'model.html').write_text(s,'utf8')
print(len(data),len(s),L,flush=True)
