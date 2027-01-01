from pathlib import Path
def wind(f):
 return (0.,0.,0.)
def config():
 return dict(start=701,end=1276,fps=24,wind=wind,root=Path(__file__).resolve().parent)
