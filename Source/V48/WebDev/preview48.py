"""Boot the revised inspector on V47 packets before any new solver data is available."""
from assemble48 import *
assert not (assets/'trial').exists()
base=json.loads((here/'original47.json').read_bytes())
for folder in ('lab','cross','moves'):
    path=assets/folder/'clips.json'
    rows=json.loads(path.read_bytes())
    for c in rows:
        assert all(sha((assets/folder/f"{c['id']}-{part}.gz").read_bytes())==base['files'][f"{c['id']}-{part}.gz"]for part in c['parts'])
        c['before']=[]
    save(path,json.dumps(rows,ensure_ascii=False,indent=1).encode());mirror(folder,'clips.json')
for fname in ('legacy-body.gz','legacy-overlay.gz','interactive-body.gz','interactive-overlay.gz'):mirror('v47',fname)
save(assets/'trial'/'clips.json',b'[]');mirror('trial','clips.json')
run(code_only=True)

