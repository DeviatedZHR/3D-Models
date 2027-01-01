from pathlib import Path
d=Path(__file__).resolve().parents[1]/'Tools'
src=(d/'build.py').read_text('utf8').replace("(Path(__file__).parent/'base.py')","(d/'base.py')").replace("if detail:exec(tool('guards'))","if detail:exec(tool('guards'))\nif not any('左袖抬臂缝边净空' in m.name for m in obj('0940').modifiers):exec(tool('left'));install_left(s)")
exec(src)
