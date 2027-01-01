from pathlib import Path
import numpy as np,json,sys,hashlib,base64
D=Path(__file__).resolve().parents[1];U=D/'Temp';A=D/'Audit';R=D/'Review';W=D/'Tools'
get=lambda k:json.loads((A/(k+'.json')).read_bytes())
dump=lambda v:json.dumps(v,ensure_ascii=False,separators=(',',':'),allow_nan=False)
def bundle():
 check=get('check11');con=get('contacts');pin=get('build')['B2']['pin']
 assert check['ok'] and check['sha256']==con['sha256']==hashlib.sha256((D/'Blender/V52.11-基石少女.blend').read_bytes()).hexdigest()
 data={};mapped={}
 for k in ['A0','A3','B1','B2','B3','D','X']:
  ref=k in 'DX'
  ob=np.load(U/(('refs'if ref else '')+k+'.npz'));bones={}
  for f,q in zip(ob['frames'],ob['joints']):
   bones[str(f)]=dict(zip(ob['names'].tolist(),np.round(q.astype(float),3).tolist()))
  pt=lambda a:np.array(bones['0'][a])
  lens=[round(np.linalg.norm(pt(a)-pt(b)),2)for a,b in [('shoulderR','shoulderL'),('shoulderL','elbowL'),('elbowL','wristL'),('wristL','fingerL'),('hipR','hipL'),('hipL','kneeL'),('kneeL','ankleL')]]
  lens+=[pt('hipL')[2],pt('kneeL')[2],pt('neck')[2]-pt('hipL')[2],100*lens[1]/(lens[1]+lens[2])]
  extras={}
  if not ref:
   for f,s in con['scenes'][k].items():
    h=s['hits'];bg=s['by_group']
    extras[f]=[h.get('0972/Dress',0),h.get('0973/Dress',0),bg.get('skin_arm',0),bg.get('pin_ribbon',0),bg.get('dress_self',0),h.get('0940/Dress',0),h.get('0972/0972',0)]
   mapped[k]={'names':ob['ids'].tolist(),'points':len(ob['v'][0]),'faces':len(ob['f']),'frameIDs':ob['frames'].tolist(),'triSHA':hashlib.sha256(ob['f'].tobytes()).hexdigest(),'positionSHA':hashlib.sha256(ob['v'].tobytes()).hexdigest(),'rest_changes':check['scenes'][k]['bone_rest'],'weights':check['scenes'][k]['changed']['weights'],'seams':check['scenes'][k]['seam_worst_mm']}
  data[k]=dict(j=bones,m=np.round(lens,3).tolist(),e=get('strain'+k),hits=extras)
 doc=dict(m=data,contact=get('fullhits'),pin=pin,common=get('common'),metrics=get('benchmark')['models'],film=get('film11'),waist={n:w['waist_probe']['clearance'] for n,w in get('sections')['models'].items()},status={k:dict(seam=v['seam_worst_mm'],n=len(v['bone_rest']),w=v['changed']['weights'])for k,v in check['scenes'].items()})
 (D/'Mapping/handoff.json').write_text(dump(dict(source=check['source_sha256'],blend=check['sha256'],units='mm',geometry=mapped,scope='V52.11 study only. Preserve polygon/vertex order, materials and UV. 0943 and 0974 separate seam strips, see seam indices in Audit. Use evaluated surfaces to regenerate rig-space transforms, anchors, collision proxies, contacts, simulation and export data. No runtime, old morph/physics cache, or cross-scene state reuse.')),'utf8')
 (A/'viewer.json').write_text(dump(doc),'utf8')
 return doc
def pack():
 data=bundle()
 pictures={}
 for fol in ['Study','Studio','Sections','Film']:
  for p in sorted((R/fol).glob('*.webp')):
   assert p.stat().st_size>=500 and p.stem not in pictures
   pictures[p.stem]='data:image/webp;base64,'+base64.b64encode(p.read_bytes()).decode('ascii')
 pictures['ref']='data:image/png;base64,'+base64.b64encode((D/'References/ref6.png').read_bytes()).decode('ascii')
 for i,chunk in enumerate((D/'References/video6.b64').read_text().splitlines()):pictures['v'+str(i)]='data:image/png;base64,'+chunk
 expect=[]
 for k in data['m']:
  for f in range(1,171):expect.append(f'{k}-{f}')
  for f in data['m'][k]['j']:
   for a in [0,78]:expect.append(k+'-stress'+f+'_'+str(a))
   expect.append(k+'-pose'+f)
  for a in range(0,360,45):
   for typ in (['clay','wear'] if k in 'DX'else ['clay','wear','body']):expect.append(k+'-'+typ+str(a))
  for typ in (['sh','ax','arm','waist','leg']if k in 'DX'else ['sh','ax','arm','waist','leg','neck','knee','pelvis','pin']):expect.append(k+'-wire'+typ)
  if k in 'DX':continue
  for e in ['match','r45','r90','crown','macro']:expect.append(k+'-pin'+e)
  for e in ['waist','hem','ring','chest','seat']:expect.append(k+'-'+e)
  for f in [1,13,37,85]:expect.append(k+'-detail'+str(f))
 assert not set(expect)-set(pictures),sorted(set(expect)-set(pictures))[:14]
 content=(W/'review11.html').read_text('utf8').replace('/*APP*/',(W/'app11.js').read_text('utf8')).replace('/*DATA*/','const data='+dump(data)+',img='+dump(pictures)+';')
 dest=D/'Delivery/基石少女-V52.11-骨架与衣裙对比.html';dest.write_text(content,'utf8')
 print(len(pictures),len(expect),dest.stat().st_size)
if __name__=='__main__':pack()
