# V40 运行版复核

仅供本地个人学习研究。解压后进入 _work/v40/extra，执行 python -B release_page.py 从保存的测量重算报告。release_C.json 和 release_T.json 是新轴向及辅助骨复测，release.json 为汇总，runtime_C.json、pointcheck.json、pointclean.json 和 clean_C.json 为 Y/X 旧轴向实验。runtime_E.json 是原 E，runtime_B.json 为 fit.blend。

重测时把游戏版放在 _work/v40/fit.blend，正式 FBX 放在 _work/v40/unity/Full.fbx，另附辅助骨工程放 _work/v40/transfer.blend。用 Blender 5.3.1 的 -b --factory-startup --offline-mode --disable-autoexec -t 6 -P finalruntime.py -- C 重算正式读入，参数 T 重算辅助骨。runtime.py 参数 B 重测原运行版，参数 E 后可跟 E 母版的绝对路径。旧实验仅保留诊断数据和算法，勿用新骨轴覆盖该组结果。单位毫米。清除 use_connect 的另一次导入仅验证误差来源。附加 cloth97.py 需要先按 independent.zip 重算 held.blend 和 xpbd.npz。