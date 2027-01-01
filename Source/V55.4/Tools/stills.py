from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec((base/'Tools/render.py').read_text('utf8'))
views={
 'full':(171,0,1.84,(0,0,.857),1000,1480,0),
 'mid':(171,0,1.161,(0.,-.042,1.171),900,1200,2),
 'wave':(85,0,1.22,(-.094,-.038,1.216),960,1160,2),
 'out':(208,0,1.22,(-.094,-.038,1.216),960,1160,2),
 'in':(216,0,1.22,(-.094,-.038,1.216),960,1160,2),
 'bow':(300,0,1.84,(0,0,.857),1000,1480,0),
 'turn':(209,-62,1.21,(-.093,-.07,1.19),990,1280,5),
 'greet':(221,11,1.87,(-.028,-.035,.854),1040,1560,4),
 'open':(171,0,.362,(0,0,1.539),1080,1200,0),
 'sweep':(171,-119,.437,(0,.011,1.515),1080,1200,5),
 'rest':(252,-26,1.86,(0,0,.85),1000,1480,3),
 'profile':(296,-59,1.86,(-.13,-.06,.85),1000,1480,3),
 'cover':(208,8,1.268,(-.049,-.043,1.14),1200,1536,2)
}
records={}
for n in args[3:]:
 fr,*values=views[n]
 s.frame_set(fr);update()
 shoot(tag+'-'+n,*values,18,'Review/Sources' if mode=='base' else 'Review')
 records[n]=views[n]
(base/'Audit'/(tag+'-stills.json')).write_text(json.dumps(records,indent=1),'utf8')
