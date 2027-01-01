from pathlib import Path
import sys,numpy as np,open3d as od
R=Path(__file__).resolve().parents[1];T=R/'Temp'
keys=['0972','Dress','Facing','0943','0940','0937','0938','0939','0538','0539','Metal','0954','0958','0000','0974','0948','0949','0950','Seat','Pin','0009']
def ray(d,angle,el,z=1350.,w=360.,n=512,allkeys=keys):
 a,b=np.deg2rad([angle,el]);r=np.array([np.cos(a),np.sin(a),0]);u=np.array([np.sin(a)*np.cos(b),-np.cos(a)*np.cos(b),np.sin(b)]);v=np.cross(u,r)
 x,y=np.meshgrid(np.arange(n)-n/2,n/2-np.arange(n));P=(x[:,:,None]*r+y[:,:,None]*v)*w/n+u*600+np.array([0,0,z])
 ray=np.concatenate([P,-np.broadcast_to(u,P.shape)],axis=2)
 sc=od.t.geometry.RaycastingScene(nthreads=1)
 for k in allkeys:
  sc.add_triangles(np.ascontiguousarray(d[k+'_p'],'f'),np.ascontiguousarray(d[k+'_f'],'u4'))
 a=sc.cast_rays(ray.astype('f'),nthreads=1)
 return a['geometry_ids'].numpy().astype('i'),(P-u*a['t_hit'].numpy()[:,:,None]),a['primitive_ids'].numpy()
def diagram(d,k,angle=35,el=42,z=1350.,w=380.,n=512,allkeys=keys):
 from matplotlib import pyplot as plt
 from matplotlib.colors import ListedColormap
 lab,p,ix=ray(d,angle,el,z,w,n,allkeys)
 plt.figure(figsize=(6,6));plt.imshow(lab,cmap=ListedColormap(['#eee','#dd9886','#fff','#00bc93','#e855ff','#4e6ac7','#1a2666','#324889','#324889','#888','#888','#FFD834']+['#222']*12),vmin=-1,vmax=21,interpolation='nearest')
 plt.xticks(np.arange(0,n,40));plt.yticks(np.arange(0,n,40));plt.tight_layout();plt.savefig(T/f'collar{k}.png',dpi=105)
 np.savez(T/f'collar{k}Hits.npz',lab=lab,p=p,ix=ix)
if __name__=='__main__':
 d=dict(np.load(T/'collar0.npz'))
 diagram(d,'view',32,43)
 diagram(d,'fr',0,0)

