# 基石少女 · V49　模型、动作与物理解算拆分

当前标签为 **V49**，按现存历史顺序补录。各版能力见 [版本索引](版本索引.md)。

在 Windows 上双击「恢复版本.cmd」并输入版本号，或运行以下命令。恢复会校验每个文件，在仓库旁的 Restored 中新建独立目录。已有文件和当前检出分支保持不变。脚本需要 Python 3.12、Git 与 Git LFS。

    python -B -X utf8 history.py V49 --fetch

从 GitHub 新克隆时请保留完整历史与标签。只有本机缺少所选版的大文件时，带 --fetch 才会从 origin 下载。使用 --verify 仅核验，使用 --models 仅还原 Blender 文件。列出本地标签可用 --list。新目录为工作副本，需另行保存新修改。

## 含 Blender 模型

历史冻结原件仍以原工作区为准。这里保留制作与运行时输入，原有物理结论不变。

恢复后建议先查看 V49/Model/Blender/master.blend。

| 模型文件 | SHA-256 前 16 位 |
|---|---|
| V49/Model/Blender/game.blend | b20f166a55fc1756 |
| V49/Model/Blender/master.blend | e83a4d037aebe747 |
| V49/Motion/Blender/game-actions.blend | 6bf5eb5a0a533c21 |
| V49/Motion/Blender/master-actions.blend | 5be09dc47ab3f85a |
