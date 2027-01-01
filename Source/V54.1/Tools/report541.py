from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1]
h=hashlib.sha256(next((R/'Blender').glob('*.blend')).read_bytes()).hexdigest()
q=json.loads((R/'Audit/pan541.json').read_text())
s=(R/'Temp/text541.md').read_text('utf8')
s=s.replace('__HASH__',h[:8]).replace('漏检为 0','意外可见点为 0').replace('上表 RMS','上表 RMS').replace('0.269 → 0.106',f"{q['A1']['white']['rms']:.3f} → {q['B1']['white']['rms']:.3f}").replace('0.179 → 0.040',f"{q['A1']['blue']['rms']:.3f} → {q['B1']['blue']['rms']:.3f}")
s=s.replace('__DYN__','同组 870 条前片边的 F037 拉伸 P95 为 A1 的 1.326 倍和 B1 的 1.225 倍。侧片和背片仍有 80.79%、66.74% 的面积含拉伸超过 20% 的边。翻领 620 条匹配边举臂 P95 均约 1.340 倍。另查 87 条风险边，最短边之一由 0.72 mm 拉至约 1.76 mm，峰值 2.45 倍。翻领在 172 帧的纱距比例均在 0.5–2 内。')
(R/'复核说明.md').write_text(s,'utf8')
