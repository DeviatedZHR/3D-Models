from pathlib import Path
import sys
R11=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R11/'Tools'),str(R11.parent/'V53.10/Tools')]
from base5310 import *
U11=R11/'Temp';A11=R11/'Audit'

sc,oo,src=begin(p10,'X1')
import shoulderDebug as sh
sh.apply(sc,oo,src)
from studio535 import engine,shot
engine()
sc.render.image_settings.file_format='PNG'
for f,a,pit in [(171,-15,40),(37,-35,25),(0,0,10)]:shot(sc,U11/('shoulderR'+str(f)+'.png'),f,a,(0,0,1360),455,(742,480),6,pit)

