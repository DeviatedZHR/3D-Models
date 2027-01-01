"""Independent motion windows. Use the original calibrated CMU gait solver and P1 chair retarget."""
from pathlib import Path
import os,sys,json,hashlib,contextlib,io
os.environ['OPENBLAS_NUM_THREADS']='1'
base=Path(__file__).resolve().parents[1];root=base.parent;temp=base/'Temp'
sys.path.insert(0,str(root/'V58/Tools'))
import spinCMU as cm
import numpy as np
from scipy.ndimage import gaussian_filter1d as gauss
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
manifest={}
def prep(name,filename,lo,hi,d,stats):
 from leg65_match import adapt
 d=adapt(d,np.load(root/'V58/Tools/rig.npz'),name=='turn')
 path=temp/('takes-'+name+'.npz')
 np.savez_compressed(path,**d)
 manifest[name]=dict(source=filename.name[6:],path=filename.relative_to(root).as_posix(),sha256=sha(filename),source_fps=120,range=[lo,hi],frames=len(d['root']),fps=24,root_xy=d['root'][:,:2].tolist(),yaw_z=d['yaw'].tolist(),retarget_sha256=sha(path),url='https://github.com/una-dinosauria/cmu-mocap/blob/master/data/'+filename.stem.split('_')[1].zfill(3)+'/'+filename.name[6:],credit='The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217. BVH conversion by Bruce Hahne via una-dinosauria/cmu-mocap.',metrics=stats)
def gait():
 f=temp/'leg65_36_03.bvh'
 lo=391;hi=1186
 p,m,src,phi=cm.data(f)
 ix=slice((lo-1)//5,(hi-1)//5+1)
 env=dict(vars(cm),src=src,p=p[ix],m=m[ix],lo=lo,hi=hi,rig=np.load(root/'V58/Tools/rig.npz'))
 with contextlib.redirect_stdout(io.StringIO()):exec(cm.kernel,env)
 d=env['D'];stats=env['stats']
 print('turn',stats)
 for k in ['root','swingL','swingR','flexL','flexR','yaw','KL','KR']:
  a=d[k];print(k,*[np.round(v,3)for v in (a[0],a[-1],a.min(axis=0),a.max(axis=0))])
 prep('turn',f,lo,hi,d,stats)
def seat():
 f=temp/'leg65_13_05.bvh'
 lo=1650;hi=3075
 text=(root/'V57/Tools/seat57.py').read_text('utf8').replace("project/'V49/Motion/sources/cmu/14_32.bvh'","file").replace("ref=np.load(project/'V55.6/Tools/seat.npz')",'').replace('a,b,key=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]','a,b,key=lo,hi,"seat"')
 text=text.replace('p=p[::5]',"""p=p[::5]
# Favour detail in load transfer. Retain the quiet interval at reduced density.
speed=np.abs(np.gradient(g_pitch:=gauss(p[:,0,1],2)))
sample_t=np.cumsum(.365+.57*np.tanh(speed*15.))
sample_t-=sample_t[0]
src_ix=np.interp(np.linspace(0,sample_t[-1],162),sample_t,np.arange(len(p)))
p=PchipInterpolator(np.arange(len(p)),p)(src_ix)""")
 text=text[:text.index('np.savez_compressed')]+text[text.index('report=dict'):text.index('print(report)')]
 env=dict(gauss=gauss,file=f,__file__=str(root/'V57/Tools/seat57.py'),lo=lo,hi=hi)
 exec(text,env)
 d=env['D'];stats=env['report']
 stats['source_frames']=(lo+5*env['src_ix']).tolist()
 print('seat',stats['pitch_deg'],stats['frames'])
 for k in ['root','swingL','swingR','flexL','flexR','yaw','thighL']:
  a=d[k];print(k,*[np.round(v,3)for v in (a[0],a[-1],a.min(axis=0),a.max(axis=0))])
 prep('seat',f,lo,hi,d,stats)
seat()
gait()
(base/'Audit/leg65_sources.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=1),'utf8')
