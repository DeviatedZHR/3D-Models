# 基石少女 · V61　W3 · 引路

当前标签为 **V61**，按现存历史顺序补录。各版能力见 [版本索引](版本索引.md)。

在 Windows 上双击「恢复版本.cmd」并输入版本号，或运行以下命令。恢复会校验每个文件，在仓库旁的 Restored 中新建独立目录。已有文件和当前检出分支保持不变。脚本需要 Python 3.12、Git 与 Git LFS。

    python -B -X utf8 history.py V61 --fetch

从 GitHub 新克隆时请保留完整历史与标签。只有本机缺少所选版的大文件时，带 --fetch 才会从 origin 下载。使用 --verify 仅核验，使用 --models 仅还原 Blender 文件。列出本地标签可用 --list。新目录为工作副本，需另行保存新修改。

## 含 Blender 模型

保留模型和相关制作资料。原始验收包、试算和渲染缓存另存于原工作区。

恢复后建议先查看 V61/Blender/基石少女-V61-W3-完整版.blend。

| 模型文件 | SHA-256 前 16 位 |
|---|---|
| V61/Blender/基石少女-V61-W1.blend | a4c8cec1871c979b |
| V61/Blender/基石少女-V61-W2.blend | 8d2d28c4ef52b2d8 |
| V61/Blender/基石少女-V61-W3-完整版.blend | 9902aa8192b2fdae |
| V61/Blender/基石少女-V61-W3.blend | d94e7429f693090b |
