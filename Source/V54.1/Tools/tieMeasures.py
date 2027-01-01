from tieData import *
def stat(a):return [round(float(t),6)for t in np.percentile(a,[0,50,100])]
def calc(tag):
 q=np.load(T/f'tieAction{tag}.npz')
 z=q['Metalp'][:,::30].astype('d');zz=z.mean(1);u,_,r=np.linalg.svd((z-zz[:,None,:]).transpose(0,2,1)@(z[171]-zz[171]));rot=u@r
 out={'source_sha':q['sha'].item(),'scope':tag}
 vals=[]
 for k in ['0948','0949']:
  x=fl((q[k+'p']-zz[:,None,:])@rot+zz[171])
  f=q[k+'f'];e=np.unique(np.sort(np.vstack([f[:,[i,(i+1)%3]]for i in range(3)]),axis=1),axis=0)
  rows=[]
  for j in range(172):
   a=x[j,e[:,0]];b=x[j,e[:,1]]
   m=a[:,1]*b[:,1]<0
   h=a[m]+(b[m]-a[m])*(a[m,1]/(a[m,1]-b[m,1]))[:,None]
   lo=h.min(0);hi=h.max(0)
   rows.append([lo[0],hi[0],(hi[0]+lo[0])*.5,lo[2],hi[2]])
  rows=np.array(rows);vals.append(rows[:,2])
  out[k]={'f171':rows[171].round(5).tolist(),'x_mid_min_median_max':stat(rows[:,2])}
 out['paired_center_min_median_max']=stat(np.mean(vals,axis=0));out['paired_center_max_absolute']=float(np.abs(np.mean(vals,axis=0)).max())
 rows=json.loads((T/f'tieAction{tag}.json').read_text());out['frames']=len(rows)
 out['metal_intersections']=stat([sum(v for key,v in r.items()if key.endswith((':Metal',':Pin',':Seat')))for r in rows])
 out['white_intersections']=stat([r['0948:0949']for r in rows])
 return out
if __name__=='__main__':
 r={'method':'Local metal frame F171 origin (0,-141,1316) mm, x right, u=(0,.7,.71414284) up in clasp frame, w=(0,-.71414284,.7) outward. Project after rigid registration on metal support and intersect each white ribbon at u=0. Fields F171 [min X, max X, midpoint X, min W, max W] in mm. Pair center is mean of midpoints. Intersections per integer frame.','base':calc('base'),'trial':calc(sys.argv[1]if len(sys.argv)>1 else 'trial')}
 print(json.dumps(r,indent=1));(T/'tieMeasures.json').write_text(json.dumps(r,indent=1))
