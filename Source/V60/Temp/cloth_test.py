from pathlib import Path
exec((Path('D:/model/V60/Tools')/'base.py').read_text('utf8').replace("base=Path(__file__).resolve().parents[1]","base=Path('D:/model/V60')"))
exec(tool('cloth60'))
print(install_cloth60(),flush=True)
text=tool('check56').replace('bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)','pass')
sys.argv=['probe','--',str(path),tag,args[3],args[4],args[5],'4350']
ns={'__file__':str(base/'Tools/check56.py'),'__name__':'trial'}
exec(text.replace("('check-'+tag+'.json')","(tag+'.json')"),ns)
