from pathlib import Path
import sys
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parent
tool=root.parents[2]/"Tools"
sys.path.insert(0,str(tool))
import forge
name=tool/"section528.py"; __file__=str(name)
exec(name.read_text(encoding='utf-8-sig').split('def inspect(key)')[0])
sc=scenes['RR2']
ob=next(o for o in sc.objects if o.get('id524',o.get('id523',''))=='Metal')
ob.data=ob.data.copy()
print(forge.dress(ob,3,3))
C.window.scene=sc;sc.frame_set(1);C.view_layer.update()
t,ids,p=gather(sc);w={**t,**p}
np.savez(root/'raw.npz',**w)
print('root',root,ids,[(k,len(v))for k,v in w.items()])
