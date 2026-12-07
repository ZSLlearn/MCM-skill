# mcmthesis-2026（MCM_Latex2026）

来源：用户提供的 `MCM_Latex2026/`，基于 **mcmthesis v6.3.3**（2024/01/22）并做了 2026 修改：

1. 页码包含摘要页，目录从第 2 页开始；
2. 目录深度到二级标题，控制在一页；
3. 摘要与关键词之间空一行；
4. 图/表标题字号缩小，表标题与横线间距增大；
5. 微调页眉空间，修复 fancyhdr 警告；
6. 参考文献改为 bib（biblatex + biber）；
7. 完整展示一篇 O 奖论文（E2400860）的公式/子图/三线表/复杂表/交叉引用。

## 文件

| 文件 | 用途 |
|---|---|
| `mcmthesis.cls` | 文档类本体（LPPL 1.3+，**只读**） |
| `mcmthesis.dtx` | 类源码/文档（溯源用） |
| `mcmthesis-demo.tex` | 模板作者提供的完整 O 奖示例（手工参考） |
| `main.tex` | 给 `latex_paper.py init` 用的填空骨架 |
| `references.bib` | demo 参考文献 |
| `figures/`、`code/` | demo 示例资源；自动转换不会复制它们 |
| `LICENSE` | LPPL 许可文本 |

## 使用

- 自动转换（推荐）：`md_to_latex.py convert ... --template mcmthesis`
  只会把 `mcmthesis.cls` 复制进交付目录。
- 手工初始化：`latex_paper.py init ... --contest mcm-icm --template mcmthesis-2026`
  会复制整个模板目录（含 demo 资源），入口是 `main.tex`。
- 不改 `mcmthesis.cls`。需要版式/宏包调整时改生成后的 `main.tex` 导言区。

完整映射与注意事项见 `references/LaTeX模板-mcmthesis-2026.md`。
