"""Render footage. Use python film.py for the independent D3D11 software preview."""
from pathlib import Path
import sys,time,json,subprocess,os
p=Path(__file__).resolve().parent
a=json.loads((p.parent/'anchorB.json').read_text())
if sys.argv[1:2]==['--extract']:
 # In Blender, stream through a bounded queue of temporary arrays. No full cache retained.
 sys.path.insert(0,str(p));import triangles, numpy as np
 s=triangles.scene('Full')
 import struct
 with open(sys.argv[2],'rb')as f:frames=json.load(f)
 for t in frames:
  data=triangles.extract(s,t)
  while sum(1 for x in p.glob('d3d-*.npz'))>2:
   time.sleep(.05)
   if not (p/'film.lock').exists():raise RuntimeError('stream interrupted')
  np.savez(p/'pending.npz',**data)
  os.replace(p/'pending.npz',p/('d3d-%d.npz'%t))
else:
 import numpy as np,cv2
 from warp41 import Warp
 gpu=Warp()
 out=p/'film';out.mkdir(exist_ok=True)
 def target(f):
  if f<=798:return (.045,0,1.01,2.16,-10)
  if f<=891:return (*a[str(f)],.835,1.935,-57)
  if f<=1082:return (0,.12,.835,1.935,59)
  return (*a[str(f)],.835,1.935,48)
 def render(model,f):
  gpu.load(model)
  t=target(f)
  img=gpu.draw(816,954,t[:3],t[3],t[4],3.8,(-27.,31.))
  pending=out/'_render.png'
  if not cv2.imwrite(str(pending),img,[cv2.IMWRITE_PNG_COMPRESSION,3]):raise IOError(pending)
  for n in range(200):
   try:os.replace(pending,out/('f%04d.png'%f));break
   except PermissionError:time.sleep(.05)
  else:raise PermissionError(pending)
  print(f,round(time.monotonic()-t0,2),flush=True)
 t0=time.monotonic()
 if len(sys.argv)<2:
  for f in [750,1065,1192]:
   with np.load(p/'Geometry'/('%d.npz'%f))as model:render(model,f)
 else:
  first=int(sys.argv[sys.argv.index("--first")+1])if "--first" in sys.argv else 701
  frames=[i for i in range(first,1277) if "--all" in sys.argv or not (out/('f%04d.png'%i)).exists()]
  if not frames:sys.exit(0)
  lock=p/'film.lock'
  lock.write_text(json.dumps(frames))
  expr="import sys;sys.argv=['b','--extract',r'%s'];exec(compile(open(r'%s','rb').read(),r'%s','exec'),{'__file__':r'%s','__name__':'__main__'})"%(lock,Path(__file__).resolve(),Path(__file__).resolve(),Path(__file__).resolve())
  with (p/'film-blender.log').open('w')as bl:
   b=subprocess.Popen([sys.argv[1],'-b','--factory-startup','--disable-autoexec','--offline-mode','-t','3','--python-exit-code','1','--python-expr',expr],stdout=bl,stderr=subprocess.STDOUT)
   try:
    for f in frames:
     path=p/('d3d-%d.npz'%f)
     while not path.exists():
      if b.poll()is not None:raise RuntimeError('Blender ended early')
      time.sleep(.02)
     for n in range(200):
      try:
       with np.load(path)as model: geometry=dict(model)
       path.unlink()
       break
      except PermissionError:time.sleep(.05)
     else:raise PermissionError(path)
     render(geometry,f)
    assert b.wait()==0
   finally:lock.unlink(missing_ok=True)

