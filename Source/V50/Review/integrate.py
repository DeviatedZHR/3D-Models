"""Apply source-level V50 edits only, preserving original route names for V49-compatible clips.
Run once against a freshly copied V49 Runtime with Garments.js installed.
"""
from pathlib import Path
import json
base=Path(__file__).resolve().parents[1]/'Runtime'
def patch(part,*pairs):
    file=base/part
    s=file.read_text('utf-8')
    for a,b in pairs:
        if a not in s:raise ValueError(f'missing {part}: {a}')
        s=s.replace(a,b)
    file.write_text(s,'utf-8')
patch('src/CharacterRenderer.js',("import {Anatomy}", "import {Garments} from './Garments.js'\nimport {Anatomy}"),
    ("archive,overlay,patch]=await","archive,overlay,panels,patch]=await"),
    ("'legacy-overlay.gz'),classic", "'legacy-overlay.gz'),classic?null:part('garments50.json'),classic"),
    ("this.data.V=null", "if(panels){this.garments=new Garments(this,panels);this.baseBytes+=this.garments.bytes}\n   this.data.V=null"),
    ("this.bytes=4*n+M.byteLength;", "this.bytes=4*n+M.byteLength+(this.garments?.stitch(this.delta,this.data.rigData.changed)||0);"),
    ("this.animMs=performance.now()-before", "if(this.garments)this.bytes+=this.garments.stitch(this.geo.attributes.response)\n   this.animMs=performance.now()-before"),
    ("this.renderer.render(this.scene", "if(this.garments)this.bytes+=this.garments.render(M)\n   this.renderer.render(this.scene"),
    ("return {support:", "return {garments:this.garments?.stats(),support:"),
    ("dispose(){this.support?.dispose()", "dispose(){this.garments?.dispose();this.garments=null;this.support?.dispose()"),
    ("V48 lab","V50 lab"))
patch("src/CharacterLoader.js",("V48 lab","V50 lab"),("V48 GLB","V50 GLB"))
patch("src/CharacterMaterial.js",("const tr=d.kind===9;", """const tr=d.kind===9;
    // K54 is untextured. Its K19 neighbours keep their own UV paint, with the
    // highlight component matched to K10 rather than a change in exposure.
    if(d.slot===54)d={...d,base:[.0144438,.0307134,.1499598,1]}
    if(d.slot===19)d={...d,params:[...d.params.slice(0,3),.042],effects:[.028,d.effects[1]]}"""))
patch("src/Anatomy.js",("function areaNormals(","export function areaNormals("),
  ("return {active,archived,removed,owner}", """// Secondary review draw list. Preserve head, hair and face, collar and inner
 // dress. The independent body, shorts and fitted lining are rendered separately.
 const lining=[]
 const keep=new Uint8Array(n)
 for(const [name,[a,m]] of Object.entries(objs)){
   const id=Number(name.slice(-4))
   if(id<559||id===946||id===947)keep.fill(1,a,a+m)
 }
 for(const {start,count,materialIndex}of active){
   let group
   for(let i=start;i<start+count;i+=3){
     if(!keep[slots[i]])continue
     if(!group||group.start+group.count!==i){group={start:i,count:0,materialIndex};lining.push(group)}
     group.count+=3
   }
 }
 return {active,archived,removed,owner,lining}"""),
  ("['body','under','full']", "['body','under','lining','full']"),
  ("this.k.mesh.visible=layer==='full'","const dressed=layer==='full'||layer==='lining'\n   this.k.mesh.visible=dressed"),
  ("this.filter.archived:this.filter.active","this.filter.archived:layer==='lining'?this.filter.lining:this.filter.active"),
  ("enabled&&!reference,layer!=='full'", "enabled&&!reference,!dressed"), ("enabled&&!reference&&layer!=='body',layer!=='full'","enabled&&!reference&&layer!=='body',!dressed"))
patch('src/lab.js',("['body','under','full']","['body','under','lining','full']"),
  ("layer==='full'?'按真实深度绘制。","layer==='lining'?'保留白裙、立领、贴身里布与身体。头发和双臂仍会自然遮挡。':layer==='full'?'按真实深度绘制。"),
  ("layer==='full'?{layer,joint","['full','lining'].includes(layer)?{layer,joint"),
  ("labParams.get('layer')!=='full'","!['full','lining'].includes(labParams.get('layer'))"))
patch("lab.css",("grid-template-columns:1fr 1.2fr 1.2fr","grid-template-columns:repeat(2,1fr)"))
for file in list(base.glob('*.html'))+[base/'serve.py']:
 s=file.read_text('utf-8').replace('V49','V50').replace('49</small>', '50</small>').replace(' / 49',' / 50').replace('KEYSTONE 49','KEYSTONE 50').replace('钴蓝外衣','深蓝外衣').replace('<button data-state="full">','<button data-state="lining">白色内搭</button><button data-state="full">').replace('<h3>历史动作</h3>','<h3>历史动作</h3><a href="index.html?frame=749">F749 · 挥手检查 ↗</a>')
 file.write_text(s,'utf-8')
patch('src/main.js',('const pick=f=>{','const pick=f=>{'), ("function interactive(){", """if(urlFlags.has('frame')){
   const f=Number(urlFlags.get('frame'))
   if(Number.isFinite(f)&&f>=minFrame&&f<=maxFrame){pick(f);ui('#panel').click()}
 }
 function interactive(){"""))
route=base/'routes.json'
d=json.loads(route.read_text('utf-8'));d['garments50.json']='Model/Web/garments50.json';route.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n','utf-8')

