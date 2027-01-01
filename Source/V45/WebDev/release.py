"""Build ES and offline V45 from Site sources. Run after Engine generated all three packets."""
import json,base64,hashlib
from pathlib import Path
from bundle import wrap,script,code,payload,site
from sync import sync,lab
def package():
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
    specs=sync()
    names=['clips.json']
    for item in specs:
        names.append(item['id']+'.gz')
        names.extend(item['id']+'-'+p+'.gz' for p in item['parts'])
    for n in names:chunk('lab/'+n,pack(lab,[n]))
    write('lab.js',script(code(['LabTracks','LabOverlay','MotionLab','lab'])))
    print('V45 offline package',len(names),'files plus runtime')
if __name__=='__main__':package()
