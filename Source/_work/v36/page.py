from pathlib import Path
import base64,json,sys,shutil
p=Path(__file__).resolve().parent
V=p.parent/'v35/views'
def j(n):return json.loads((p/(n+'.json')).read_text('utf8'))
angles=[['neckR','侧领'],['neckRear','后领'],['neckFront','挂领'],['neckL','另一侧'],['neckBack','斜后'],['face','面部'],['torso','肩线'],['front','正面'],['L30','左 30°'],['L45','左 45°'],['L90','左 90°'],['R30','右 30°'],['R45','右 45°'],['R90','右 90°'],['back','背面'],['over','俯视'],['under','仰视']]
ref=[['refs/v8_069','视频 8   /   2.875 s   ·   衣装与比例'],['refs/v6_378','视频 6   /   6.300 s   ·   左侧角色'],['refs/v7_090','视频 7   /   3.000 s   ·   坐姿领口'],['PMX/front','白毛少女   /   原始 PMX'],['Perlica/front','佩丽卡   /   曲面与完成度参照'],['final/front','基石少女   /   V36']]
zooms=[
['指动','final/thumb0','final/thumb1','161 · 手指展开','169 · 拇指单动 20°','观察拇指末端与白色内袖。拇指姿态改变，袖箍和袖筒保持位置。'],
['握拳','intermediate/clench','final/clench','149 · V36 初次联调','149 · V36 复测','分配各指节的屈曲角度，拇指向食指弯曲。掌心保留余量。'],
['掌心','final/palm','final/grip','137 · 旋腕','149 · 松握','注意手腕内侧的收缩以及内袖开口。'],
['抬臂','intermediate/yoke','final/yoke','055 · 初次联调','055 · 复测','侧发按左右肩肘高度独立让位，发根保持稳定。'],
['肩后','final/rear','final/near','055 · 肩背','191 · 屈肘时的肩袖','检查后背衣片和肩缝过渡，留意袖根的局部拉伸。'],
['肘部','final/flex','final/deep','109 · 90.3°','123 · 118.6°','屈肘角取上臂与前臂的方向夹角。袖箍以单段随动骨保持形状。'],
['前伸','final/reach','final/palms','085 · 双臂前伸','191 · 双手近胸','前伸时肩袖处的纹样会被拉长，接缝两侧仍保持跟随。'],
['垂手','final/release','final/lower','207 · 双手落下的过渡','025 · 垂手站姿','为了避开侧裙和阔袖，垂手姿势仍留有一定外展。'],
['俯仰','final/rise','final/bowed','259 · 抬头','273 · 低头','观察发尾与肩线、下巴与颈口的关系。'],
['转身','final/turn','final/bend','221 · 转头','325 · 弯腰','保留原面部绑定，胸针和连接件随胸部转动。'],
['下肢','final/step','final/knee','345 · 提膝','369 · 浅蹲','内裙和外襟共用连续的腿部影响，袜口与膝下皮肤协同弯曲。']]
def build():
 q=p/'package';q.mkdir(exist_ok=True)
 assets={};memo={}
 def put(k,path):
  if k in assets:return
  assert path.is_file(),path
  out=q/(k+'.png');out.parent.mkdir(exist_ok=True,parents=True)
  shutil.copyfile(path,out);assets[k]=out.relative_to(q).as_posix()
 for k,_ in angles:
  a=p/'views/V35'/(k+'.png')
  put('old/'+k, a if a.exists()else V/'V35'/(k+'.png'))
 for f in (p/'views/final').glob('*.png'):put('final/'+f.stem,f)
 for k,label in ref:
  if k.startswith('final'):continue
  put(k,(p if k.startswith('refs')else V)/(k+'.png'))
 for k in ['clench','yoke','reach']:put('intermediate/'+k,p/'intermediate'/(k+'.png'))
 for t in zooms:assert t[1] in assets and t[2] in assets
 page=(p/'page.html').read_text('utf8')
 result=j('result');m=j('motion');v=j('verification');ds=j('direct')
 def fmt(x):return '%.6f'%x
 rows=[]
 for n,d in v['per_item'].items():
  a=[n+(' *'if d['designed']else ''),fmt(ds[n][2]),fmt(d['mean']),fmt(d['p95']),fmt(d['max']),str(d['index'])]
  rows.append('<tr>'+''.join('<td>'+x+'</td>' for x in a)+'</tr>')
 sec=result['additional'];ex=[k for k in sec if '自交'in k and sec[k]['maximum']]
 repl={'ROWS':''.join(rows),'REMAINS':'握拳时指节内侧仍有局部自交。' if ex else '复查第 137–161 帧时，按每帧实际三角面划分，手掌和手指未检出非邻接面的自交。','HITS':('未检出这 17 组之间的三角面交叉'if not result['major_hits'] else '记录到 '+str(result['major_hits'])+' 对相交面，详见附表'),'MOTION':m,'ANGLES':angles,'REFS':ref,'ZOOM':zooms}
 for k,val in repl.items():page=page.replace('@@'+k+'@@',val if isinstance(val,str)else json.dumps(val,ensure_ascii=False))
 def embed(path,mime):return 'data:'+mime+';base64,'+base64.b64encode(path.read_bytes()).decode('ascii')
 for inline,out in [(False,q/'index.html'),(True,p/'review.html')]:
  aset={k:embed(q/val,'image/png') if inline else val for k,val in assets.items()if not inline or k in [x for t in zooms for x in t[1:3]] or k.split('/')[-1]in [a for a,b in angles]or k in [a for a,b in ref]}
  z=page.replace('@@ASSET@@',json.dumps(aset,ensure_ascii=False)).replace('@@VIDEO@@',embed(p/'motion.mp4','video/mp4') if inline else 'motion.mp4')
  assert '@@'not in z
  out.write_text(z,'utf8')
 print('page',len(assets))
if __name__=='__main__':build()
