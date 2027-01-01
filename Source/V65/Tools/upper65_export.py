"""Use V64 stance and actor with three raw CMU captures and no per-clip adjustments."""
from pathlib import Path
import sys
this=Path(__file__).resolve().parents[1];prior=this.parent/'V64/Tools'
stance65=(prior/'motion64_stance.py').read_text('utf8')
stance65=stance65.replace("proj={'guide':-.65,'raise':.56,'bow':.22,'squat':.36}[tag]","proj=.25+.79*float(trace[i,0])").replace("Y=.002-.006*g+.0017*air+.026*load","Y=.002-.006*g+.0017*air+.046*load").replace("dip=.00172+","dip=.00172+.0085*load+")
performance=(prior/'motion64.py').read_text('utf8')
performance=performance.replace("exec((here/'Tools/motion64_stance.py').read_text('utf8'))","exec(stance65)").replace("  stance=stance64(n,tag,gesture,lean,data)","  global trace\n  trace=np.asarray(manifest[tag]['info']['traces'])\n  stance=stance64(n,tag,gesture,lean,data)")
i=performance.index("   if tag=='guide':");j=performance.index("   # Resolve foot",i)
performance=performance[:i]+"""   drive,yaw,dip,tuck,le,re=trace[i]
   aim=trace[min(n-1,i+4)]
   hx=1.26*tuck+1.6*dip-.84*g;hy=1.2*drive-2.4*g+1.3*sway;hz=-4.6*(re-le)+2.1*drive
   lx=.164*aim[1]+.118*(aim[4]-aim[5]);ly=-.34*aim[2]-.094*aim[3]
   blink_at=(.157,.632,.906)
   happy=.22+.157*g-.123*tuck-.124*dip
"""+performance[j:]
performance=performance.replace("(.74 if tag in ('bow','squat') else 1.)","(.86-.66*tuck-.54*dip)").replace("(.20+.038*j)","(.224+.042*j)")
performance=performance.replace("     for k,joint in enumerate('１２３'):","""     # Shape the grasp from relative extension and trunk load. A forward
     # reach closes at the fingers with a short delay; the opposite hand
     # remains soft. The same rule is used for every capture.
     recent=trace[max(0,i-2-j//2)]
     contact=max(0.,recent[4 if sign>0 else 5]-.65)/.35*smooth((recent[2]-.108)/.166)
     for k,joint in enumerate('１２３'):""").replace("      spread=(.107","      curl+=(.315+.046*j)*contact*(.86 if k==2 else 1.)+.118*tuck\n      spread=(.107")
export=(prior/'takes_export.py').read_text('utf8').replace("['raise','guide','squat','bow']","['cross','reach','talk']").replace("exec((here/'Tools/motion64.py').read_text('utf8'))","exec(performance)").replace("ledger/'takes-sources.json'","ledger/'upper65-sources.json'")
# Preserve the inherited forward sag law, engaging earlier when the torso
# turns. The little ribbon has less clearance on the jacket's high side.
export=export.replace("exec((project/'V63/Tools/takesPose.py').read_text('utf8'))","exec((project/'V63/Tools/takesPose.py').read_text('utf8').replace('free=ease((lean-.21)/.31)','free=ease((lean-.148)/.282)'))")
if 'probe' in sys.argv:
 sys.argv.remove('probe')
 export=export.replace(" out=temp/('takes-'+key+'.npy')"," key='upper65'+key; out=temp/('takes-'+key+'.npy')").replace("shape=(n,108102","shape=((n+3)//4,108102").replace("for i in range(n):","for i in range(0,n,4):").replace("xyz[i]=","xyz[i//4]=")
exec(export)
