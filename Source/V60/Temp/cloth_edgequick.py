from pathlib import Path
exec((Path('D:/model/V60/Tools')/'base.py').read_text('utf8').replace("base=Path(__file__).resolve().parents[1]","base=Path('D:/model/V60')"))
exec(tool('cloth60'));exec(tool('edging60'))
_ = install_cloth60();s.frame_set(4500);update()
print(install_edging60(),flush=True)
