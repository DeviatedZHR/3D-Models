from pathlib import Path
import sys,json,hashlib
base=Path(__file__).resolve().parents[1]
tools=base/'Web'
site=base/'Vendor'
p=Path(sys.argv[1])
out=Path(sys.argv[2])
test=False
def load(f):return f.read_text('utf-8-sig')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
meta=json.loads((p/'web.json').read_bytes())
if not test:assert not meta["debug"] and not meta["preview"]
assert meta['source']==sha(base/'Source/V62/Blender/基石少女-V62-X2.blend')
license='\n\n'.join(x.name+'\n'+load(x) for x in sorted((site/'Credits').iterdir()) if x.is_file() and x.name!='README.md')
shader=load(site/'shading.js');shader=shader[shader.index('const fragmentShader='):]
shader=shader.replace('int t=int(tone.x+.5);','int t=int(tone.x+.5); if(t==16 && gl_FrontFacing) discard;')
shader=shader.replace('+.042*sky*rim','+vec3(.146,.154,.205)*rim').replace('vec3(.555,.568,.723)','vec3(.58,.585,.711)')
shader=shader.replace('vec3(.776,.778,.785)+vec3(.239,.202,.185)','vec3(.771,.762,.764)+vec3(.24,.199,.191)')
shader=shader.replace('vec3(.052,.037,.079)','vec3(.064,.057,.094)')
shader=shader.replace('c*=1.-.044*(1.-flow)*(1.-nv);','''c*=1.-.073*(1.-flow)*(1.-nv);
   float edge=pow(1.-nv,2.)*smoothstep(1.431,1.69,original.z);
   float sheen=bell(original.z-1.608-.027*n.z+.004*flow,2080.);
   c+=vec3(.18,.15,.135)*edge+.053*sheen*(.45+.55*flow);
   c*=vec3(.99,.979,.955)*(.901+.073*lit+.026*side);''')
shader=shader.replace('c=base*shade*(.994+thread)','c=base*shade*vec3(.81,.785,.869)*(.994+thread)').replace('vec3(.112,.165,.374)','vec3(.097,.135,.302)')
shader=shader.replace('c*=mix(.948,1.,side);','c*=mix(.912,1.,side); c*=mix(vec3(1.),vec3(.76,.63,.66),smoothstep(1.411,1.466,original.z)*smoothstep(-.034,-.019,original.y));')
shader=shader.replace('c+=rim*vec3(.024,.014,.026);','c+=rim*vec3(.024,.014,.026); c*=1.-vec3(.007,.023,.03)*bell(original.z-1.50,1700.);')
shader=shader.replace("void main(){",load(tools/'light67.glsl')+"\nvoid main(){").replace(' gl_FragColor=',load(tools/'finish67.glsl')+'\n gl_FragColor=')
license+='\n'+load(tools/'credits.txt')
modules=['palm65','inner65','cloth66','panels66','thickness66','layers70','wrist70','body70','contact71','strain71','separate71','state','secondary','mount','dress63','silk63','arm63','playback','stage65','encounter']
code='\n'.join(load(tools/(f+'.js'))for f in modules)
code='/*worker71:start*/'+code.replace('async function encounter(){','/*worker71:end*/'+load(tools/'live71.js')+'\nasync function encounter(){',1)
pre,post=load(tools/'encounter.html').split('<!--bundle-->')
with out.open('xb') as fp:
 def write(s):fp.write(s.encode('utf8'))
 def script(txt):write('<script>\n'+txt.replace('</script','<\\/script')+'\n</script>\n')
 def blob(k,f):
  write('<script type="application/octet-stream" id="'+k+'">')
  fp.write((p/f).read_bytes());write('</script>\n')
 write(pre)
 write('<script type="text/plain" id="credits">© 2022 Bandai Namco Research Inc. All Rights Reserved.\nhttps://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset\ndataset-2_wave-both-hands_normal_001.bvh · 右肩与手臂，重定时、重定向和姿势调整。CC BY-NC 4.0\n'+license.replace('</script','<\\/script')+'</script>')
 script(load(site/'data/three.js'));script(load(site/'data/silk.js'))
 blob('mesh','mesh.dat')
 for lo,n,l in meta['blocks']:
  assert (p/f'b{lo}.dat').stat().st_size==l;blob('b'+str(lo),f'b{lo}.dat')
 script("const meta="+load(p/'web.json')+";\n"+shader+"\n"+code)
 write(post)
