"""F171 read-only camera measurements. Run in V54.1 with python -B Tools/chestDiagReport.py [candidate.npz] [tag].
Candidate data uses 0940 evaluated millimetre coordinates in p[n,3] and optionally f[n,3].
"""
from chestDiagView import *
def rows(v):
 out=[]
 for i,j,k in [[254,259,273],[270,272,277],[271,274,277],[275,279,317]]:
  a,b,c=v[[i,j,k]]
  ang=np.degrees(np.arccos(np.clip(unit(b-a)@unit(c-b),-1,1)))
  gap=norm(np.cross(b-a,unit(c-a)))
  off=b-a-unit(c-a)*((b-a)@unit(c-a))
  out.append(dict(row=[i,j,k],turn_deg=round(float(ang),4),chord_mm=round(float(gap),4),outward_mm=off.round(3).tolist()))
 return out
def main_report(v,g,tag):
 a=np.load(T/'chestDiagfit1.npy')
 vv=p.copy()
 ix=np.where(names[ids]=='0940')[0]
 assert g.shape==f[ix].shape and np.array_equal(g,f[ix]-f[ix].min())
 j0=f[ix].min()
 vv[j0:j0+len(v)]=v
 z,fi=draw(project(vv,a)-.5,f,labels,602,449)
 vis=shown(z)
 pg=[(225,136),(248,153),(253,198),(264,214),(260,243),(201,278),(174,277),(174,222),(169,199),(183,173)]
 roi=Image.new('L',(602,449));ImageDraw.Draw(roi).polygon(pg,255)
 mask=np.asarray(roi)>0
 out={'geometry_input':tag,'original_sha':str(G['sha']),'camera':'Estimated from image silhouette, F171. Approximate orthographic az 58.12 deg, el 20.76 deg, center [131.085,-41.898,1277.378] mm, width 356.145 mm. Numerical reprojection uses fitted residual perspective term, local camera parameter k at scale 1000.','transform':a.tolist(),'frame_size':[602,449],'polygon':pg,'counts':{k:int(np.sum(mask&(vis==j))) for j,k in enumerate(globals()['main'])if np.sum(mask&(vis==j))},'rows':rows(v),'notes':'row turn angle and offset relative to the chord between two reference vertices. Rows are not parallel, not horizontal slices. Do not force turns to zero. Distances use nearest triangle on the white dress and 0972, mm.'}
 G0,G1,G2=v[g].transpose(1,0,2);normals=unit(np.cross(G1-G0,G2-G0))
 out['edge_face_angles_deg']={}
 for i,j in [[254,255],[254,259],[259,255],[259,272],[272,274],[274,279],[279,281]]:
  sel=np.isin(g,[i,j]).sum(1)==2;A,B=normals[sel]
  out['edge_face_angles_deg'][f'{i}-{j}']=round(float(np.degrees(np.arccos(np.clip(A@B,-1,1)))),4)
 inds=[248,251,252,253,254,255,259,270,271,272,273,274,275,277,279,281,317,319]
 pts=v[inds];q=project(pts,a);d0=norm(nn('Dress',pts)[0]-pts);d1=norm(nn('0972',pts)[0]-pts)
 out['vertices']={}
 for t,i in enumerate(inds):
  out['vertices'][i]={'xyz_mm':v[i].round(4).tolist(),'xy':q[t,:2].round(2).tolist(),'Dress':round(float(d0[t]),3),'0972':round(float(d1[t]),3)}
 (T/f'chestDiagReport{tag}.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf8')
 print(out['counts'],out['rows'])
 if tag=='6d16':
  img=Image.open(T/'refNeck/image.png').convert('RGB').crop((126,98,336,302)).resize((840,816),Image.Resampling.LANCZOS)
  d=ImageDraw.Draw(img)
  font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',20)
  for row in out['rows']:
   pts=[(q[inds.index(j),:2]-[126,98])*4 for j in row['row']]
   d.line([tuple(t)for t in pts],fill='#fffa8a',width=3)
  for t,i in enumerate(inds):
   x,y=(q[t,:2]-[126,98])*4
   d.ellipse([x-5,y-5,x+5,y+5],fill='white')
   d.text((x+4,y-21),str(i),'white',font,stroke_width=2,stroke_fill='#142534')
  img.save(T/'chestDiagPoints.png')
if __name__=='__main__':
 v,g=geo('0940')
 if len(sys.argv)>1:
  w=np.load(sys.argv[1]);v=w['p']
  if 'f'in w:g=w['f']
 main_report(v,g,sys.argv[2]if len(sys.argv)>2 else '6d16')
