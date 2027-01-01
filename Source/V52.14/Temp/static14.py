from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Tools'))
from hits14 import *
for k in ['A0','A1','A2','A3']:
 d=dict(np.load(T/f'{k}.npz'));v=np.load(T/f'natural{k}.npz')['v'];g=faces(d,d['f'])
 print(k,[{p:n for p,n in sample(t,g).items() if n}for t in v],flush=True)

