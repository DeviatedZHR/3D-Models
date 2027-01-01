from pathlib import Path
root0=Path(__file__).resolve().parents[1]
exec((root0/'Tools/base.py').read_text('utf8'))
for k in ('mesh','xpbd','rig_physics'):exec(tool(k))
exec(tool('stance'))
src_text=tool('takes')
if 'correct_stance(' not in src_text:
    src_text=src_text.replace("   label={'arrival':","   d=correct_stance(d,rig)\n   label={'arrival':")
exec(src_text.replace("base/'Tools'/(kind+'.npz')","base/'Temp'/('idstride2-'+kind+'.npz')"))
sample(354)
order,clips=perform(['loop'])
physics(order,clips)
sample(354)
m=evaluate(get('0972'))
t=surface('0972')[1]
group=[max(((g.weight,m.vertex_groups[g.group].name) for g in v.groups if m.vertex_groups[g.group].name.startswith('DEF-')),default=(0,'?'))[1] for v in m.data.vertices]
def calf(side):
 mask=np.array([x.endswith('.'+side) and x.startswith(('DEF-Knee','DEF-Foot')) for x in group])
 return t[mask[t].sum(1)>=2]
tl,tr=map(calf,'LR')
for f in range(1900,1996):
 sample(f)
 p=surface('0972')[0]
 u=bvh(p,tl);w=bvh(p,tr)
 n=len(u.overlap(w))
 gaps=[min(nearest(p[np.unique(t)],tree))for t,tree in [(tl,w),(tr,u)]]
 out=[]
 for k in ('Dress','0940'):
  a,b=surface(k);pairs=bvh(a,b).overlap(bvh(p,t));out.append(len(pairs))
  if pairs:
   ii,jj=np.array(pairs).T; ids=np.unique(b[ii])
   rr=np.array([u.vector for u in evaluate(get(k)).data.attributes['P1_garment'].data])
   print('CONTACT',f-1900,k,len(ii),'body',sorted(set(group[h] for h in t[jj].ravel()))[:5],'rest',coords(rr[ids].mean(0)),'pose',coords(a[ids].mean(0)),flush=True)
 out.append(len(bvh(*surface('Dress')).overlap(bvh(*surface('0940')))))
 if any(out) or n:print('actual',f,n,round(1000*min(gaps),3),out,flush=True)
