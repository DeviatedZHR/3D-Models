"""Prepare two verified, isolated releases under Temp. No installer or user config."""
from pathlib import Path
import hashlib,zipfile,sys
base=Path(__file__).resolve().parent/'Temp'
base.mkdir(exist_ok=True)
dl=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'Downloads'
def extract(path,folder,sha):
 with path.open('rb') as f:
  assert hashlib.file_digest(f,'sha256').hexdigest()==sha,'unexpected release checksum'
 with zipfile.ZipFile(path) as z:
  assert all(':' not in p and '..' not in p and not p.startswith(('/',chr(92))) for p in z.namelist())
  assert all((folder/p).resolve().is_relative_to(folder.resolve()) for p in z.namelist())
  z.extractall(folder)
 print('checked',path.name,flush=True)
if not (base/'nedo_sim').exists():
 extract(dl/'nedo_sim-1.7.0-windows-x64.zip',base/'nedo_sim','a040b4c126737ca0e29721ce3cb79573d1ef417bf24df56c6078f57fab554625')
 with zipfile.ZipFile(next((base/'nedo_sim/wheels').glob('*.whl')))as z:z.extract('_nedo_blender_native.pyd',base)
if not (base/'ppf').exists():extract(dl/'ppf-contact-solver-2026-12-30-09-48-win64.zip',base/'ppf','42c104eb6f02425f50acd05f92af50e84e797d22d584b807de8ea6346c460ef4')
extract(dl/'robust-weight-transfer-v1.2.0.zip',base/'rwt','e11a037c54ffd0701fb2080c4cdacb4d25f8fce1f9a1df9f3fdb5ed1653fe4bc')