from pathlib import Path
import json,sys,base64,numpy as np
D=Path(__file__).resolve().parents[1];R=D.parent;T=D/'Temp';wi={}
a=[0,35,90,135,180,-135,-90,-35];k=sys.argv[1]
if k=='white':names=['white-'+str(n) for n in a]
elif k=='layers':names=[t+'-'+s for t in ['white','side','coat','S2'] for s in ['z0','35','180']]
elif k=='compare':
 names=[t+'-'+s for t in ['S1','S2','S3','V52'] for s in ['s0','35']]+['ref-0','E2-0','S2-0']
 f=np.load(R/'V51.1/Temp/tri.npz')
 for model in ['S1','S2','S3','V52']:
  p=np.load(D/'Shoulder'/(model+'.npz')if model!='V52'else R/'V52/Fit/fit-V52.npz')
  def get(tag):
   v=p['Game_'+tag][f[tag]].astype(float)*1000;x=v.reshape(-1,3);b=v[:,[1,2,0]].reshape(-1,3);h=1340.5732138240346
   keep=(x[:,2]>h)!=(b[:,2]>h);t=x[keep];d=b[keep]-t
   return t[:,0]+(h-t[:,2])*d[:,0]/d[:,2]
  l=get('0939').min();r=get('0938').max();wi[model]=[float(l),float(r),float(r-l)]
else:names=sys.argv[2:]
def getsource(name):
 p=D/'Review'/(name+'.webp')
 if not p.exists()and name.startswith(('V52-','E2-','ref-')):p=R/'V52/Review'/(name+'.webp')
 return 'data:image/webp;base64,'+base64.b64encode(p.read_bytes()).decode('ascii')
text='<!doctype html><meta charset=utf-8><body><script>const pics='+json.dumps({key:getsource(key) for key in names})+',widths='+json.dumps(wi)+',angles='+json.dumps(a)+',key='+json.dumps(k)+';\n'+(D/'Tools/boards.js').read_text('utf8')+'\n</script></body>'
(T/(k+'.html')).write_text(text,'utf8')

