def ease(a,b,i):
 t=min(1.,max(0.,(i-a)/(b-a)));return t**3*(10.+t*(-15.+6.*t))
def frame(i):
 # One uninterrupted take. The lens is independent of the root's foot contacts.
 lean=ease(95,145,i)-ease(186,230,i)
 sweep=ease(79,181,i)
 face=ease(153,251,i)
 zoom=ease(215,257,i)-ease(284,325,i)
 angle=-36.-24.*sweep+56.*face
 scale=1.935-.233*lean-.825*zoom
 mid=(-.007-.014*zoom,.028+.219*lean-.070*zoom,.848-.166*lean+.424*zoom)
 return angle,scale,mid,5.4+.9*lean-3.7*zoom
