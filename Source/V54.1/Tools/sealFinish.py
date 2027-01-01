from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
T=ROOT541/'Temp'
A=ROOT541.parent/'基石少女-V54.1-定档'
candidate=A/'基石少女-V54.1-B1-定档.blend'

def ramp(q):
 t=np.clip(q,0.,1.);return t*t*(3-2*t)
def motion():
 h=np.load(T/'B1_bones.npz')['heads'].astype(float)
 base=h[:,1];lean=(h[:,4]-base)[:,1];lean-=lean[-1]
 # Torque from trunk angle. Displacement changes at the distal chain excite the damped mode.
 wrists=np.mean(h[:,[41,68],1],1)-base[:,1]
 flex=np.mean(h[:,[39,66],2],1)-base[:,2]
 z=base[:,2];g=ramp((z-1006)/31)
 tr=-1.33*lean-0.117*np.gradient(wrists)-.08*np.gradient(flex)
 u=0.;speed=0.;r=[]
 for aim in np.clip(tr,-20,20):
  for j in range(4):
   speed+=(.165*(aim-u)-.44*speed)*.25;u+=speed*.25
  r.append(u)
 sway=15*np.tanh(np.array(r)/15)*g
 sway*=ramp((np.arange(172))/4)*ramp((171-np.arange(172))/3)
 press=ramp((np.max(h[:,[39,66],2],1)-1365)/83)
 twist=.0058*np.tanh((h[:,37,1]-h[:,64,1])/7)*g
 return press,sway,twist
class Field:
 def __init__(self,name):
  self.g=B.node_groups.new(name,'GeometryNodeTree');g=self.g
  for t in ['INPUT','OUTPUT']:g.interface.new_socket(name='Geometry',in_out=t,socket_type='NodeSocketGeometry')
  self.n=0;self.first=self.node('NodeGroupInput',-1,-1).outputs[0]; self.link=g.links.new
  sep=self.node('ShaderNodeSeparateXYZ',-1,1)
  self.link(self.node('GeometryNodeInputPosition',-2,1).outputs[0],sep.inputs[0]);self.xyz=sep.outputs
 def node(self,t,x=None,y=None):
  n=self.g.nodes.new(t)
  if x is None:x=self.n//4;y=2-self.n%4;self.n+=1
  n.location=(200*x,245*y);return n
 def hook(self,v,i):
  if isinstance(v,(float,int)):i.default_value=v
  else:self.link(v,i)
 def expr(self,op,*vs):
  n=self.node('ShaderNodeMath');n.operation=op
  for i,v in enumerate(vs):self.hook(v,n.inputs[i])
  return n.outputs[0]
 def curve(self,x,a,b,smooth=True):
  n=self.node('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR';n.clamp=True
  for i,v in enumerate([x,a,b,0.,1.]):self.hook(v,n.inputs[i])
  return n.outputs[0]
 def keyed(self,label,values):
  n=self.node('ShaderNodeValue');n.label=label;p=n.outputs[0]
  for i,v in enumerate(values):
   p.default_value=v;p.keyframe_insert('default_value',frame=i)
  return p
 def apply(self,key,direction,objects):
  x=self.n//4+1;v=self.node('ShaderNodeCombineXYZ',x,1);self.link(key,v.inputs[direction])
  setp=self.node('GeometryNodeSetPosition',x+1,0);self.link(self.first,setp.inputs[0]);self.link(v.outputs[0],setp.inputs['Offset'])
  self.link(setp.outputs[0],self.node('NodeGroupOutput',x+2,0).inputs[0])
  for ob in objects:ob.modifiers.new(self.g.name,'NODES').node_group=self.g;ob.update_tag()
def apply(s,o,amp=1.):
 press,sway,twist=motion()
 hk=o['0538'].data.shape_keys
 assert hk.users==1 and hk.key_blocks[-1].name=='529 · 发梢向后让袖'
 hk.key_blocks[-1].mute=True
 for names in [['0937'],['0938','0939']]:
  g=Field('V54.1 · 肩端礼让发梢' if len(names)>1 else 'V54.1 · 翻领受压')
  x,y,z=g.xyz;e=g.expr
  D=e('SUBTRACT',z,1.398)
  depth=e('MULTIPLY',.5,e('ADD',D,e('SQRT',e('ADD',e('MULTIPLY',D,D),.000144))))
  u=e('MULTIPLY',g.curve(e('ABSOLUTE',x),.189,.123),g.curve(y,-.044,0.))
  w=e('MULTIPLY',g.curve(z,1.532,1.456,False),g.curve(z,1.356,1.397))
  shift=e('MULTIPLY',e('MULTIPLY',e('MULTIPLY',e('MINIMUM',depth,.060),-.62),u),w)
  if len(names)==1:
   index=g.node('GeometryNodeInputIndex').outputs[0]
   fix=e('COMPARE',index,5.,.1)
   shift=e('ADD',shift,e('MULTIPLY',fix,-.0012))
  g.apply(e('MULTIPLY',shift,g.keyed('上臂抬高的接触量',press)),2,[o[n]for n in names])
  if len(names)==2:
   m=o['0943'];mc=g.g.copy();mc.name='V54.1 · 帽根折返随动';offset=next(n for n in mc.nodes if n.type=='SET_POSITION')
   w=np.zeros(len(m.data.vertices),'f');w[[20,22,24,73,76]]=1.
   a=m.data.attributes.new('V541_Return','FLOAT','POINT');a.data.foreach_set('value',w)
   n=mc.nodes.new('GeometryNodeInputNamedAttribute');n.data_type='FLOAT';n.inputs[0].default_value=a.name;n.location=(offset.location.x-240,-200)
   mc.links.new(n.outputs[0],offset.inputs['Selection'])
   m.modifiers.new(mc.name,'NODES').node_group=mc
 g=Field('V54.1 · 衣摆前后随动')
 x,y,z=g.xyz;e=g.expr
 reach=g.curve(z,.964,.768)
 back=g.curve(y,-.150,.064)
 weight=e('MULTIPLY',reach,e('ADD',.48,e('MULTIPLY',.52,back)))
 diff=e('SUBTRACT',e('MULTIPLY',2.,g.curve(x,-.158,.158)),1.)
 shift=e('ADD',g.keyed('躯干及上肢 · 阻尼跟随',sway*amp*.00084),e('MULTIPLY',diff,g.keyed('肩线扭转 · 两侧反向',twist)))
 g.apply(e('MULTIPLY',weight,shift),1,[o[n] for n in ['Dress','0940','Cascade','Middle','Turn','0953'] ])
 s['seal_notes']='旧 529 发梢让袖保留且静音。肩领接触与下摆随动取自本段重定向姿态，换动作需重算。'
 C.view_layer.update();b16.activate(s,171)
def make():
 import wireFinish,ridgeFinish,tieFinish
 assert hashlib.sha256(out.read_bytes()).hexdigest().startswith('970a598f')
 s,o=load541('B1',out)
 import ridgeStable
 fixed=ridgeStable.apply(s,o)
 print('fixed',len(fixed))
 (T/'sealInactive.json').write_text(json.dumps(fixed,ensure_ascii=False,default=str),'utf8')
 for module in [ridgeFinish,tieFinish,wireFinish]:module.apply(s,o)
 apply(s,o)
 return s,o
if __name__=='__main__':
 s,o=make()
 if 'save' in sys.argv:
  A.mkdir(exist_ok=True)
  s.render.filepath='//Render/'
  for sc in B.scenes:sc.render.filepath='//Render/'
  C.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(candidate if 'trial' not in sys.argv else T/'sealTwist.blend'),compress=True,relative_remap=True)
 else:
  for i in [85,92,95,76,79,140,132,136,138,37,130]+list(range(70,116,3)):
   s.frame_set(int(i),subframe=float(i%1));dg=C.evaluated_depsgraph_get()
   def part(k):return b16.geom(o[k],dg)
   obs='0538 0937 0938 0939 0940 Dress 0972 0973 Cascade Middle Turn 0943'.split()
   geo={k:part(k) for k in obs};bs={k:b16.tree(*v) for k,v in geo.items()};errs={}
   for key in obs[1:6]+['0943']:
    hits=b16.hits(bs[key],bs['0972'])
    if len(hits):errs[key+'skin']=len(hits)
    t=b16.selfcheck(bs[key],geo[key][1])
    if len(t):
     errs[key+'self']=len(t)
     if i in (30,44,141):print('self',i,key,np.unique(geo[key][1][t])[:16],geo[key][0][np.unique(geo[key][1][t])[:12]].round(2))
   for a,others in [('0538','0937 0938 0939 0943 0940 0972'),('Dress','0940 0973 Cascade Middle Turn 0937'),('0940','0937 0973 Cascade')]:
    for k in others.split():
     h=b16.hits(bs[k],bs[a])
     if len(h):
      errs[a+k]=len(h)
      if i in (30,44,141):
       for j,ob in enumerate([k,a]):
        vv,ff=geo[ob];ids=np.unique(ff[h[:,j]]);print(ob,i,len(ids),ids[:10],vv[ids].min(0),vv[ids].max(0))
   for ex in s.objects:
    if ex.get('waist13'):
     b=b16.tree(*b16.geom(ex,dg))
     for k in ['Dress','0940','0972','0973','Cascade','Middle','Turn']:
      if len(v:=b16.hits(b,bs[k])):errs['lining'+k]=len(v)
   if i in []:
    v,ff=geo['0943']
    print('z',ff[b16.selfcheck(bs['0943'],ff)],flush=True)
    for j in [22,24,73,76]:
     sol=[]
     for off in range(-7,8):
      p=v.copy();p[j,2]+=off
      if not len(b16.selfcheck(b16.tree(p,ff),ff)):sol.append(off)
     print(i,j,sol)
   if errs or i%10==0: print('E',i,errs,flush=True)
