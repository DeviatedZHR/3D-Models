"""Rebuild all live WebGL motion packages and offline JS mirrors from local V47 data."""
import base64,json,gzip,re,sys
from bundle import site,wrap,script,code,payload
from pack47 import pack_mesh,save,clip,sha,gz,assets,here,src
root=site.parent
refs=assets/'v46'
folders={'lab':root/'Motion','cross':root/'Check','moves':root/'Research/moves'}
old={c['id']:c for c in json.loads((refs/'clips.json').read_bytes())} if (refs/'clips.json').is_file() else {}
descriptions={'rise':('mocap','CMU 14_31。与主片不同录制。'),'bend':('mocap','万代南梦宫 bow_normal_001 前屈行礼。'),
'chair':('ik','常规椅高的 IK 压力姿态。未测实体椅面。'),'lift':('ik','单腿抬膝的 IK 压力姿态。'),
'reach':('ik','站姿、双手前伸与屈肘测试。'),'squat':('ik','深屈髋与膝部测试。'),'twist':('ik','躯干双向扭转测试。'),'pivot':('mocap','本轮独立留出动作。未参与身体调参。')}
def output(name,data):
    save(site/'offline'/(name+'.js'),(wrap(data)+';').encode())
def copyasset(k,files):
    output(k,{f:base64.b64encode((assets/f).read_bytes()).decode()for f in files})
def mirror(folder,file):
    key=(folder+'/' if folder!='lab' else '')+file
    output(folder+'/'+file,{key:base64.b64encode((assets/folder/file).read_bytes()).decode()})
def track(folder,report,trial=False):
    source=folders[folder]
    folderIn=assets/'lab' if folder=='lab' else source/'lab'
    dest=assets/folder
    rows=[]
    for base in json.loads((source/'clips.json').read_bytes()):
        tag=base['id']
        if folder=='cross' and tag in ['happy','right']:continue
        if trial and tag not in ['both','seat','rise','bend','chair','lift','reach','squat','twist']:continue
        assert re.fullmatch('[a-zA-Z0-9_-]+',tag)
        spec={k:base[k] for k in ['id','frames','fps','split','label']}
        if tag in descriptions:spec['kind'],spec['sourceDetail']=descriptions[tag]
        if folder=='moves' and spec['split']=='holdout':spec['split']='independent'
        raw=(source/(tag+'.bin')).read_bytes()
        n=spec['frames'];assert len(raw)==n*7*156*4
        spec['sha256']=sha(raw);save(dest/(tag+'.gz'),gz(raw))
        refsForTag=None
        if tag in old:
            assert all(spec[k]==old[tag][k]for k in ('sha256','frames','fps'))
            refsForTag=[]
        spec['parts']=[]
        for part in ['caps','pose','collision','plus']:
            name=tag+'-'+part+'.gz';file=folderIn/name
            if not file.is_file():
                if trial or part=='plus':continue
                raise FileNotFoundError(file)
            stream=file.read_bytes();packet=gzip.decompress(stream)
            if part=='caps':assert len(packet)==n*7*16*4
            else:
                start=4+int.from_bytes(packet[:4],'little')
                lo,hi,blocks=json.loads(packet[4:start])
                assert (lo,hi)==(0,n-1) and all(group==part for group,*_ in blocks)
                for group,obj,frames,count in blocks:assert obj not in ['Game_0559','Game_0844','Game_0848','Game_0849','Game_0850','Game_0971'],(tag,obj)
            save(dest/name,stream);spec['parts'].append(part)
            if refsForTag!=None and part!='plus' and stream!=(refs/name).read_bytes():
                refsForTag.append(part);mirror('v46',name)
        if (src/'Delta'/(tag+'.npz')).is_file() or not trial:
            report['tracks'][tag]=clip(tag,n,report,dest/(tag+'-body.gz'))
            spec['parts'].append('body')
        spec['reference']=refsForTag
        rows.append(spec)
        for end in ['']+['-'+s for s in spec['parts']]:mirror(folder,tag+end+'.gz')
    save(dest/'clips.json',json.dumps(rows,ensure_ascii=False,indent=1).encode())
    mirror(folder,'clips.json')
    return rows
def interactive_overlay():
    # The historical reference keeps all 673 samples. The compact companion
    # uses exactly [719,883] inclusive in that full numbering.
    raw=gzip.decompress((assets/'legacy-overlay.gz').read_bytes())
    at=int.from_bytes(raw[:4],"little")+4
    lo,hi,rows=json.loads(raw[4:at])
    assert (lo,hi)==(0,672)
    blocks=[];buffers=[]
    for group,key,ids,n in rows:
        assert group=='pose' and key in ('Game_0938','Game_0939','Game_0959','Game_0960')
        pick=[j for j,k in enumerate(ids)if 18<=k<183]
        if pick:blocks.append([group,key,[ids[j]for j in pick],n]);buffers.append(raw[at:at+4*n])
        at+=4*n
        for step in (6*n,3*n):
            for j in pick:buffers.append(raw[at+j*step:at+j*step+step])
            at+=len(ids)*step
    assert at==len(raw)
    h=json.dumps([lo,hi,blocks],separators=(',',':')).encode()
    save(assets/'interactive-overlay.gz',gz(len(h).to_bytes(4,"little")+h+b''.join(buffers)))
def run(trial=False,code_only=False,single=False):
    if not code_only:
        report=pack_mesh();report['tracks']={}
        if not single and ((src/'Delta/legacy.npz').exists() or not trial):
            report['legacy']=clip('legacy',673,report,assets/'legacy-body.gz')
        for folder in folders:
            if folders[folder].exists():track(folder,report,trial)
            else:
                save(assets/folder/'clips.json',b'[]')
                mirror(folder,'clips.json')
        save(here/'mesh47.json',json.dumps(report,ensure_ascii=False,indent=1).encode())
    if (assets/'interactive-body.gz').exists() and (assets/'legacy-overlay.gz').exists():
        interactive_overlay()
        shared=payload()
        interactive={key:shared.pop(key)for key in ['motion.gz','contacts.gz','interactive-body.gz','interactive-overlay.gz']}
        output('interactive',interactive)
        copyasset('full',['full.gz','full.json','full-contact.gz','turn.gz','turn.json','turn-contact.gz','legacy-body.gz','legacy-overlay.gz'])
    elif trial:
        shared={k:base64.b64encode((assets/k).read_bytes()).decode()for k in ('model.json','character.glb.gz','surface.gz','anatomy.gz','support.gz','wings.bin','FaceNeutral.png','Iris.png','FaceSDF.png','Material_lower_body.webp','Material_upper_body.webp')}
        shared.update({f.name:base64.b64encode(f.read_bytes()).decode() for f in (site/'src').glob('*.glsl')})
    else:raise FileNotFoundError('interactive-body.gz')
    output('core',shared)
    for tag,files in [('faces',['FaceOriginal.png','FaceTemp.png']),('hd',['Material_upper_body-hd.webp','Material_lower_body-hd.webp']),('legacy',['legacy.json','mesh.gz'])]:copyasset(tag,files)
    for file,modules in [('boot',['ExpressionController','InteractionController','PerformanceManager','SecondaryMotion','CharacterAPI','main']),('lab',['LabTracks','LabOverlay','MotionLab','lab'])]:
        save(site/'offline'/(file+'.js'),script(code(modules)).encode())
    print('V47', 'PREVIEW' if trial else 'READY')
if __name__=='__main__':run('--preview' in sys.argv,'--code' in sys.argv,'--single' in sys.argv)

