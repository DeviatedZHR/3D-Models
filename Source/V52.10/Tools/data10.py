from pathlib import Path
import numpy as np,json,sys,hashlib,base64
D=Path(__file__).resolve().parents[1];U=D/'Temp';A=D/'Audit';R=D/'Review'
get=lambda k:json.loads((A/(k+'.json')).read_bytes())
dump=lambda v:json.dumps(v,ensure_ascii=False,separators=(',',':'),allow_nan=False)
def bundle():
 check=get('check10');con=get('contacts');ctl=get('controlled');pin=get('build')['A1']['pin']
 assert check['ok'] and check['sha256']==con['sha256']==hashlib.sha256((D/'Blender/V52.10-基石少女.blend').read_bytes()).hexdigest()
 data={};mapped={}
 for k in ['A0','A1','A2','A3','D','X']:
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
    extras[f]=[h.get('0972/Dress',0),bg.get('skin_arm',0),bg.get('pin_ribbon',0),bg.get('dress_self',0),sum(h.get(y+'/'+z,0)for y in ['0010','0538','0539'] for z in ['0935','0936','0938','0939','0941','0942','0955','0956'])]
   mapped[k]={'names':ob['ids'].tolist(),'points':len(ob['v'][0]),'faces':len(ob['f']),'frameIDs':ob['frames'].tolist(),'triSHA':hashlib.sha256(ob['f'].tobytes()).hexdigest(),'positionSHA':hashlib.sha256(ob['v'].tobytes()).hexdigest()}
  data[k]=dict(j=bones,m=np.round(lens,3).tolist(),e=get('strain'+k),hits=extras,ctl=ctl.get(k))
 doc=dict(m=data,pin=pin,common=get('common'))
 (D/'Mapping/handoff.json').write_text(dump(dict(source=check['source_sha256'],blend=check['sha256'],units='mm',geometry=mapped,scope='Proportion studies only. Preserve polygon/vertex order, materials and UV. Use evaluated surfaces to regenerate rig-space transforms, garment anchors, physics contacts and export data. No runtime or old cache reuse.')),'utf8')
 (A/'viewer.json').write_text(dump(doc),'utf8')
 return doc
def pack(draft=False):
 data=bundle()
 def tag(mime,b):return 'data:image/'+mime+';base64,'+base64.b64encode(b).decode('ascii')
 pictures={}
 for fol in ['Study','Studio']:
  for p in sorted((R/fol).glob('*.webp')):
   assert p.stat().st_size>=900
   pictures[p.stem]=tag('webp',p.read_bytes())
 pictures['ref']=tag('png',(D/'References/ref6.png').read_bytes())
 for i,chunk in enumerate((D/'References/video6.b64').read_text().splitlines()):pictures['v'+str(i)]='data:image/png;base64,'+chunk
 expect=[]
 for k in data['m']:
  for f in data['m'][k]['j']:
   for a in [0,78]:expect.append(k+'-stress'+f+'_'+str(a))
   expect.append(k+'-pose'+f)
  for a in range(0,360,45):
   for typ in (['clay','wear'] if k in 'DX'else ['clay','wear','body']):expect.append(k+'-'+typ+str(a))
  for typ in (['sh','ax','arm','waist','leg']if k in 'DX'else ['sh','ax','arm','waist','leg','neck','knee','pelvis','pin']):expect.append(k+'-wire'+typ)
  if k in 'DX':continue
  for e in ['match','r45','r90','crown','macro']:expect.append(k+'-pin'+e)
  for f in [0,120,130,140,150,160]:expect.append(k+'-bare'+str(f))
  for f in [1,37]:
   for n in ['same','solved']:expect.append(k+'-'+n+str(f))
  for f in [1,13,37,85]:expect.append(k+'-detail'+str(f))
 for n in expect:
  if n not in pictures:
   assert draft,n
   pictures[n]=pictures.get('A0-'+n.split('-')[1],pictures['A0-clay0'])
 html=(D/'Tools/review10.html').read_text('utf8').replace('/*PACK*/','const data='+dump(data)+',img='+dump(pictures)+';').replace('/*APP*/',(D/'Tools/app10.js').read_text('utf8'))
 out=U/'draft.html'if draft else D/'Delivery/基石少女-V52.10-全身选型与变形对比.html'
 out.write_text(html,'utf8')
 print(out,len(pictures),len(expect),out.stat().st_size)
if __name__=='__main__':
 if 'data'in sys.argv:bundle()
 else:pack('draft'in sys.argv)
