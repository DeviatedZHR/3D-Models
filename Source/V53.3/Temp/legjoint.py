from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Tools'));sys.dont_write_bytecode=True
from sockstats533 import *
for k in ['S0','S1']:
 print(sample(k)['summary']['starR'],flush=True)
