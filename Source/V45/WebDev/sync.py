"""Build portable local clip tracks under Site/assets/lab, no dependency on previous versions."""
from pathlib import Path
import json,re,gzip,hashlib
here=Path(__file__).resolve().parent
motion=here.parent/'Motion';lab=here.parent/'Site'/'assets'/'lab'
lab.mkdir(parents=True,exist_ok=True)
def sync():
    rows=[]
    source=json.loads((motion/'clips.json').read_text('utf-8-sig'))
    for spec in source:
        item={k:spec[k] for k in ['id','label','frames','fps','split']}
        tag=item['id']
        if not re.fullmatch('[a-zA-Z0-9_-]+',tag):raise ValueError(tag)
        if item['split'] not in ['dev','holdout','extra']:continue
        data=(motion/(tag+'.bin')).read_bytes()
        if len(data)!=item['frames']*156*7*4:raise ValueError(tag)
        item['sha256']=hashlib.sha256(data).hexdigest()
        asset=lab/(tag+'.gz')
        zipped=gzip.compress(data,compresslevel=5,mtime=0)

        item['parts']=[p for p in ['caps','pose','collision','plus'] if (lab/(tag+'-'+p+'.gz')).is_file()]
        log=motion.parent/'Engine'/(tag+'.json')
        if item['parts'] and log.is_file():
            receipt=json.loads(log.read_bytes())
            if item['sha256']!=receipt['sha256'] or item['frames']!=receipt['frames']:
                raise ValueError(tag+' was retargeted after the cached solution. Rebuild the clip first.')
        if not asset.exists() or asset.read_bytes()!=zipped:asset.write_bytes(zipped)
        rows.append(item)
        print(tag,item['parts'])
    manifest=lab/'clips.json'
    txt=json.dumps(rows,ensure_ascii=False,indent=2)
    if not manifest.exists() or manifest.read_text('utf8')!=txt:manifest.write_text(txt,encoding='utf8')
    return rows
if __name__=='__main__':sync()



