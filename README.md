# 基石少女 · V54.1　B1 头颈修正定档，历史候选分列

当前标签为 **V54.1**，按现存历史顺序补录。各版能力见 [版本索引](版本索引.md)。

在 Windows 上双击「恢复版本.cmd」并输入版本号，或运行以下命令。恢复会校验每个文件，在仓库旁的 Restored 中新建独立目录。已有文件和当前检出分支保持不变。脚本需要 Python 3.12、Git 与 Git LFS。

    python -B -X utf8 history.py V54.1 --fetch

从 GitHub 新克隆时请保留完整历史与标签。只有本机缺少所选版的大文件时，带 --fetch 才会从 origin 下载。使用 --verify 仅核验，使用 --models 仅还原 Blender 文件。列出本地标签可用 --list。新目录为工作副本，需另行保存新修改。

## 正式定档与历史对照

选头颈修正定档的 B1 场景，指纹前缀为 be37dcd5673c6bdc。历史双工程中同名的 a4904245、织纹与衣缘 970a598f 和独立的布料试验仅供对照。

恢复后建议先查看 基石少女-V54.1-定档/基石少女-V54.1-B1-定档.blend。

| 模型文件 | SHA-256 前 16 位 |
|---|---|
| V54.1/Blender/基石少女-V54.1-B1-织纹与衣缘.blend | 970a598f1b8d496f |
| PhysicsResearch/OpenCloth541/基石少女-V54.1-叠裙修正试验.blend | c2b66bbaa37b944a |
| PhysicsResearch/OpenCloth541B/基石少女-V54.1-B1-衣料动态试验-T3.blend | e6c3a96141965de1 |
| 基石少女-V54.1-定档/基石少女-V54.1-B1-定档.blend | be37dcd5673c6bdc |
| V54.1/历史双工程/基石少女-V54.1-B1-定档.blend | a49042451d397c69 |
| V54.1/历史双工程/原版对照/基石少女-V54.1-B1-织纹与衣缘.blend | 970a598f1b8d496f |
