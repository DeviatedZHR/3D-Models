from pathlib import Path
import hashlib,zipfile,json
r=Path(__file__).resolve().parents[1];dest=r/'Delivery/基石少女-V53.3-工程与预览工具.zip'
fs=[r/'Start-V53.3.cmd',r/'Compare-V53.3.cmd',r/'README.md',*sorted((r/'Blender').glob('*.blend')),*sorted((r/'Blender').glob('*.glb')),*sorted((r/'Delivery').glob('*.png')),*sorted((r/'Delivery').glob('*.mp4')),*sorted((r/'Delivery').glob('*.html')),*sorted((r/'Audit').glob('*.*')),*sorted((r/'Mapping').glob('*.*')),*sorted((r/'Weave').glob('*.*')),*sorted((r/'Tools').glob('*.*'))]
assert (r/'Blender/V53.3-F171-MCP.glb').stat().st_size>0
def name(f):return f.relative_to(r).as_posix()
manifest={name(f):hashlib.sha256(f.read_bytes()).hexdigest()for f in fs}
assert manifest['Blender/V53.3-基石少女.blend']==json.loads((r/'Audit/check533.json').read_bytes())['sha256']
with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=2)as z:
 for f in fs:z.write(f,name(f),compress_type=zipfile.ZIP_STORED if f.suffix in ('.blend','.mp4')else zipfile.ZIP_DEFLATED)
 z.writestr('SHA256.json',json.dumps(manifest,ensure_ascii=False,indent=2))
with zipfile.ZipFile(dest)as z:
 for m,v in manifest.items():assert hashlib.sha256(z.read(m)).hexdigest()==v
print(len(fs),dest.stat().st_size)
