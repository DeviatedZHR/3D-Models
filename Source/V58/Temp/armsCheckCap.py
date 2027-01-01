from pathlib import Path
d=Path(__file__).resolve().parents[1]/'Tools'
text=(d/'build.py').read_text('utf8').replace("(Path(__file__).parent/'base.py')","(d/'base.py')").replace("if detail:exec(tool('guards'))","exec(tool('cap'));install_cap(s)")
exec(text)
