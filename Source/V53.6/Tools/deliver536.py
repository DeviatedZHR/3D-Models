from pathlib import Path
import zipfile,hashlib,json
root=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(fn):return (root/fn).read_bytes()
out=root/'Delivery/基石少女-V53.6-MCP与复核.zip'
paths=('Mapping/V536-MCP.blend Mapping/README.md Tools/inspect536.py Tools/validate536.py Audit/T1.json Audit/U1.json Audit/structure536.json Audit/calf536.json Audit/dim536.json Audit/joints536.json Audit/sections536.json Audit/bones_ref536.json Audit/short4_mapping.json Audit/independent.txt').split()
files={p:blob(p) for p in paths}
for f in ('master536 base536 ctx536 eval536 short4 shortlow coat536 finish937 finish940 seam536 sleeve536b fit536 body536 badge536 badgefix536 calf536 metrics536 bones_ref536 mcp536 views536 sections536 visual536 strain536 review536').split():
 files['Source/Tools/'+f+'.py']=blob('Tools/'+f+'.py')
for f in ['checkpage.ps1','panel536.html']:files['Source/Tools/'+f]=blob('Tools/'+f)
for f in ['short4.npz','body536.npy','pbind536.npy','wear.npy','coat_scope.npy']:files['Source/Temp/'+f]=blob('Temp/'+f)
h={f:sha(data) for f,data in files.items()}
for f in [*root.glob('Delivery/*.png'),*root.glob('Delivery/*.html'),*root.glob('Blender/*.blend')]:h['separate/'+f.name]=sha(f.read_bytes())
assert h['Mapping/V536-MCP.blend']==json.loads(blob('Audit/structure536.json'))[1]['sha256']
files['checksums.json']=json.dumps(h,ensure_ascii=False,indent=1).encode()
with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
 for name,b in files.items():z.writestr(name,b,compress_type=zipfile.ZIP_STORED if name.endswith('blend')else zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(out) as z:assert not z.testzip() and all(z.read(name)==b for name,b in files.items())
print(out,len(files),out.stat().st_size)
