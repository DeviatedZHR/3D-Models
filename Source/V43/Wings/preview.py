from pathlib import Path
import json,base64,html,sys
here=Path(__file__).resolve().parent
sys.dont_write_bytecode=True;sys.path.insert(0,str(here.parents[1]/'V42/Work'))
import bundle
bundle.p=here;bundle.site=here.parent/'Site'
def compile_preview():
    # Keep V42 shader and renderer baselines separate; only KFW and materials change.
    bundle.q=here.parents[1]/'V42/Site/src'
    src=bundle.code()
    if 'function installWings' not in src:src=(here/'WingFlow.js').read_text('utf8').replace('export ','')+'\n'+src
    src=src.replace('this.data.V=null',"this.sortBundles=installWings(geo,m,await(await fetch(new URL('wings.bin',base))).arrayBuffer());this.data.V=null").replace('this.sortWings(m,M,c)','this.sortBundles(M,c,m)')
    fragment=(bundle.q/'character.frag.glsl').read_text('utf8')
    fragment=fragment.replace('vec4 evaluate(', (here/'WingFlow.glsl').read_text('utf8')+'\nvec4 evaluate(')
    a,b=fragment.index('float pulse='),fragment.index('} else if(kind==6.)')
    fragment=fragment[:a]+'vec4 wing=wingFlow(i.uv,n,V,L);return vec4(saturate(wing.rgb*tune.y),wing.a);\n    '+fragment[b:]
    files=bundle.payload(['wings.bin'])
    files['character.frag.glsl']=base64.b64encode(fragment.encode()).decode()
    body=src+"""
const c=document.querySelector('canvas'),ctl=new AbortController()
const k=new CharacterRenderer(c,{capture:true}),base=new URL('./assets/',location.href)
const r=await loadCharacter({base});await k.attach(r,base,ctl.signal,'normal')
const result={};k.size(768,930)
for (const [id,yaw,pitch,bg] of [['ribbon',2.84488668075,.025,null],['oblique',4.135,.43,0xe6ebf6],['dark',2.84488668,.025,0x121a2c]]) {
 if(bg!==null)k.renderer.setClearColor(bg,1)
 k.render({yaw,pitch,span:.76,x:0,y:0,z:.86},k.motion.raw(719))
 if(k.gl.getError())throw Error('graphics '+id)
 result[id]=c.toDataURL('image/png')
}
clearInterval(wait)
document.body.textContent='RESULT'+JSON.stringify(result)+'ENDRESULT'
"""
    page='<!DOCTYPE html><meta charset="utf-8"><body><canvas></canvas><script>const wait=setInterval(()=>{let m=performance.now(),acc=0;for(let i=0;i<65000;i++)acc+=Math.sin(i+m);window.__waiting=acc},1);'+bundle.wrap(files)+';'+bundle.script(body).replace('</script>','<\\/script>')+'</script></body>'
    (here/'Scratch').mkdir(exist_ok=True)
    (here/'Scratch/preview.html').write_text(page,'utf8')
def collect(job):
    s=(here.parent/'Work/Scratch'/(job+'.out')).read_text('utf8',errors='ignore')
    if '<body>ERROR' in s:raise ValueError(s[-1600:])
    if '<body>RESULT' not in s:raise ValueError('missing result '+s[-1600:])
    return json.loads(html.unescape(s.split('RESULT',1)[1].split('ENDRESULT')[0]))
if __name__=='__main__':
    if len(sys.argv)==1:compile_preview()
    else:
        shots=collect(sys.argv[1])
        for k,data in shots.items():(here/'Scratch'/(k+'.png')).write_bytes(base64.b64decode(data.split(',')[1]))


