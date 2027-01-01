"""Emit two independent Unity material sets and stable meta IDs in the V41 project only."""
from pathlib import Path
from hashlib import sha256
import csv,json
p=Path(__file__).resolve().parent
root=p.parents[1]/'Project';L=root/'Assets/Keystone/Look';source=L.parent/'Source'
def guid(path):
 return sha256(('Ks41.LOOK.'+path.relative_to(root).as_posix()).encode()).hexdigest()[:32]
def meta(f,typ,fields=''):
 path=Path(str(f)+'.meta');ID=guid(f)
 if path.exists()and('guid: '+ID) not in path.read_text('utf8'):raise ValueError('Conflicting GUID '+str(path))
 path.write_text('fileFormatVersion: 2\nguid: '+ID+'\n'+('folderAsset: yes\n'if f.is_dir()else '')+typ+':\n  externalObjects: {}\n'+fields+'  userData: \n  assetBundleName: \n  assetBundleVariant: \n','utf8')
for f in sorted((source/'Textures').glob('*.png')):
 size=4096 if f.name.startswith('Material_')else 512 if f.stem in ('HairSample','Iris')else 1024
 srgb=int(f.stem!='FaceSDF')
 meta(f,'TextureImporter',f"""  serializedVersion: 13
  mipmaps:
    mipMapMode: 0
    enableMipMap: 1
    sRGBTexture: {srgb}
    linearTexture: {1-srgb}
    fadeOut: 0
    borderMipMap: 0
    mipMapsPreserveCoverage: 0
  isReadable: 0
  streamingMipmaps: 0
  textureType: 0
  textureShape: 1
  alphaIsTransparency: 0
  alphaUsage: 0
  maxTextureSize: {size}
  textureSettings:
    serializedVersion: 2
    filterMode: 2
    aniso: 4
    mipBias: 0
    wrapU: 1
    wrapV: 1
    wrapW: 1
  platformSettings:
  - serializedVersion: 4
    buildTarget: DefaultTexturePlatform
    maxTextureSize: {size}
    resizeAlgorithm: 0
    textureFormat: -1
    textureCompression: 0
    compressionQuality: 50
    crunchedCompression: 0
    allowsAlphaSplitting: 0
    overridden: 0
    androidETC2FallbackOverride: 0
    forceMaximumCompressionQuality_BC6H_BC7: 0
""")
for f in (L,L/'Basic',L/'Toon',L/'Editor'):
 f.mkdir(exist_ok=True);meta(f,'DefaultImporter')
sh=L/'Keystone41.shader';meta(sh,'ShaderImporter','  defaultTextures: []\n  nonModifiableTextures: []\n')
meta(L/'Radiance.hlsl','ShaderIncludeImporter')
for f in L.rglob('*.cs'):meta(f,'MonoImporter','  serializedVersion: 2\n  defaultReferences: []\n  executionOrder: 0\n  icon: {instanceID: 0}\n')
families=['Cloth','Skin','Face','Iris','Hair','Ink','Metal','Satin','Leather','Wing','EyeWhite','Outline']
# half-width of shadow transition, rim, specular, interior attenuation
param=[(.215,.048,.039,.106),(.38,.042,.0,.041),(.36,.018,.0,.0),(.22,.0,.0,.0),(.31,.119,.139,.119),(.38,0,0,0),(.17,.129,.55,.109),(.28,.073,.136,.06),(.16,.101,.211,.12),(.42,.12,.0,.01),(.47,0,0,0),(.15,0,0,0)]
extras={10:(.24,.045,.028,.111),12:(.215,.037,.037,.106),13:(.28,.052,.036,.086),14:(.25,.034,.018,.09),15:(.37,.039,.064,.072),17:(.27,.054,.12,.087),18:(.29,.046,.096,.083),20:(.32,.025,.032,.067),21:(.23,.037,.028,.082),24:(.36,.022,.023,.056),25:(.215,.023,.024,.131),26:(.16,.086,.31,.147),27:(.18,.09,.40,.115),28:(.26,.052,.099,.083),29:(.11,.12,.6,.10),36:(.24,.041,.1,.11),44:(.27,.05,.12,.052),47:(.34,.087,.105,.076),48:(.28,.102,.133,.12),49:(.38,.03,.031,.106)}
profiles=[]
def tex(name):
 if not name:return '{fileID: 0}'
 f=source/'Textures'/name;assert f.is_file()
 return '{fileID: 2800000, guid: '+guid(f)+', type: 3}'
for i,rec in enumerate(csv.DictReader((source/'Materials.csv').read_text('utf-8-sig').splitlines())):
 slot=rec['slot'];assert slot.startswith('K%02d_'%i)
 group=families.index(rec['layer']);band,rim,sheen,edge=extras.get(i,param[group])
 alpha=float(rec['alpha'])if group==9 else 1.
 tint='FFFFFF'if rec['sRGB_RGB']else rec['tint_sRGB']
 c=[int(tint[2*j:2*j+2],16)/255 for j in range(3)];rgb='{r: %.8f, g: %.8f, b: %.8f, a: %.8f}'%(*c,alpha)
 queue={30:3000,32:3002,38:3001,46:2020}.get(i,2000)
 row=dict(id=i,slot=slot,family=group,band=band,rim=rim,sheen=sheen,edge=edge,queue=queue)
 profiles.append(row)
 for style in (0,1):
  f=L/('Toon' if style else 'Basic')/(slot+'.mat')
  val={'_Style':style,'_Family':group,'_Slot':i,'_FaceMix':.67,'_Rim':rim,'_Sheen':sheen,'_Band':band,'_Edge':edge,'_OutlinePx':.22,'_Source':5 if group==9 else 1,'_Destination':10 if group==9 else 0,'_Write':0 if group==9 else 1,'_Cull':1 if group==11 else 0,'_Metallic':float(rec['metallic']),'_Roughness':float(rec['roughness'])}
  raw=f"""%YAML 1.1
%TAG !u! tag:unity3d.com,2011:
--- !u!21 &2100000
Material:
  serializedVersion: 8
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_Name: {slot}
  m_Shader: {{fileID: 4800000, guid: {guid(sh)}, type: 3}}
  m_Parent: {{fileID: 0}}
  m_ModifiedSerializedProperties: 0
  m_ValidKeywords: []
  m_InvalidKeywords: []
  m_LightmapFlags: 4
  m_EnableInstancingVariants: 0
  m_DoubleSidedGI: 0
  m_CustomRenderQueue: {queue}
  stringTagMap:
    RenderType: {'Transparent'if group==9 else 'Opaque'}
  disabledShaderPasses: []
  m_LockedProperties:
  m_SavedProperties:
    serializedVersion: 3
    m_TexEnvs:
    - _BaseMap:
        m_Texture: {tex(rec['sRGB_RGB'])}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    - _FaceMap:
        m_Texture: {tex('FaceSDF.png'if group==2 else None)}
        m_Scale: {{x: 1, y: 1}}
        m_Offset: {{x: 0, y: 0}}
    m_Ints: []
    m_Floats:
"""
  raw+=''.join(f'    - {k}: {v}\n'for k,v in val.items())
  raw+='    m_Colors:\n    - _BaseColor: '+rgb+'\n    - _HeadRight: {r: 1, g: 0, b: 0, a: 0}\n    - _HeadForward: {r: 0, g: 0, b: -1, a: 0}\n    - _HeadUp: {r: 0, g: 1, b: 0, a: 0}\n    - _HeadPivot: {r: 0, g: 1.45, b: 0, a: 1}\n  m_BuildTextureStacks: []\n'
  f.write_text(raw,'utf8')
  meta(f,'NativeFormatImporter','  mainObjectFileID: 2100000\n')
assert len(profiles)==64
J=L/'Profiles.json';J.write_text(json.dumps({'entries':profiles},indent=2),'utf8')
meta(J,'TextScriptImporter')
print('Built',len(profiles),'profiles,',len(list(L.rglob('*.mat'))),'materials. Shader',guid(sh))

