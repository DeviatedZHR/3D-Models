"""Build ES and offline V46 from Site sources. Run after Engine generated all three packets."""
import json,base64,hashlib
from pathlib import Path
from bundle import wrap,script,code,payload,site
from sync import sync,lab
def package(interactive_only=False):
    from body_pack import pack as body_export
    body_export()
    dest=site/'offline';dest.mkdir(exist_ok=True)
    target=dest/'lab';target.mkdir(exist_ok=True)
    def write(file,value):
        (dest/file).write_text(value,encoding='utf8')
    def chunk(name,files):
        write(name+'.js',wrap(files)+';')
    def pack(root,files):return {n:base64.b64encode((root/n).read_bytes()).decode() for n in files}
    shared=payload()
    interactive={key:shared.pop(key) for key in ['motion.gz','contacts.gz']}
    chunk('core',shared)
    chunk('interactive',interactive)
    for tag,files in [('faces',['FaceOriginal.png','FaceTemp.png']),('hd',['Material_upper_body-hd.webp','Material_lower_body-hd.webp']),('legacy',['legacy.json','mesh.gz']),('full',['full.gz','full.json','full-contact.gz','turn.gz','turn.json','turn-contact.gz'])]:
        chunk(tag,pack(site/'assets',files))
    write('boot.js',script(code(['ExpressionController','InteractionController','PerformanceManager','SecondaryMotion','CharacterAPI','main'])))
    if interactive_only:return
    specs=sync(compact=True)
    names=['clips.json']
    for item in specs:
        names.append(item['id']+'.gz')
        names.extend(item['id']+'-'+p+'.gz' for p in item['parts'])
    for n in names:chunk('lab/'+n,pack(lab,[n]))
    old=site/'assets'/'v45'
    (dest/'v45').mkdir(exist_ok=True)
    for item in specs:
        for kind in item.get('reference') or []:
            n=item['id']+'-'+kind+'.gz'
            chunk('v45/'+n,{'v45/'+n:base64.b64encode((old/n).read_bytes()).decode()})
    write('lab.js',script(code(['LabTracks','LabOverlay','MotionLab','lab'])))
    print('V46 offline package',len(names),'files plus runtime')
if __name__=='__main__':
    import sys
    package('--interactive-only' in sys.argv)


