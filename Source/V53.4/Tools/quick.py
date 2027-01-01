from fastview import *
d=np.load(ROOT/'Temp/result.npz')
p=d['p'].astype('f');F=d['f'].astype('i');tag=d['tag']
if __name__=='__main__':
 for i,a in enumerate([0,36,90,142,180]):
  r.save(r.render(p,F,a,1480,800,1100,(0,-25,720),'clay',aa=2),'full'+str(i),96)
 r.save(r.render(p,F,0,1480,800,1100,(0,-25,720),'clay',facecolors=np.where(tag[:,None]>0,[58,176,164],[200,204,212]),aa=2),'map',96)
