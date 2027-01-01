from roll541peak import *
import hashlib,json
S=R/'Audit'
files=[next((T/'rev2').glob('*.blend')),next((R/'Blender').glob('*.blend'))]
z=np.load(T/'roll_guard0.npz')['bounds'][:,:2].astype(int)
sets={'controls':z,'actual':z[(z!=[138,142]).any(1)]}
base=np.load(T/'rollFinalBaseline.npy')
res={'scope':'F000–F171. Edge lengths divided by same edge at own F171. 87 monitored edges include pinned 138–142. 86 edges with at least one free endpoint. Earlier project and new revision use their respective R0937 and H0937 atlases. Neutral changes include the later hood fitting. Excess is the fraction of area whose reference triangle contains an edge with UV over physical length outside [0.5,2].'}
for i,Q in enumerate((base,np.load(T/'rollFinalB1.npy'))):
 Q=Q.astype(float)
 atlas=('R0937','H0937')[i]
 data={'hash':hashlib.sha256(files[i].read_bytes()).hexdigest(),'atlas':atlas}
 tex=np.load(T/('clothUV_'+atlas+'.npz'));u=tex['uv'][g['idx']]*tex['res']/tex['ppm']
 lref=norm(u-np.roll(u,1,axis=1))
 if i:
  assert data['hash'].startswith('970a598f')
  assert np.abs(Q-(np.load(T/'hoodr6.npz')['0937'] + np.load(R/'Tools/fitNeck.npz')['delta'])).max()<.005
 r=norm(Q[:,L]-Q[:,H])[:,ix]/lref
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

