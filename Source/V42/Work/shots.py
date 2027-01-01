from bundle import *
import html
def collect(log,folder):
 d=p.parent/'Review'/folder;d.mkdir(parents=True,exist_ok=True)
 s=(p/(log+'.out')).read_text(encoding='utf-8',errors='ignore')
 if '<body>ERROR' in s:raise Exception(s[-550:])
 r=json.loads(html.unescape(s.split('RESULT',1)[1].split('ENDRESULT')[0]))
 for k,v in r.pop('shots',{}).items():
  ext='.jpg' if v.startswith('data:image/jpeg') else '.png'
  (d/(k+ext)).write_bytes(base64.b64decode(v.split(',')[1]))
 print(str(r)[:350])
 (d/(log+'.json')).write_text(json.dumps(r,indent=2,ensure_ascii=False))
if __name__=='__main__':
 if len(sys.argv)>2:collect(*sys.argv[1:]);quit()
 qa('shots',"""const c=document.querySelector('canvas'),ctl=new AbortController(),shots={};
 const k=new CharacterRenderer(c,{capture:true}),base=new URL('./assets/',location.href)
 const r=await loadCharacter({base});await k.attach(r,base,ctl.signal,'normal')
 const vs="""+(p/'views.json').read_text()+"""
 const shoot=(id,v,m=k.motion.raw(v.frame))=>{k.size(v.w,v.h);k.settings.light=v.light;k.render({x:0,y:0,...v},m);if(k.gl.getError())throw Error(id);shots[id]=c.toDataURL('image/png')};
 for(const v of vs)shoot(v.id,v);
 const st=k.stats();
 for(const val of ['neutral','original','temporary']){
 await k.look.setFace(val);
 for(const id of ['portrait','nose','ear'])for(const a of [-32,73,164]){
   const v=vs.find(x=>x.id===id);if(val==='neutral'&&a===-32)continue;
   shoot(val+'-'+id+a,{...v,light:a*Math.PI/180})
 }
 }
 await k.look.setFace('neutral');
 for(let i=0;i<=9;i++){let m=k.motion.raw(719);m.raw=false;m.eyes=[i==9?0:i/8,i==9?0:i/8];m.skin=k.motion.poseMatrices({...m,raw:true});shoot('lid'+i,vs[6],m)}
 const out={shots,st};clearInterval(wait);document.body.textContent='RESULT'+JSON.stringify(out)+'ENDRESULT'
 """,['FaceOriginal.png','FaceTemp.png'])

