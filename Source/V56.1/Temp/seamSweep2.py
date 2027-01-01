from pathlib import Path
test=Path(__file__).with_name('seamTune.py').read_text('utf8').split("if __name__")[0]
exec(test.replace('  def tree(k):',"""  delta=(v['0940'][2228]*(1-rate)+v['0940'][2231]*rate-v['0940'][2229])*extra
  v['0940'][2229]+=delta;v['0943'][91]+=delta
  delta=(v['0940'][2228]*(1-ease)+v['0940'][2234]*ease-v['0940'][2231])*push
  v['0940'][2231]+=delta;v['0943'][89]+=delta
  def tree(k):"""))
for rate in [.42,.62,.76]:
 for extra in [.7,1.]:
  for push in [0.,.33,.6,.8,1.]:
   ease=.48
   print(rate,extra,push,end=' ')
   calc(.24,.48,.76,0,[.84,0,0],[117,121,122,125])
