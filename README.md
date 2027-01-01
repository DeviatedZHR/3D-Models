# 基石少女 · V38.5　真人动捕复测，跨 V38.5 至 V39

当前标签为 **V38.5**，按现存历史顺序补录。各版能力见 [版本索引](版本索引.md)。

在 Windows 上双击「恢复版本.cmd」并输入版本号，或运行以下命令。恢复会校验每个文件，在仓库旁的 Restored 中新建独立目录。已有文件和当前检出分支保持不变。脚本需要 Python 3.12、Git 与 Git LFS。

    python -B -X utf8 history.py V38.5 --fetch

从 GitHub 新克隆时请保留完整历史与标签。只有本机缺少所选版的大文件时，带 --fetch 才会从 origin 下载。使用 --verify 仅核验，使用 --models 仅还原 Blender 文件。列出本地标签可用 --list。新目录为工作副本，需另行保存新修改。

## 动捕实验模型

此标签保存 V38.5 至 V39 之间的真人动捕复测资料。正式 V39 另有标签。

恢复后建议先查看 V38.5/motion.blend。

| 模型文件 | SHA-256 前 16 位 |
|---|---|
| V38.5/motion.blend | e19fcec962b62010 |
| V38.5/source.blend | cad2e9eaf4dca4e9 |
| V38.5/studio.blend | 4dd23e4ba66c8f30 |
