from pathlib import Path
for file in ('base','render'):exec((Path(__file__).parent/(file+'.py')).read_text('utf8'))
exec((Path(__file__).parent/'textile.py').read_text('utf8'))
shoot('lookdev'+tag+'full',0,1.84,(0,0,.857),600,888,0,6)
shoot('lookdev'+tag+'mid',7,.91,(0,-.025,1.313),660,825,2,6)
shoot('lookdev'+tag+'oblique',31,1.38,(0,-.025,1.045),690,815,2,6)
