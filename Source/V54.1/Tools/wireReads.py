from pathlib import Path
import sys,builtins,os,runpy,json
T=Path(__file__).resolve().parents[1]/'Temp'
R=T.parent.parent
seen=set();denied=[]
def audit(op,args):
 if op=='open'and isinstance(args[0],(str,bytes,os.PathLike)):
  p=os.path.normpath(os.path.abspath(os.fsdecode(args[0]))).replace('\\','/')
  if p.casefold().startswith('d:/model/'):
   if args[2]&(os.O_WRONLY|os.O_RDWR|os.O_TRUNC|os.O_CREAT):
    denied.append(p);raise PermissionError('read-only inspection')
   seen.add(p[9:])
sys.path.insert(0,str(T.parent/'Tools'))
sys.dont_write_bytecode=True
if 'bpy'in sys.modules:
 import bpy
 sys.addaudithook(audit)
 import base541
 print(json.dumps(dict(loaded=sorted(set(str(Path(x.__file__).resolve().relative_to(R).as_posix())for x in tuple(sys.modules.values()) if getattr(x,'__file__',None) and str(x.__file__).replace('\\','/').lower().startswith('d:/model/'))),opened=sorted(seen),blocked=denied),ensure_ascii=False))
else:
 sys.addaudithook(audit)
 script=str(T.parent/'Tools/gl541.py')
 sys.argv=[script,'--check','final541','upper16','cross16','sitting16']
 try:runpy.run_path(script,run_name='__main__')
 finally:print(json.dumps(dict(opened=sorted(seen),blocked=denied),ensure_ascii=False))

