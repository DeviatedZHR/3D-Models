from pathlib import Path
for nm in ['v6.py','v7.py','v8.py','v9.py']:
 print('MODE',nm)
 exec((Path(__file__).parent/'one0.py').read_text('utf8'))
