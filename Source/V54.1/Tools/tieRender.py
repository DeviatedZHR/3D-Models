from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
R=ROOT541;T=R/'Temp';s,o=load541('B1',out);b16.activate(s,171);dg=C.evaluated_depsgraph_get()
import tieFinish
engine()
for tag in (['formal']if 'formal'in sys.argv else ['trial']):
 if tag=='trial':tieFinish.apply(s,o)
 shot(s,T/f'tieAngle{tag}.webp',171,58.6,(8.82,-148.25,1297.73),187.55,(638,937),6,32.0)
 shot(s,T/f'tieFront{tag}.webp',171,0,(0,-145,1270),210,(700,794),6,19.)
 shot(s,T/f'tieTop{tag}.webp',171,0,(0,-141,1310),92,(650,580),6,44.)
