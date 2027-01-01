def ease(a,b,i):
 t=min(1.,max(0.,(i-a)/(b-a)));return t**3*(10.+t*(-15.+6.*t))
pathdata=np.load(base/'Tools/walk.npz')['root']
def frame(i):
 close=ease(73,111,i)-ease(124,171,i)
 turn=ease(-6,96,i)
 angle=64.-57*turn-14*ease(86,159,i)
 zoom=1.984-.061*turn-.680*close
 # Keep the camera on a dolly independent of the character's vertical gait.
 w=np.exp(-.5*((np.arange(172)-i)/3.4)**2)
 y=np.average(pathdata[:,1],weights=w)
 ahead=.18-.154*ease(0,73,i)
 mid=(-.009-.005*close,y-ahead-.074*close,.833+.019*turn+.302*close)
 return [angle,zoom,mid,5.7-1.6*turn-2.2*close]
