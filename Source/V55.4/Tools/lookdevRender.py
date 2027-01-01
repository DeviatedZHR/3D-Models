from pathlib import Path
for file in ('base','render','textile'):exec((Path(__file__).parent/(file+'.py')).read_text('utf8'))
shoot('lookdev'+tag+'full',0,1.84,(0,0,.857),600,888,0,5)
shoot('lookdev'+tag+'mid',7,.91,(0,-.025,1.313),660,825,2,5)
s.frame_set(85)
shoot('lookdev'+tag+'wave',14,1.32,(-.102,-.025,1.205),650,672,2,5)
