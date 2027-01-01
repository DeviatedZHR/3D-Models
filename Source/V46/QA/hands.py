"""Independent palm-to-thigh depth estimate on unchanged body vertices.
Use the same six parity directions as V45, only if a non-coplanar hit exists."""
from groups import *
from geometry import evaluate,skin
from concurrent.futures import ThreadPoolExecutor
import csv
def prepare(z):
    T,n,pairs,allow,eyes,axes,idx,g=z['collision']
    pp=pairs[pairs[:,2]==3].copy()
    query=[]
    for i,row in enumerate(pp):
        side=844 if i<2 else 848
        ix=z['hand'][z['obj'][z['hand']]==side]
        # direction reversed: look for a hand point inside the whole thigh or shorts mesh
        row[0],row[1]=int(row[1]),int(row[0])
        row[2:]=i,0,1,len(query),len(query)+len(ix)
        query.extend(ix)
    return T,n,pp,allow,np.empty((0,3)),axes,np.array(query,'i'),4
def one(c,z,pack):
    select(c,'raw')
    matrices=model.matrices(c,z)
    baseline=dict(np.load(P/'raw'/(c['id']+'-details.npz')))
    def frame(i):
        v=skin(z['p'],z['ids'],z['w'],matrices[i])
        counts,_=evaluate(v,*pack)
        return [counts[j,3] if baseline[k+'_pairs'][i] else 0. for j,k in enumerate(['RH849','RH850','LH849','LH850'])]
    with ThreadPoolExecutor(max_workers=6)as pool:
        arr=np.array(list(pool.map(frame,range(c['frames']))))
    print(c['id'],arr.max(0).round(2),arr[116].round(2)if len(arr)>=117 else '',flush=True)
    return arr
if __name__=='__main__':
    z=model.load();pack=prepare(z)
    with (P/'hand_depth.csv').open('w',encoding='utf-8-sig',newline='')as fp:
        out=csv.writer(fp)
        out.writerow(['id','F','RH849_mm','RH850_mm','LH849_mm','LH850_mm'])
        for c in main+extra:
            data=one(c,z,pack)
            for i,r in enumerate(data):out.writerow([c['id'],i+1,*r.round(6)])

