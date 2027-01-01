# 基石少女 · V41　Unity URP 迁移，使用 V40 双版模型

当前标签为 **V41**，按现存历史顺序补录。各版能力见 [版本索引](版本索引.md)。

在 Windows 上双击「恢复版本.cmd」并输入版本号，或运行以下命令。恢复会校验每个文件，在仓库旁的 Restored 中新建独立目录。已有文件和当前检出分支保持不变。脚本需要 Python 3.12、Git 与 Git LFS。

    python -B -X utf8 history.py V41 --fetch

从 GitHub 新克隆时请保留完整历史与标签。只有本机缺少所选版的大文件时，带 --fetch 才会从 origin 下载。使用 --verify 仅核验，使用 --models 仅还原 Blender 文件。列出本地标签可用 --list。新目录为工作副本，需另行保存新修改。

## Unity 工程，沿用 V40

在恢复目录的 V41/Project 中打开 Unity 工程，Blender 输入保留在 V40 目录。

恢复后建议先查看 V40/基石少女-V40-制作母版.blend。

| 模型文件 | SHA-256 前 16 位 |
|---|---|
| V40/基石少女-V40-制作母版.blend | f21306c99d6cfc36 |
| V40/基石少女-V40-游戏运行版.blend | 3d536ef27d62b0f0 |
