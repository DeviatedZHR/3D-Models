"""Export the separately solved V46 check motions. Never edit the nine main tracks."""
import gzip,json,base64,hashlib
from bundle import site,wrap
root=site.parent
check=root/'Check'
kinds={
    'rise':('mocap','交叉检查 / CMU 动捕','取自 CMU 14_31 坐起动捕，与矮凳坐起使用不同文件。'),
    'bend':('mocap','交叉检查 / 万代动捕','取自万代南梦宫 bow_normal_001 行礼动捕，验证躯干前屈。'),
    'chair':('ik','交叉检查 / IK 程序构造','程序构造的椅高坐姿。固定足部目标，未实测椅面。'),
    'lift':('ik','交叉检查 / IK 程序构造','程序构造的单腿抬膝。左足 IK 抬高，重心向右转移。')
}
def run():
    source=json.loads((check/'clips.json').read_bytes())
    manifest=json.loads((check/'manifest.json').read_bytes())
    clips=[];files={}
    for spec in source:
        key=spec['id']
        if key not in kinds:continue
        assert spec['split']=='cross' and spec['fps']==24
        raw=(check/(key+'.bin')).read_bytes()
        assert len(raw)==spec['frames']*156*7*4
        digest=hashlib.sha256(raw).hexdigest()
        receipt=json.loads((root/'Engine'/(key+'.json')).read_bytes())
        assert digest==manifest[key]['runtime']['sha256']==receipt['sha256']
        assert spec['frames']==receipt['frames']
        kind,heading,detail=kinds[key]
        parts=['caps','pose','collision']
        clips.append(dict(**spec,kind=kind,sourceLabel=heading,sourceDetail=detail,sha256=digest,parts=parts,reference=None))
        files[key+'.gz']=gzip.compress(raw,compresslevel=5,mtime=0)
        for group in parts:
            name=key+'-'+group+'.gz'
            stream=files[name]=(check/'lab'/name).read_bytes()
            unpacked=gzip.decompress(stream)
            if group=='caps':assert len(unpacked)==spec['frames']*16*7*4
            else:
                assert len(stream)==receipt['size'][parts.index(group)-1]
                length=int.from_bytes(unpacked[:4],'little')
                lo,hi,blocks=json.loads(unpacked[4:length+4])
                assert lo==0 and hi==spec['frames']-1 and all(b[0]==group for b in blocks)
    assert set(kinds)==set(c['id'] for c in clips) and len(clips)==4
    files['clips.json']=json.dumps(clips,ensure_ascii=False,indent=2).encode()
    dst=site/'assets/cross'
    pack=site/'offline/cross'
    for folder in [dst,pack]:folder.mkdir(parents=True,exist_ok=True)
    for name,data in files.items():
        (dst/name).write_bytes(data)
        (pack/(name+'.js')).write_text(wrap({'cross/'+name:base64.b64encode(data).decode()})+';','utf8')
    html=site/'lab.html'
    src=html.read_text('utf8')
    src=src.replace('<a id="other" hidden href=', '<a id="other" href=')
    assert '<a id="other" href=' in src
    html.write_text(src,'utf8')
    print('V46 independent check',len(clips),sum(c['frames'] for c in clips),len(files))
if __name__=='__main__':run()
