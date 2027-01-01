# 基石少女 · V51.2　八向灰模与试衣

当前标签为 **V51.2**，按现存历史顺序补录。各版能力见 [版本索引](版本索引.md)。

在 Windows 上双击「恢复版本.cmd」并输入版本号，或运行以下命令。恢复会校验每个文件，在仓库旁的 Restored 中新建独立目录。已有文件和当前检出分支保持不变。脚本需要 Python 3.12、Git 与 Git LFS。

    python -B -X utf8 history.py V51.2 --fetch

从 GitHub 新克隆时请保留完整历史与标签。只有本机缺少所选版的大文件时，带 --fetch 才会从 origin 下载。使用 --verify 仅核验，使用 --models 仅还原 Blender 文件。列出本地标签可用 --list。新目录为工作副本，需另行保存新修改。

## 含 Blender 模型

保留模型和相关制作资料。原始验收包、试算和渲染缓存另存于原工作区。

恢复后建议先查看 V51.2/Blender/V51.2-四组试衣.blend。

| 模型文件 | SHA-256 前 16 位 |
|---|---|
| V51.2/Editable/master.blend | ae9d7a68adcefea5 |
| V51.2/Blender/V51.2-四组试衣.blend | 7063fac2d9b326e8 |
| V51.2/Editable/game.blend | d29aca14461c2a79 |
