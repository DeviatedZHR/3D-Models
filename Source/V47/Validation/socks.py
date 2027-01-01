"""Subdivide the foot and garment crossing lines by anatomical location."""
from motion import *
import layers
from geometry import evaluate
def bands(z,q):
    t=z['collision'][0]
    objs=z['obj'][t[:,0]]
    p=np.vstack([z['p'],q[0]])
    center=q[0][q[3]].mean(1)
    r=tag_faces(q[3],q[4])
    mask=objs>=935
    mats=[935,936,937,938,939,940,941,942,944,946,959,960,961,962,963,964]
    labels=np.zeros(len(q[3]),'i')
    labels[np.isin(r,[4,5])]=1
    labels[np.isin(r,[6,7])]=2
    labels[(r==8)|(r==9)]=3
    labels[(r==12)|(r==13)]=4
    labels[(r==14)|(r==15)]=5
    labels[(labels==4)&(center[:,2]>420)]=6
    labels[(labels==4)&(center[:,2]<200)]=7
    labels[(labels==5)&(center[:,2]<90)]=8
    labels[(r==10)|(r==11)|(r==3)]=9
    keep=~np.isin(objs,removed)
    T=np.vstack((t[keep],q[3]+len(z['p']))).astype('i')
    label=np.r_[np.where(np.isin(objs[keep],mats),objs[keep],0),labels]
    rows,nodes,roots=build_forest(p,T,label)
    y=z['collision'][4];a=z['collision'][5]
    name=['x','arm','fore','hand','shin','instep','sockRim','ankle','sole','thigh']
    pairs=[];lines=[]
    for j in range(1,len(name)):
        for k in mats:
            if (j<=3)!=(k<=946):continue
            pairs.append([roots[j],roots[k],len(lines),0,0,0,0])
            lines.append(name[j]+str(k))
    return (T[rows],nodes,np.array(pairs,'i'),np.ones(len(T),bool),y,a,np.empty(0,'i'),len(lines)),lines
if __name__=='__main__':
    z=model.load()
    root=Q/'Anatomy'
    q,files,ranges=surfaces(root)
    config,names=bands(z,q)
    for key in sys.argv[1:] or ['seat']:
        clip=clips()[key]
        anim,parts,tracks,source,info=get_motion(z,clip)
        m=matrices(anim)
        d=deltas(root,key,ranges,len(m))
        def frame(i):
            v=skin(fit(z['p'],parts,i),z['ids'],z['w'],m[i])
            model.apply(v,tracks.get(i,[]))
            b=shape(skin(q[0],q[1],q[2],m[i]),d,i)
            return evaluate(np.vstack([v,b]),*config)
        with ThreadPoolExecutor(6)as pool:res=list(pool.map(frame,range(len(m))))
        geom,vis=map(np.array,zip(*res))
        dst=P/'Trial';dst.mkdir(exist_ok=True)
        np.savez_compressed(dst/(key+'-socks.npz'),geo=geom,vis=vis,labels=names)
        for j,n in enumerate(names):
            m=geom[:,j,0]>0
            if not m.any():continue
            a=vis[:,j,:,0].max(1)
            print(n,int(m.sum()),int((a>=12).sum()),round(geom[:,j,1].max(),1),round(a.max(),1),int(a.argmax()+1))

