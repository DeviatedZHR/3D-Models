from pathlib import Path
R=Path(__file__).resolve().parents[1]/'Physics/engine'
def patch(file,x,y):
 p=R/file;t=p.read_text('utf-8-sig')
 if y in t:return
 assert x in t
 p.write_text(t.replace(x,y),encoding='utf8')
patch('build.py',' seat.form_seat(j,L,m,P)',' seat.form_seat(j,L,m,P)\n from .seam50 import protect\n protect(P)')
patch('contact.py'," mark('hair_hood')"," mark('hair_hood')\n from .seam50 import finish\n finish(L,cv)")
patch('legacy48.py',' R,B=build.matrices(anim)',' from .seam50 import inherit,protect,pairs\n blocks=list(inherit(blocks))\n R,B=build.matrices(anim)')
patch('legacy48.py','    m=(ids>=s.start)&(ids<s.stop)','    m=(ids>=s.start)&(ids<s.stop)&~np.isin(ids,pairs[:,0])')
patch('legacy48.py'," build.packet('pose',X,out"," protect(out)\n build.packet('pose',X,out")
patch('../solve.py',"files = [MODEL / 'character-static.glb.gz'", "files = [ROOT/'Rig/seams50.json', ROOT/'Rig/ease50.npz', MODEL / 'character-static.glb.gz'")


