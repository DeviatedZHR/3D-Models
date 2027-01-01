from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1]
h=hashlib.sha256(next((R/'Blender').glob('*.blend')).read_bytes()).hexdigest()
q=json.loads((R/'Audit/pan541.json').read_text())
s=(R/'Temp/text541.md').read_text('utf8')
s=s.replace('__HASH__',h[:8]).replace('漏检为 0','意外可见点为 0').replace('上表 RMS','上表 RMS').replace('0.269 → 0.106',f"{q['A1']['white']['rms']:.3f} → {q['B1']['white']['rms']:.3f}").replace('0.179 → 0.040',f"{q['A1']['blue']['rms']:.3f} → {q['B1']['blue']['rms']:.3f}")
s=s.replace('__DYN__','翻领和后帽的 87 条风险边及邻边按姿态限制长度。352–395 的峰值从试算 3.59 mm 降至 1.93 mm。交臂时按任一边织纹与实体长度比超出 0.5–2 计算，异常面面积占比从 5.74% 降至 0。172 帧均在此范围内。翻领改动区 621 条边，举臂 P95 从 A1 的 1.340 略升至 1.344 倍，全动作峰值从 1.704 降至 1.666 倍。F037 蓝衣侧片仍有 79.28% 面积含超过 20% 拉伸的边，背片为 66.74%。这一项仍高，前片单边峰值 2.386 倍也高于管理员的 1.488 倍。')
(R/'复核说明.md').write_text(s,'utf8')
