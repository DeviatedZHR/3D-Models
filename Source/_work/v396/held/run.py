"""Independent frozen tests. Input paths remain read-only. No correction by clip, frame or audit feedback.
Usage blender -b --factory-startup --disable-autoexec --offline-mode -t 3 --python-exit-code 1 -P run.py -- <host python> [clips]
No motion created in the display project. The only single-frame selections are optional validation stills after measurement."""
from pathlib import Path
import sys,os,runpy,time,math,json,hashlib,subprocess
import bpy,numpy as np
from mathutils import Vector,Euler
p=Path(__file__).resolve().parent
src=(p/'measure.py').read_text('utf8').split("if __name__=='__main__':")[0]
exec(src,globals())
args=sys.argv[sys.argv.index('--')+1:]
cur=p/'frozen396'
host=args.pop(0);zero=time.monotonic()
os.environ.update(NUMBA_CACHE_DIR=str(p/'nbcache'),PYTHONDONTWRITEBYTECODE='1')
def module(n):return runpy.run_path(str(cur/(n+'.py')))
def dshot(s,n,alias):
 # Match V39.5 held diagnostic positions. No pose adjustment for framing.
 frame,az={'turnleft':(770,48),'wavefull':(792,-10),'rise32':(951,59),'sit32':(957,59),'speed396':(739,32)}[n]
 s.frame_set(frame)
 lamp=s.objects['13 · Studio'];lamp['StudioBacklight']=1.;lamp.update_tag();bpy.context.view_layer.update()
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=2
 s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=False
 s.render.use_persistent_data=False;s.render.film_transparent=True
 s.render.resolution_percentage=100;s.render.use_border=False;s.render.use_crop_to_border=False
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.use_compositing=False
 s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0.;s.view_settings.gamma=1.
 C=bpy.data.objects.new('Diag396',bpy.data.cameras.new('Diag396'));s.collection.objects.link(C);s.camera=C
 C.data.type='ORTHO';C.data.clip_start=.01;C.data.clip_end=12
 s.render.use_motion_blur=False;s.render.use_file_extension=True;s.render.use_sequencer=False
 s.cycles.max_bounces=3;s.cycles.transparent_max_bounces=12
 s.render.resolution_x=320;s.render.resolution_y=452
 B=s.objects['RIG_FEMEND'].pose.bones
 q=(B['Thigh.L'].head+B['Thigh.R'].head)*.5
 ctr,size=((.045,0,1.01),2.16) if n=='wavefull' else ((0,.12,.835),1.935)if n in ('sit32','rise32') else ((q.x,q.y,.835),1.935)
 R=Euler((math.radians(86.2),0,math.radians(az))).to_matrix()
 C.matrix_world=R.to_4x4();C.location=Vector(ctr)+R@Vector((0,0,2.7));C.data.ortho_scale=size
 s.render.filepath=str(p/(alias+'_'+n+'_'+str(frame)+'.png'))
 bpy.ops.render.render(write_still=True,scene=s.name)
def go(n):
 a,b=clips[n]
 assert fetch('D_'+n)['source_hash']==sha(source(n))
 print('Begin',n,time.monotonic()-zero,flush=True)
 s=open_scene(n)
 x=p/(n+'_x.npz');y=p/(n+'_y.npz')
 paths=['palm/final.py','palm/sample.py','palm/solve.py','shoulder/final.py','shoulder/stage.py','collect.py','cloth.py','xpbd.py','apply.py']
 info={'source':sha(source(n)),'code':{file:sha(cur/file)for file in paths if (cur/file).exists()}}
 if os.getenv('HELD_DIAG')=='1' and n=='speed396':dshot(s,n,'D')
 for key in ['shoulder','palm']:
  s.frame_set(a);bpy.context.view_layer.update()
  result=module(key+'/final')['apply'](s,a,b)
  info[key]=str(result)[:1800]
  print('applied',key,n,round(time.monotonic()-zero,1),flush=True)
 module('collect')['sample'](s,a,b,x)
 assert x.is_file()
 print('cloth',n,round(time.monotonic()-zero,1),flush=True)
 subprocess.run([host,str(cur/'cloth.py'),str(x),str(y)],check=True,env=dict({k:v for k,v in os.environ.items() if k not in ('PYTHONHOME','PYTHONPATH')},OPENBLAS_NUM_THREADS='2',OMP_NUM_THREADS='2',MKL_NUM_THREADS='2'))
 assert y.is_file()
 module('apply')['install'](s,y)
 s.frame_set(a);bpy.context.view_layer.update()
 print('measure',n,round(time.monotonic()-zero,1),flush=True)
 audit(s,n,'E')
 info['elapsed']=time.monotonic()-zero
 emit('method_'+n,info)
 if os.getenv('HELD_DIAG')=='1':dshot(s,n,'E')
 print('finished',n,round(time.monotonic()-zero,1),flush=True)
for n in args or ('turnleft','sit32','rise32','wavefull','speed396'):go(n)

