from roll541peak import *
import hashlib,json
S=R/'Audit'
files=[next((T/'rev2').glob('*.blend')),next((R/'Blender').glob('*.blend'))]
z=np.load(T/'roll_guard0.npz')['bounds'][:,:2].astype(int)
sets={'controls':z,'actual':z[(z!=[138,142]).any(1)]}
base=np.load(T/'rollFinalBaseline.npy') if (T/'rollFinalBaseline.npy').exists()else V
res={'scope':'F000–F171. Edge lengths divided by same edge at F171. 87 monitored edges include pinned 138–142. 86 edges with at least one free endpoint. No changes to F171.'}
for i,Q in enumerate((base,np.load(T/'rollFinalB1.npy'))):
 Q=Q.astype(float)
 data={'hash':hashlib.sha256(files[i].read_bytes()).hexdigest()}
 r=norm(Q[:,L]-Q[:,H])[:,ix]/length
 bad=((r.max(2)>2)|(r.min(2)<.5))
 pct=(bad*area(Q)).sum(1)/area(Q).sum(1)*100
 data['bad_pct_F130']=float(pct[130]);data['bad_pct_max']=float(pct.max())
 data['uv_over_length']=[float(1/r.max()),float(1/r.min())]
 for key,W in sets.items():
  d=norm(Q[:,W[:,0]]-Q[:,W[:,1]]);r=d/d[171]
  j,k=np.unravel_index(np.argmax(r),r.shape)
  n=np.flatnonzero((W==[352,395]).all(1))[0]
  data[key]={'count':len(W),'peak':float(r.max()),'peak_frame':int(j),'peak_edge':W[k].tolist(),'F037_P95':float(np.percentile(r[37],95)),'F026_352_395':float(r[26,n]),'F026_352_395_mm':float(d[26,n]),'F171_352_395_mm':float(d[171,n])}
 data['max_delta']=float(norm(Q-base).max())
 data['F171_delta']=float(norm(Q[171]-base[171]).max())
 print(data,flush=True)
 res['guard' if i else 'pre_guard']=data
(S/'collarGuard.json').write_text(json.dumps(res,indent=2),'utf8')
