# 提交前阶段：Report on Use of AI（美赛 MCM/ICM · Markdown 版）

> **载体**：写作与审阅阶段的产物是 **Markdown**（`paper.md`、`ai_usage_log.md`、`AI_Use_Report.md`）——本模块只核验 Markdown，不碰 docx。
> PDF 交付走 `tools/latex` 链：终审通过且用户要求后执行 `references/终稿导出与交付冻结.md` —— `paper.md` → LaTeX → 编译 → 校验（≤25 页、字体嵌入、DPI）→ 合并成以控制号命名的单个 PDF，`Report on Use of AI` **附在正文之后**（不占 25 页）。**交接后 md 冻结，改动只进 LaTeX**。
> 一致性审计 `ai_report_audit.py` 直接核验 Markdown，不需要先转 Word/PDF。

## 定位

本阶段是「使用了 AI 工具」时**提交前必做**的合规收尾，只做三件事：

1. 核对并落定 `paper.md` **正文中对 AI 工具的行内引用**（如 `We used ChatGPT (OpenAI, 2026) to ...`）；
2. 核对 References 中**已列出使用的 AI 工具条目**；
3. 依据整个解题过程留痕，生成 `AI_Use_Report.md`（即 COMAP 要求的 `Report on Use of AI`），排版时置于 25 页之后。

核心口径遵循 COMAP 官方 AI 政策：**使用 AI 必须透明披露**——在正文中按标准引用格式注明，并在 25 页后附使用报告；团队对 AI 参与完成的内容**逐项人工审查与核实**。本阶段不做"删记录、掩盖使用"的动作，而是把真实协作过程整理成规范、可核验、不泄露隐私的环节化记录。

## 本模块文件

```text
references/AI使用报告/
  README.md               # 本文件：触发、产物、流程（美赛版）
  规范与红线.md            # COMAP AI 政策要点 + 禁止动作 + 合规口径
  报告结构模板.md           # 报告正文结构与逐表填写规则（含三档使用程度；含留痕表字段）
  一致性自检清单.md         # 报告 ↔ 正文引用 ↔ References ↔ 留痕 ↔ 代码 的前后对应检查
  scripts/ai_report_audit.py  # 可执行的一致性审计（直接核验 Markdown：paper.md / AI_Use_Report.md）
```

## 产物（本 skill 自动产出，均为 Markdown）

1. `PROJECT_ROOT/ai_usage_log.md` —— AI 使用留痕（贯穿各阶段，见下方"留痕"）；
2. `paper.md` 正文中的 **AI 行内引用** + **References 中的工具条目**（由论文手在撰写参考文献时落定）；
3. `PROJECT_ROOT/AI_Use_Report.md` —— `Report on Use of AI` 正文，按 `报告结构模板.md` 组织。

**提交前收尾**：用 `tools/latex` 把 `paper.md` 编译为单 PDF（≤ 25 页，页眉 `Team # <控制号>, Page X of Y`），`AI_Use_Report.md` 单独编译后合并附在正文之后；最终提交文件名为控制号（见 `references/终稿导出与交付冻结.md`）。

Markdown 一致性审计随时可运行：
`python <SKILL_ROOT>/references/AI使用报告/scripts/ai_report_audit.py <PROJECT_ROOT>`（默认核验 `<PROJECT_ROOT>/paper.md` 与 `<PROJECT_ROOT>/AI_Use_Report.md`，可用 `--paper`/`--report` 指定其他文件名）。

- **声明使用了 AI**：报告『是否使用』写 `Yes`（或加 `--used-ai`），脚本强制检查正文行内引用、
  References 工具条目与报告结构。
- **确未使用 AI**：报告写 `No`（或加 `--no-ai`），脚本按 COMAP 政策**豁免**正文引用与
  References 条目检查——**"没有 AI 引用"在这一分支是 PASS，不是 FAIL**（不得为了让门禁变绿
  而在论文里虚构 AI 引用）；同时会核对"声明 No 但留痕/正文出现 AI"这类矛盾。

## 触发与前置

- 触发：本队解题过程使用了 AI 工具（本 skill 工作流全程由 AI 辅助，通常即视为使用）。
- 可跳过：本队全程确未使用任何 AI 工具（极为罕见；需与 `ai_usage_log.md` 一致）。
- 时机：论文（含 Summary Sheet）定稿、指导教师终审通过后、正式提交前。
- 前置输入：`ai_usage_log.md`（完整）、`paper.md`（含 AI 行内引用与 References 条目）、代码/结果/图表/附录清单。
- 若 `ai_usage_log.md` 缺失或为空：先不生成报告，回到各阶段补记；**禁止凭印象补造时间与提示词**。

## 官方要求速记（以当届官网原文为准）

1. **引用**：所有外部来源必须行内引用并在 References 列出——**AI 工具同样适用**。OpenAI 官方给出的 ChatGPT 引用格式示例：
   `OpenAI. (2026). ChatGPT (Version 4o) [Large language model]. https://chat.openai.com/`
2. **报告**：使用 AI 的团队必须在 25 页**之后**附加 `Report on Use of AI`，说明是否使用、用了哪些工具、用于什么目的、如何核验 AI 输出。**该报告无页数限制，不计入 25 页**。
3. **不披露的后果**：隐瞒或虚假披露违反 COMAP 政策，可能导致取消评奖资格。

> ⚠️ 具体措辞与格式以当届官方 Instructions 为准；本模块按"团队主导 + AI 辅助 + 逐项人工审查核验"组织。

## 留痕（贯穿，不是提交前补）

各阶段**门禁通过（冻结）时**，由指导教师向 `PROJECT_ROOT/ai_usage_log.md` 追加该阶段 AI 使用记录，字段见 `报告结构模板.md` 第 1 节（编号/阶段环节/时间/工具/参与内容摘要/提示词摘要/处置/对应文件与论文位置/核验）。**禁止到提交前凭印象补记**。

## 执行流程（简版，正文细节照 `规范与红线.md` / `报告结构模板.md`）

1. **定口径并提交用户确认**：是否使用 AI；使用程度档位（三档）；AI 工具名称/版本；比赛与起止时间；`ai_usage_log.md` 是否完整。**工具与时间必须由用户提供/确认，不得编造**。
2. **回读事实源**：读 `ai_usage_log.md`、`paper.md` 中的 AI 引用与 References 条目、`results/`、附录清单，整理"时间/提示词摘要/AI 输出与处置/核验位置"事实清单。
3. **起草 `AI_Use_Report.md`**：按 `报告结构模板.md` 成稿：①是否使用；②工具清单；③使用环节总表；④分环节使用记录；⑤提示方式与典型交互；⑥人工贡献与核验。
4. **一致性自检**：按 `一致性自检清单.md` 逐项核对（正文引用 ↔ References ↔ 报告 ↔ 留痕 ↔ 代码是否对应、时间线是否合理、有无"声明未使用但留痕有使用"的矛盾）。
5. **提交用户审核**：工具名/版本、每环节时间与提示词摘要、采纳/弃用、人工贡献，均须用户确认。未通过不冻结。
6. **（交付）转 LaTeX 并合并**：按 `references/终稿导出与交付冻结.md` 把 `paper.md` 与 `AI_Use_Report.md` 编译并合并成单个 PDF（控制号命名），报告置于正文之后；校验页数、字体嵌入与匿名性。Markdown 一致性审计已在第 4 步用 `ai_report_audit.py` 完成。
7. **回检**：正文 AI 引用与报告"用途/工具名"口径一致；References 工具条目齐全；报告在 25 页**之后**且未占用正文页数。

## 门禁（全部通过才算完成）

- `ai_usage_log.md` 完整覆盖各冻结环节，且与报告逐条对应；
- `paper.md` 正文有 AI 行内引用，References 中列出全部使用过的 AI 工具；
- `AI_Use_Report.md` 各部分齐全并经用户审核；
- `ai_report_audit.py` 退出码 0（未使用 AI 时脚本按政策豁免引用检查，仍需退出码 0；或 WARN 已人工确认）；
- 报告中无身份信息、账号、密钥、内网地址与未脱敏原始对话。

## 红线（详见 `规范与红线.md`）

- 禁止虚构工具、时间、环节或人工动作；
- 禁止用"未使用 AI"掩盖实际使用（正文无引用 + 报告不交）；
- 禁止把未经人工审查核实的 AI 生成内容直接作为核心建模成果提交；
- 禁止原样附入原始对话全文（环节化、脱敏化摘录；原始记录团队留存备查）；
- 练习/模拟记录不得冒充正式竞赛期间记录——正式参赛须在竞赛期间实时更新留痕。
