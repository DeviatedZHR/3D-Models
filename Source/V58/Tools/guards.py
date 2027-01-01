if detail & 2:
 ns={'__name__':'chest','__file__':str(base/'Tools/chest.py')}
 exec(tool('chest'),ns)
 meta['chest']=ns['install_chest'](s)
if detail & 8:
 ns={'__name__':'cap','__file__':str(base/'Tools/cap.py')}
 exec(tool('cap'),ns)
 meta['cap']=ns['install_cap'](s)
if detail & 4:
 ns={'__name__':'yoke','__file__':str(base/'Tools/yoke.py')}
 exec(tool('yoke'),ns)
 meta['yoke']=ns['install_yoke'](s)
if detail&112:
 ns={'__name__':'strain','__file__':str(base/'Tools/strain.py')}
 exec(tool('strain'),ns)
 meta['strain']=ns['install_strain'](s,detail&112)
if detail&128:
 ns={'__name__':'left','__file__':str(base/'Tools/left.py')}
 exec(tool('left'),ns)
 meta['left']=ns['install_left'](s)
