"""D3D11 WARP witness frames with recorded cameras. Uses real imported mesh positions, normals and UV."""
from warp41 import *
source=p/'Geometry'
manifest={}
gpu=Warp()
active=-1
def take(name,frame,w,h,center,span,az,el=3.8,style=True,key=(-27,31),mix=.67):
 global active
 if active!=frame:
  with np.load(source/('%d.npz'%frame))as m:gpu.load(dict(m))
  active=frame
 if isinstance(center,str):center=gpu.model[center]
 out=gpu.draw(w,h,center,span,az,el,key,style=style,mix=mix)
 if not cv2.imwrite(str(dest/(name+'.png')),out,[cv2.IMWRITE_PNG_COMPRESSION,4]):raise IOError(name)
 manifest[name]={'frame':frame,'size':[w,h],'center':list(map(float,center)),'span':span,'azimuth':az,'elevation':el,'light':key,'toon':style,'sdfMix':mix,'maxWhitePCT':round(float(np.mean((out>=254).all(axis=-1))*100),5),'sha256':hashlib.sha256((dest/(name+'.png')).read_bytes()).hexdigest()}
 print(name,flush=True)

for i,az in enumerate([0,45,90,180]):
 take('body'+str(i),1,620,896,(0,0,.86),1.87,az)
for i,style in enumerate([False,True]):
 take('hero'+str(i),1,816,790,(0,-.035,1.46),.545,11,style=style)
 take('neck'+str(i),1,816,528,(0,-.05,1.2),.507,-21,style=style)
 take('eye'+str(i),1,816,364,(0,-.093,1.509),.182,2,style=style)
 take('boots'+str(i),1,738,598,(0,-.05,.178),.469,39,style=style)
 take('pmx'+str(i),1,816,580,(.058,0,.85),.678,21,style=style)
for j,az in enumerate([-82,-12,82,171]):
 take('light'+str(j),1,580,586,(0,-.045,1.538),.414,0,key=(az,21))
take('sdf0',1,580,586,(0,-.045,1.538),.414,0,key=(-82,21),mix=0)
for j,az in enumerate([-47,35,135]):
 take('hair'+str(j),1,660,676,(0.,0.,1.539),.427,az,el=7,key=(43,30))
for f in [710,712,713,714,715,717,744,935,1090]:
 take('face'+str(f),f,580,280,'face',.215,0)
for f in [750,844,915,928,1000,1057,1058,1065,1082,1192]:
 with np.load(source/('%d.npz'%f))as m:
  xy=(m['handL']+m['handR'])*.5
  if f==750:xy=np.array([.031,-.097,1.512])
  az={750:24,844:-62,915:42,928:-50,1000:23,1057:-43,1058:-43,1065:43,1082:20,1192:41}[f]
  el=16 if f in (1000,1057,1058,1065)else 4
  take('zone'+str(f),f,740,535,xy,.79,az,el)
manifest['source']={n:hashlib.sha256((L/n).read_bytes()).hexdigest()for n in ['Radiance.hlsl','Profiles.json','Keystone41.shader']}
(p/'views.json').write_text(json.dumps(manifest,indent=2),'utf8')

