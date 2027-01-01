from diag import *
import sys
n=sys.argv[1] if len(sys.argv)>1 else 'trial'
cw=dict(np.load(S/(n+'.npz')))
write(S/(n+'.png'),[[shot(f,fix,ang,el,266,mode,nlist)for fix,ang,el,mode,nlist in [({},.38,.32,0,None),(cw,.38,.32,0,None),({},.04,.12,0,None),(cw,.04,.12,0,None)]]for f in (790,893,1058,1065,1192,1344)])
