"""Compile only our shader math, using a declaration shim for Unity-specific helpers. Does not test Unity itself."""
import sys,ctypes as C
from pathlib import Path
from ctypes import wintypes as T
p=Path(__file__).resolve().parent
f=p.parents[1]/'Project/Assets/Keystone/Look/Radiance.hlsl'
shim=b"""
#define TEXTURE2D(n) Texture2D n
#define SAMPLER(n) SamplerState n
#define CBUFFER_START(n) cbuffer n {
#define CBUFFER_END };
#define SAMPLE_TEXTURE2D(t,s,u) t.Sample(s,u)
float4x4 UNITY_MATRIX_V;
float4 _ScaledScreenParams;
struct Light { half3 direction; half3 color; float distanceAttenuation; };
float3 lightDir; float3 lightColor;
Light GetMainLight() { Light a; a.direction=lightDir; a.color=lightColor; a.distanceAttenuation=1.; return a; }
float3 TransformObjectToWorld(float3 p){return p;}
float3 TransformObjectToWorldNormal(float3 n){return normalize(n);}
float4 TransformWorldToHClip(float3 p){return float4(p,1.);}
float3 GetWorldSpaceNormalizeViewDir(float3 p){return normalize(-p);}
"""
com=C.WinDLL(r'C:\Windows\System32\d3dcompiler_47.dll').D3DCompile
pointer=C.c_void_p;cstr=C.c_char_p;sz=C.c_size_t;ui=C.c_uint
com.restype=C.c_long;com.argtypes=[cstr,sz,cstr,pointer,pointer,cstr,cstr,ui,ui,C.POINTER(pointer),C.POINTER(pointer)]
def read(buf):
 v=C.cast(buf,C.POINTER(C.POINTER(pointer))).contents
 gp=C.WINFUNCTYPE(pointer,pointer)(v[3]);gs=C.WINFUNCTYPE(sz,pointer)(v[4]);out=C.string_at(gp(buf),gs(buf));C.WINFUNCTYPE(C.c_ulong,pointer)(v[2])(buf);return out
data=shim+f.read_bytes();ok=True
for entry,profile in [(b'KVertex',b'vs_5_0'),(b'KFragment',b'ps_5_0')]:
 blob=pointer();errs=pointer()
 result=com(data,len(data),b'Radiance',None,None,entry,profile,2048,0,C.byref(blob),C.byref(errs))
 print(entry,profile,'status',result,'code',len(read(blob))if blob.value else 0)
 if errs.value:print(read(errs).decode('utf8','replace'))
 if result:ok=False
sys.exit(0 if ok else 1)
