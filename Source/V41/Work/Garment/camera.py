from pathlib import Path
import json,numpy as np
p=Path(__file__).resolve().parents[2]/'Review/garment'
v={1:(0,0,.87,1.95,0,2),750:(.07,0,1.32,1.20,17,2),915:(0,.085,.75,.93,-26,10),928:(0,.085,.725,.94,-26,10),1000:(0,.02,.772,.915,9,10),1057:(0,.015,.77,.94,-23,10),1058:(0,.015,.77,.94,-23,10),1065:(0,.015,.77,.94,-23,10),1082:(0,0,.806,.84,-43,9),1192:(.057509201848822376,-3.803572459254941,.824,.925,-46,9),1344:(0,0,.865,2.30,24,2)}
q={}
for f,(x,y,z,scale,a,b) in v.items():
 t=np.array([x,y,z]);a,b=np.radians([a,b])
 rd=np.array([np.sin(a),-np.cos(a),0]);u=-rd*np.sin(b)+[0,0,np.cos(b)]
 pos=t+2.7*(rd*np.cos(b)+[0,0,np.sin(b)])
 q[str(f)]={'position':pos.tolist(),'target':t.tolist(),'up':u.tolist(),'height_m':scale,'width':832,'height':832,'ortho_scale':scale,'master':f!=1344}
(p/'camera.json').write_text(json.dumps(q,indent=1),'utf8')
