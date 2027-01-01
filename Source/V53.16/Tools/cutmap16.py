"""Orthographic diagnostic charts rendered from measured triangle fields.
Run after cutmesh16 and cutprobe16. Uses no source image or artwork.
"""
from cutprobe16 import *
import zlib,struct,base64
# Gap bins include the open-edge negative diagnostic. Positive distances are in mm.
pal={'gap':([-1.e-6,2,5,10,15,20],['#99398a','#234b87','#19869e','#7cccb8','#e8c761','#e28a47','#b5403d']),
     'stretch':([1.05,1.2,1.35,1.5,1.8],['#31518e','#2e91ad','#80c7b1','#f3ce64','#e78646','#b4423b']),
     'angle':([5,10,20,35,50],['#31518e','#2794a7','#80c7b1','#edcb6b','#de8a45','#af4244'])}
def png(a):
 height,width,_=a.shape
 def chunk(key,bytes0):
  return struct.pack('>I',len(bytes0))+key+bytes0+struct.pack('>I',zlib.crc32(key+bytes0)&0xffffffff)
 h=struct.pack('>2I5B',width,height,8,2,0,0,0)
 raw=b''.join(b'\0'+line.tobytes() for line in a)
 data=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',h)+chunk(b'IDAT',zlib.compress(raw,4))+chunk(b'IEND',b'')
 return 'data:image/png;base64,'+base64.b64encode(data).decode()
def raster(mesh,f,az):
 v,tf=mesh['coat'];t=frame(tf,f);u,uf=mesh['dress']
 center,n,w=tridata(v[f],t);p0,n0,h=tridata(v[171],t)
 d,proj,hit,wn,idx,rim=surface(u[f],frame(uf,f),center)
 ang=np.degrees(np.arccos(np.clip(abs(np.einsum('ij,ij->i',n,wn)),0,1)))
 mask=stat_points(p0)
 full=mask['front']|mask['side']|mask['belly']
 sr=edgeratio(v[171],v[f],t).max(1)
 # Use the nearest visible face of the real outer panel, not a layered painter's approximation.
 # Axes are fixed in Blender space. Only the coat mesh is used as the surface of interest.
 scene=o3.t.geometry.RaycastingScene(nthreads=2)
 scene.add_triangles(np.ascontiguousarray(v[f],'f'),np.ascontiguousarray(t,'u4'))
 c,s=np.cos(np.radians(az)),np.sin(np.radians(az))
 width=1040;height=670
 x,y=np.meshgrid(np.linspace(-202,202,width),np.linspace(1360,1360-404*height/width,height))
 rays=np.empty((height,width,6),'f')
 # Initially looking along +Y. Rotate the camera around the midpoint of the upper torso.
 rays[:,:,0]=c*x+670*s;rays[:,:,1]=s*x-670*c-43;rays[:,:,2]=y
 rays[:,:,3:]=[-s,c,0]
 j=scene.cast_rays(rays,nthreads=2)['primitive_ids'].numpy()
 j=np.where(j>=len(t),-1,j)
 # Neutral facets are unmeasured coat faces for orientation.
 weight=np.clip((n@np.array([.25,-.45,.82]))*.5+.5,0,1)
 neutral=np.array([177,189,203])+weight[:,None]*np.array([49,47,39])
 fields={}
 for name,values in [('gap',d),('stretch',sr),('angle',ang)]:
  if f==171 and name=='stretch':continue
  levels,colors=pal[name]
  rgb=np.array([list(bytes.fromhex(i[1:]))for i in colors])
  ix=np.searchsorted(levels,values,'right')
  if name=='stretch':ix=np.searchsorted(levels,values,'left')
  hue=rgb[ix];color=np.where(full[:,None],hue,neutral)
  color=np.vstack([color,[248,250,251]]).astype('u1')
  fields[name]=png(color[j])
 return fields
def collect(tag):
 m=data(tag);obj={str(f):{str(az):raster(m,f,az)for az in (0,38)}for f in (171,37)}
 path=T/f'cutMap{tag}.json';path.write_text(json.dumps(obj,separators=(',',':')),'utf8')
 print(tag,'maps',path.stat().st_size,flush=True)
if __name__=='__main__':
 for tag in sys.argv[1:]:
  if tag in ('C1','D1'):collect(tag)

