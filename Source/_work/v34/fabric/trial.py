exec('\n'.join(open('_work/v34/fabric/probe.py',encoding='utf-8-sig').read().splitlines()[:5]))
gr=bpy.data.node_groups.new('34 · 光照方向','ShaderNodeTree');gr.interface.new_socket(name='L',in_out='OUTPUT',socket_type='NodeSocketVector');gr.interface.new_socket(name='R',in_out='OUTPUT',socket_type='NodeSocketFloat');n=gr.nodes.new('NodeGroupOutput');n.inputs[0].default_value=(-.41,-.69,.596);n.inputs[1].default_value=1
exec((v/'apply.py').read_text(encoding='utf-8-sig'))
print('anes',[i.name for i in next(n for n in bpy.data.materials['31 · 上装 / silk'].node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs])
import json
print('SCENE',s.name)
audit=apply(s)
(v/'audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf8')
print('object and material counts', len(audit['objects']),len(audit['materials']))
