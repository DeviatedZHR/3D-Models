from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'));exec(tool('mesh'));exec(tool('driver_space'))
print(ks.matrix_world);prop_hide();print(axes())
