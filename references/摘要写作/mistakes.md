# Summary Sheet 常见误区（M1~M16）

> 每条给出：**表现 → 后果 → 修正动作**。编号与 [checklist.md](checklist.md)、[templates.md](templates.md)、[摘要写作方法论.md](摘要写作方法论.md) 互引。

---

## 一、内容类

### M1 · 只写过程不写结果

| 项 | 内容 |
|---|---|
| **表现** | 每问都是 "we analyze the data and build a model"，没有数值 |
| **后果** | 评委看完不知道你算出了什么，等同没做（清单 A5 ✗） |
| **修正** | 每问末尾加一句数值 + 单位 + 对比基准；数值从 `results/` 取 |

```
❌ For Question 1, we analyze the historical data and establish a forecasting model.

✅ For Question 1, a seasonal ARIMA fit gives RMSE = 0.032 on the held-out weeks,
   45% below the seasonal-naive baseline.
```

### M2 · 方法笼统

| 项 | 内容 |
|---|---|
| **表现** | "a mathematical model"、"an optimization approach"、"using AI methods" |
| **后果** | 术语精度 = 工作落地度，笼统即显得没做（清单 C4 ✗） |
| **修正** | 写到算法全名与关键配置（entropy-weighted TOPSIS、GA with tournament selection） |

### M3 · 照抄题面 / 结构不对应

| 项 | 内容 |
|---|---|
| **表现** | Opening 直接复制题目第一句；或子问题合并、漏问、顺序颠倒 |
| **后果** | 看不出你们的理解深度；评委无法对应题目评分（清单 A2/A3/C6 ✗） |
| **修正** | Opening 写"我们如何界定"；按题目子问题顺序一段一问 |

### M4 · 各问之间无衔接

| 项 | 内容 |
|---|---|
| **表现** | 三问像三篇独立短文，没有递进 |
| **后果** | 缺乏整体性（清单 B2 ✗） |
| **修正** | 用 `Building on the Question 1 model, ...` / `We then extend ... to ...` 接力 |

### M5 · 篇幅失控

| 项 | 内容 |
|---|---|
| **表现** | 溢出到第 2 页；或只有半页、信息量不足 |
| **后果** | 前者违反"单独 1 页"的结构要求，后者信息不够（清单 E2 ✗） |
| **修正** | 目标 350–600 词；超页按 T7 的删减优先级删；绝不删数值与验证句 |

### M6 · 单位缺失或单位不统一

| 项 | 内容 |
|---|---|
| **表现** | 数字后面没有单位；同一量一处写 MW 一处写 kW |
| **后果** | 量纲不清，可信度打折（清单 D2 ✗） |
| **修正** | 每个数值带单位；全文与 `术语表格.md` 一致 |

---

## 二、美赛特有关

### M7 · 没有 Justification（最高频）

| 项 | 内容 |
|---|---|
| **表现** | 只说用了什么模型，不说为什么 |
| **后果** | 官方要求 "motivating or justifying the model"，缺失即降档（清单 B3 ✗） |
| **修正** | 每问补一句：候选对比 + 结合数据规模/结构/题目约束的理由（T5） |

### M8 · 没有验证句

| 项 | 内容 |
|---|---|
| **表现** | Summary 里完全没有 error / sensitivity / stability |
| **后果** | 官方三项点名要求，缺失是明显缺口（清单 A6 ✗） |
| **修正** | 压进 1–3 句：`RMSE = ...`；`±10% perturbation → ≤ X% change`；`50 seeds → X% band` |

### M9 · Strengths 全写、Weaknesses 不写

| 项 | 内容 |
|---|---|
| **表现** | 只夸不批，或只写 "the model has some limitations" |
| **后果** | 官方要求 strengths **or** weaknesses，写不出具体局限显得不成熟 |
| **修正** | 一句具体局限 + 量化影响：`under a policy shock the error grows to 18%` |

### M10 · 验证只用形容词

| 项 | 内容 |
|---|---|
| **表现** | "the model is robust / stable / accurate" |
| **后果** | 没有证据的判断等于没写（清单 A6/D7 ✗） |
| **修正** | 形容词后必须跟数值或条件 |

### M11 · 关键词与正文不一致 / 数量不对

| 项 | 内容 |
|---|---|
| **表现** | Keywords 用了正文没出现的词；或只有 2 个、超过 6 个 |
| **后果** | 术语不统一（清单 E3 ✗） |
| **修正** | 3–6 个，与 `术语表格.md` 逐字一致 |

---

## 三、表达与规范类

### M12 · 数值与正文/代码输出不一致

| 项 | 内容 |
|---|---|
| **表现** | Summary 里的数字在 `results/` 里找不到，或精度不同 |
| **后果** | **数据造假嫌疑**，最严重的一类（清单 D1/F3 ✗） |
| **修正** | 逐项回 `results/` 核对；精度保留 2–4 位有效数字 |

### M13 · 照抄他人 / 往年摘要

| 项 | 内容 |
|---|---|
| **表现** | 从 O 奖论文或网络复制句子 |
| **后果** | **取消评奖资格**（红线） |
| **修正** | 只学 `Summary语料.md` 的结构与信息密度，句子全部自写 |

### M14 · 改写时事实失真（改写模式）

| 项 | 内容 |
|---|---|
| **表现** | 改了数值、新增正文没有的结论、把局部方法放大到全文 |
| **后果** | 事实保真破裂（清单 G1~G3/G7 ✗） |
| **修正** | 改写只优化表达；数值、模型名、适用问号范围逐项比对原稿与正文 |

### M15 · 语义绕句 / 一句话读不出主谓宾

| 项 | 内容 |
|---|---|
| **表现** | "Based on the comprehensive consideration of various factors, the model, which ... , is ..." |
| **后果** | 30 秒阅读路径下评委直接跳过 |
| **修正** | 拆成短句，主动语态，一句一个信息 |

### M16 · Summary 里放公式 / 整表 / 图号

| 项 | 内容 |
|---|---|
| **表现** | 插入 `$$...$$`、整张结果表、"see Figure 3" |
| **后果** | 占用最贵的一页且不可读（清单 D6 ✗） |
| **修正** | 公式文字点名，数值用行内记号；表格与图号全部下沉正文 |

### M17 · 防御性写作（自我否定）

| 项 | 内容 |
|---|---|
| **表现** | `unfortunately / merely / only achieves / we could not / due to time constraints / fails to`；收束句写"当然仍有不足"；把局限写在贡献之前 |
| **后果** | 主动替评委攻击自己，削弱最强的结果（清单 H2/H3 ✗） |
| **修正** | 删自弱词；局限改写成"适用边界 + 量化后果 + 缓解"；收束句给 takeaway；见 `references/论文叙事/反防御写作.md` §2、§4.1 |

### M18 · 报告式流水账（按过程顺序）

| 项 | 内容 |
|---|---|
| **表现** | `We first analyze ... then build ... finally give ...`；按"我们做了哪几步"组织 Summary |
| **后果** | 像实验日志，不像论文；评委看不到论证主线（清单 H4 ✗） |
| **修正** | 按问题界定 → 方法 → 结果 → 验证 → takeaway 组织；见 `references/论文叙事/去报告化.md` §1.4 |

---

## 四、英文写作类（AI 味）

| 编号 | 表现 | 修正 |
|---|---|---|
| **E1** | `Firstly ... Secondly ... Finally ...` 贯穿全文 | 用 `For Question 1, ...` / `Building on this, ...` |
| **E2** | `delve into` / `underscore` / `pivotal` / `plays a vital role` | `examine` / `show` / 直接给数值 |
| **E3** | `The results are very good and the model performs excellently` | 删形容词，给证据 |
| **E4** | `This research is of great theoretical and practical significance` | 删掉，或换成一句具体可迁移场景 |
| **E5** | 每段开头句式雷同 | 一段以问题开头、一段以数值开头、一段以转折开头 |
| **E6** | 中文字符或中文标点残留 | 定稿前全局搜中文字符，标点改半角 |

---

## 五、最高频 TOP 5（写完必查）

1. **M1** 某问没给数值
2. **M7** 没有 justification
3. **M8** 没有验证句
4. **M3** Opening 照抄题面
5. **M5** 超过一页
