"""Software D3D11 material review. Uses BRDF from project's Radiance.hlsl. Not a Unity runtime."""
from pathlib import Path
import ctypes as C, json, math, csv, sys, os, hashlib
import numpy as np, cv2
from ctypes import wintypes as T
P=C.c_void_p;I=C.c_int;U=C.c_uint;F=C.c_float;B=C.byref
p=Path(__file__).resolve().parent;L=p.parents[1]/'Project/Assets/Keystone/Look';S=L.parent/'Source'
dest=p/'frames';dest.mkdir(exist_ok=True)
class Buffer(C.Structure):_fields_=[("p",P),("pitch",U),("slice",U)]
class Input(C.Structure):_fields_=[("name",C.c_char_p),("i",U),("fmt",U),("slot",U),("offset",U),("kind",U),("step",U)]
def call(o,n,rest,*types):
 func=C.cast(o,C.POINTER(C.POINTER(P))).contents[n]
 return C.WINFUNCTYPE(rest,P,*types)(func)
def release(o):
 if o and o.value:call(o,2,U)(o)
def check(x):
 if x<0:raise RuntimeError(hex(x%(1<<32)))
def data(a):return P(a.ctypes.data)
def read(blob):
 ptr=call(blob,3,P)(blob);size=call(blob,4,C.c_size_t)(blob)
 code=C.string_at(ptr,size);release(blob);return code
def compile_shader(name,profile):
 shim=b"""
 #define TEXTURE2D(n) Texture2D n
 #define SAMPLER(n) SamplerState n
 #define CBUFFER_START(n) cbuffer n: register(b1) {
 #define CBUFFER_END };
 #define SAMPLE_TEXTURE2D(t,s,u) t.Sample(s,u)
 cbuffer Frame:register(b0){
  float4 camX,camY,camZ,center;
  float4 lightDir,lightColor,_ScaledScreenParams;
 };
 #define UNITY_MATRIX_V float4x4(camX,camY,camZ,center)
 struct Light { half3 direction; half3 color; float distanceAttenuation; };
 Light GetMainLight() { Light a; a.direction=lightDir.xyz; a.color=lightColor.xyz; a.distanceAttenuation=1.; return a; }
 float3 TransformObjectToWorld(float3 p){return p;}
 float3 TransformObjectToWorldNormal(float3 n){return normalize(n);}
 float4 TransformWorldToHClip(float3 p){
  float3 a=p-center.xyz;
  return float4(dot(camX.xyz,a)*camX.w,dot(camY.xyz,a)*camY.w,.5-dot(camZ.xyz,a)*.25,1.);
 }
 float3 GetWorldSpaceNormalizeViewDir(float3 p){return camZ.xyz;}
 """
 src=shim+(L/'Radiance.hlsl').read_bytes()
 fn=C.WinDLL(r'C:\Windows\System32\d3dcompiler_47.dll').D3DCompile
 fn.argtypes=[C.c_char_p,C.c_size_t,C.c_char_p,P,P,C.c_char_p,C.c_char_p,U,U,P,P];fn.restype=I
 obj=P();err=P()
 ret=fn(src,len(src),b'Radiance',None,None,name,profile,2048,0,B(obj),B(err))
 if err.value:print(read(err).decode('utf8','replace'))
 check(ret);return read(obj)
class Warp:
 def create(self,n,*args,types=None):
  o=P();z=call(self.dev,n,I,*(types or [P]*len(args)),P)(self.dev,*args,B(o));check(z);return o
 def cmd(self,n,types,*args):
  f=call(self.ctx,n,None,*types);f(self.ctx,*args)
 def __init__(self):
  d3d=C.WinDLL(r'C:\Windows\System32\d3d11.dll')
  self.ctx=P();self.dev=P();level=U()
  f=d3d.D3D11CreateDevice;f.argtypes=[P,U,P,U,P,U,U,P,P,P];f.restype=I
  check(f(None,5,None,0,None,0,7,B(self.dev),B(level),B(self.ctx)))
  print("D3D11 WARP",hex(level.value),flush=True)
  vs=compile_shader(b'KVertex',b'vs_5_0');ps=compile_shader(b'KFragment',b'ps_5_0')
  self.vs=self.create(12,vs,len(vs),None,types=[P,C.c_size_t,P])
  self.ps=self.create(15,ps,len(ps),None,types=[P,C.c_size_t,P])
  layout=(Input*3)(Input(b'POSITION',0,6,0,0,0,0),Input(b'NORMAL',0,6,0,12,0,0),Input(b'TEXCOORD',0,16,0,24,0,0))
  self.il=self.create(11,layout,3,vs,len(vs),types=[P,U,P,C.c_size_t])
  self.cmd(11,[P,P,U],self.vs,None,0);self.cmd(9,[P,P,U],self.ps,None,0);self.cmd(17,[P],self.il);self.cmd(24,[U],4)
  self.rs=[self.create(22,(I*10)(3,c,1,0,0,0,1,0,1,0))for c in (1,2,3)]
  self.samp=self.create(23,(U*13)(85,3,3,3,0,4,1,0,0,0,0,0,0x7f7fffff))
  self.cmd(10,[U,U,P],0,2,(P*2)(self.samp,self.samp))
  # Alpha composition for the three light-feather layers. Depth read-only on these.
  self.blend=self.create(20,(U*66)(0,0,1,5,6,1,2,6,1,15,*([0]*56)))
  self.readonly=self.create(21,(U*16)(1,0,4,0,0xff,1,1,1,8,1,1,1,8,0,0,0))
  self.tex={}
  self.tex[None]=self.texture(np.full((1,1,4),255,'uint8'),False)
  self.csv={a['slot']:a for a in csv.DictReader((S/'Materials.csv').read_text('utf-8-sig').splitlines())}
  self.prof={a['slot']:a for a in json.loads((L/'Profiles.json').read_text('utf8'))['entries']}
  for name in sorted({a['sRGB_RGB']for a in self.csv.values() if a['sRGB_RGB']}|{'FaceSDF.png'}):
   img=cv2.imread(str(S/'Textures'/name))
   self.tex[name]=self.texture(np.ascontiguousarray(cv2.cvtColor(img,cv2.COLOR_BGR2RGBA)[::-1]),name!='FaceSDF.png')
  self.names=sorted(self.prof,key=lambda k:self.prof[k]['queue'])
  self.surface=[];self.commands=[];self.wh=None;self.bank={}
 def texture(self,img,srgb):
  h,w,c=img.shape;desc=(U*11)(w,h,0,1,29 if srgb else 28,1,0,0,40,0,1)
  tex=self.create(5,desc,None)
  self.cmd(48,[P,U,P,P,U,U],tex,0,None,data(img),w*4,h*w*4)
  view=self.create(7,tex,None);self.cmd(54,[P],view);release(tex);return view
 def buf(self,a,b=4):
  assert a.flags.c_contiguous
  desc=(U*6)(a.nbytes,1,b,0,0,0);init=Buffer(data(a),0,0)
  return self.create(3,desc,B(init))
 def size(self,w,h):
  if self.wh==(w,h):return
  self.wh=(w,h)
  for x in self.surface:release(x)
  self.singlesample=self.create(5,(U*11)(w,h,1,1,29,1,0,0,32,0,0),None)
  self.rt=self.create(5,(U*11)(w,h,1,1,29,4,0,0,32,0,0),None)
  self.rtv=self.create(9,self.rt,None)
  self.db=self.create(5,(U*11)(w,h,1,1,40,4,0,0,64,0,0),None)
  self.dsv=self.create(10,self.db,None)
  self.stage=self.create(5,(U*11)(w,h,1,1,29,1,0,3,0,0x20000,0),None)
  self.surface=[self.rt,self.rtv,self.db,self.dsv,self.stage,self.singlesample]
  self.cmd(33,[U,P,P],1,B(self.rtv),self.dsv)
  self.cmd(44,[U,P],1,(F*6)(0,0,w,h,0,1))
 def load(self,model):
  self.model=model
  for n,buf,num in self.commands:release(buf)
  self.commands=[]
  for n in self.names:
   if n not in model:continue
   v=np.ascontiguousarray(model[n].reshape(-1,8)[:,[0,2,1,3,5,4,6,7]])
   self.commands.append((n,self.buf(v,1),len(v)))
 def bind(self,i,buff):
  for cmd in [7,16]:self.cmd(cmd,[U,U,P],i,1,B(buff))
 def draw(self,w,h,cam,span,yaw,el,light,style=True,eff=1.,mix=.67,chin=1):
  self.size(w,h)
  self.cmd(50,[P,P],self.rtv,(F*4)(.02029,.03820,.06848,1.))
  self.cmd(53,[P,U,F,U],self.dsv,1,1.,0)
  def ray(az,el):
   a,b=np.radians([az,el]);return np.array([np.sin(a)*np.cos(b),-np.cos(a)*np.cos(b),np.sin(b)])
  v=ray(yaw,el);x=ray(yaw+90.,0);y=np.cross(v,x)
  sx=2.*max(w,h)/w/span;sy=2.*max(w,h)/h/span
  l=ray(*light)
  # Convert Blender Z-up to equivalent Y-up preview. Camera and light retain Blender framing.
  x,y,v,l,cam=[np.asarray(a)[[0,2,1]] for a in (x,y,v,l,cam)]
  T=np.array([[*x,sx],[*y,sy],[*v,0],[*cam,0],[*l,0],[eff,eff,eff,0],[w,h,0,0]],'f')
  globals_=self.buf(T);self.bind(0,globals_);release(globals_)
  head=self.model['head'][:,[0,2,1]];unit=lambda a:a/np.linalg.norm(a)
  for n,buf,num in self.commands:
   m=self.csv[n];r=self.prof[n];t=m['sRGB_RGB'] or None
   c=np.ones(3) if t else np.array([int(m['tint_sRGB'][j:j+2],16)for j in [0,2,4]])/255
   col=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
   wing=m['layer']=='Wing';jaw=m['layer']=='Outline'
   const=np.array([[1,1,0,0],[*col,float(m['alpha']) if wing else 1],
    [*unit(head[0]),0],[*unit(head[2]),0],[*unit(head[1]),0],[*head[3],1],
    [mix,float(m['roughness']),float(m['metallic']),r['band']],[r['rim'],r['sheen'],.22,r['edge']],
    [int(style),r['family'],r['id'],0],[1,1,0,0]],'f')
   local=self.buf(const);self.bind(1,local);release(local)
   self.cmd(8,[U,U,P],0,2,(P*2)(self.tex[t],self.tex['FaceSDF.png']))
   self.cmd(43,[P],self.rs[chin if jaw else 0])
   self.cmd(35,[P,P,U],self.blend if wing else None,None,0xffffffff)
   self.cmd(36,[P,U],self.readonly if wing else None,0)
   self.cmd(18,[U,U,P,P,P],0,1,B(buf),B(U(32)),B(U(0)))
   self.cmd(13,[U,U],num,0)
  self.cmd(57,[P,U,P,U,U],self.singlesample,0,self.rt,0,29)
  self.cmd(47,[P,P],self.stage,self.singlesample)
  mapped=Buffer();check(call(self.ctx,14,I,P,U,U,U,P)(self.ctx,self.stage,0,1,0,B(mapped)))
  out=np.frombuffer(C.string_at(mapped.p,h*mapped.pitch),dtype=np.uint8).reshape(h,mapped.pitch)[:,:4*w].reshape(h,w,4)
  self.cmd(15,[P,U],self.stage,0)
  return cv2.cvtColor(out,cv2.COLOR_RGBA2BGR)
if __name__=='__main__':
 gpu=Warp()
 with np.load(p/'Geometry/1.npz')as model:
  gpu.load(model)
  for name,w,h,cam,span,yaw,el,light in [('test',660,820,[0.,0.,.87],1.90,3.8,2,(-31,38)),('ft',730,660,[0,0,1.53],.44,0,2,(-31,38)),('side',730,660,[0,0,1.53],.44,34,2,(63,18))]:
   cv2.imwrite(str(dest/(name+'.png')),gpu.draw(w,h,cam,span,yaw,el,light))
   print(name,flush=True)

