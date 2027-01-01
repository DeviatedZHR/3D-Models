from pathlib import Path
import sys,hashlib,shutil
rootF=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(rootF/'Tools'),str(rootF.parent/'Tools')]
from base5311 import *
cacheF=rootF/'Temp';auditF=rootF/'Audit';reviewF=rootF/'Review'
masterF=rootF/'Blender/基石少女-V53.11-髋前贴合试版.blend'
expectedF='61fce94f410c9fdeb44f131879e3e403c48a77d03b3a6f4edca583362a7f839f'
def sourceF():
 assert hashlib.sha256(p11.read_bytes()).hexdigest()==expectedF
 return get5311("Y3")
def prepareF(s,tag):
 activate(s,0);oo=ids(s);src=srcarm(s)
 if tag in ('Y4','Y5') and not 'test'in sys.argv:
  import hip
  hip.apply(s,oo,src)
  activate(s,0)
 if tag=='Y5' and not 'test'in sys.argv:
  import rear,restback,tension
  rear.apply(s,oo,src)
  restback.apply(s,oo,src)
  tension.apply(s,oo,src)
  import feather
  feather.apply(s,oo,src)
  import binding
  binding.apply(s,oo,src)
  activate(s,0)
 return s,oo,src
def trialF(tag,source=False):
 if not source:return begin(masterF,tag)
 s,oo,src=sourceF()
 return prepareF(s,tag)
