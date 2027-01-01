from pathlib import Path
for nm in ['v18.py','v19.py','v20.py','v21.py']:
 print('MODE',nm)
 exec((Path(__file__).parent/'one0.py').read_text('utf8'))
