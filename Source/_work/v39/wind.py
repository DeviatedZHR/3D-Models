import math
def wind(f):
 if f<=1065 or f>=1115:return (0.,0.,0.)
 t=(f-1065)/24
 a=min(1,t/.37,(1115-f)/10);w=a*a*(3.-2.*a)
 return (w*(2.38+.49*math.sin(t*7.8)+.22*math.sin(t*13.2)),w*(-.55+.24*math.sin(t*5)),w*(.22+.16*math.sin(t*8.3)))
def config():
 from pathlib import Path
 return dict(start=701,end=1160,fps=24,wind=wind,root=Path(__file__).resolve().parent)
