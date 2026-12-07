# Summary Sheet 改写教学案例（英文）

> 三个案例覆盖三种典型起点：**平淡稿 → 合格稿 → O 奖水准稿**。
> 每案给出：**原始稿（教学用虚构稿） → 诊断（编号） → 改写稿 → 改动说明（对应原则/模板 T#/清单 X/误区 M#）**。
> 案例中的数值均为教学虚构，仅示范写法；实战中必须替换为自己 `results/` 的真实输出。

---

## 案例 1 · 平淡稿 → 合格稿（MCM B 离散优化）

### 原始稿

```
This paper studies the problem of scheduling. We build a mathematical model and use an
optimization approach to solve it. After careful analysis, we get good results. The model
is very useful and has broad application prospects. We also do sensitivity analysis, and
the results show that our model is robust.

Keywords: optimization, scheduling, model
```

### 诊断

| 编号 | 问题 |
|---|---|
| **M2 / C4** | 方法笼统："a mathematical model"、"an optimization approach" |
| **M1 / A5** | 无任何数值结果 |
| **M7 / B3** | 没有 justification |
| **M10** | 验证只写 "robust"，无证据 |
| **E2** | "has broad application prospects"、"very useful" 属 AI 味套话 |
| **M11 / E3** | Keywords 笼统、与正文术语不一致 |

### 改写稿

```
We interpret the problem as a shift-scheduling task with 14-day horizons, 6 nurse grades,
and a hard coverage floor on each ward; we solve it as an integer program and validate the
solution against an LP relaxation bound.

For Question 1, we formulate the roster as a mixed-integer program with coverage, rest, and
skill-mix constraints. Because the weekday instance has 1,680 integer variables, we solve it
with CP-SAT, which closes the gap to 0.8% of the LP bound within 90 s and returns a total
labour cost of 41,320 USD per week — 12.4% below the manual roster supplied with the problem.
For Question 2, we add a fairness term that penalises the spread of night shifts; the cost
increases by 3.1% while the Gini coefficient of night-shift allocation falls from 0.42 to
0.17. For Question 3, we re-solve under a 15% absenteeism shock and find that the two-tier
float pool keeps coverage feasible in 92% of simulated weeks, versus 61% for the base roster.

Perturbing the demand parameter by ±10% moves total cost by at most 3.2%; across 50 random
seeds the objective varies within a 0.8% band, so the scenario ranking is stable. The main
limitation is the assumption of stationary demand: under a policy shock, the cost advantage
over the manual roster shrinks to 4.5%.

Keywords: nurse rostering, mixed-integer programming, CP-SAT, fairness constraint,
sensitivity analysis
```

### 改动说明

| 改动 | 依据 |
|---|---|
| 方法具体化（MIP + CP-SAT + 约束类型） | 原则 4 / 清单 C4 / 误区 M2 |
| 每问补数值 + 单位 + 基准 | 原则 3 / 清单 A5 / 模板 T3 |
| 补规模驱动的选型理由 | 原则 5 / 清单 B3 / 模板 T5 |
| 验证句改数值化 | 清单 A6 / 误区 M10 |
| 删套话、补具体局限 | 误区 M9 / E2（AI 味黑名单） |
| Keywords 换成方法名 + 专属概念 | 维度 8 / 清单 E3 |

---

## 案例 2 · 合格稿 → O 奖水准（MCM C 数据洞察）

### 原始稿（结构完整但信息密度不足）

```
In this paper, we analyze the trading data and build models to find the best trading
strategy. We first preprocess the data, then use a neural network to predict prices, and
then design a decision model to trade. We test our model and the results are good. We also
perform sensitivity analysis. Finally, we write a memo for the trader.

Keywords: neural network, trading strategy
```

### 诊断

| 编号 | 问题 |
|---|---|
| **M1** | 有流程无数值：整段没有一个数字 |
| **M4** | 各问之间无接力（"first ... then ... finally" 流水账） |
| **M7** | 没说为什么用神经网络、为什么这样决策 |
| **M8** | 没提验证指标 |
| **M5** | 篇幅过短（半页），信息量浪费了一页的一半 |
| **E1** | Firstly/Finally 流水式，AI 味重 |

### 改写稿

```
We treat the problem as a two-stage decision task under transaction costs: predict the
next-day and multi-day price paths, then trigger trades only when the expected gain clears
a cost-dependent threshold. All results use the five-year daily series supplied with the
problem.

For Question 1, we predict prices with an LM-trained BP network rather than a plain LSTM:
the sample has only 1,250 daily records per asset, where the LSTM overfits (validation
RMSE 0.081 vs. 0.034 for the network) and its $R^2$ on the held-out year is 0.991. Forecasts
run 1 day ahead for both assets, with 5-day horizons for gold and 7-day for bitcoin.
For Question 2, we turn forecasts into trades through a four-state decision model
(stand-by / buy / hold / sell). The trigger thresholds are set from the commission schedule:
2% (short-term) and 3% (long-term) for gold, 3.5% and 4.5% for bitcoin. Starting from
1,000 USD, the portfolio reaches 270,836 USD over five years, versus 41,200 USD for
buy-and-hold and 26,900 USD for a fixed-threshold rule.
For Question 3, sensitivity to the commission rate is asymmetric: raising bitcoin commissions
from 2% to 3% cuts the final value by 38%, while the same change for gold cuts it by 6%,
so the strategy's profitability is driven mainly by the bitcoin leg.

The main strength is that the threshold is derived from transaction costs rather than tuned
by grid search; the limitation is that the model assumes commissions are constant, which the
data contradict after month 41. A one-page memo to the trader follows in Section 8.

Keywords: LM-BP price forecasting, threshold trading rule, transaction cost, Sharpe ratio
```

### 改动说明

| 改动 | 依据 |
|---|---|
| Opening 写出"我们如何界定问题" | 原则 1 / 清单 A2 / 误区 M3 |
| 补候选对比（LM-BP vs LSTM）+ 数据规模理由 | 原则 5 / 模板 T5 |
| 全阈值与收益数值化 | 维度 1 / 清单 D4 / 模板 T3 |
| 敏感性给"非对称"结论 | 维度 4 / 清单 A6 |
| 一句具体局限（佣金非常数） | 清单 A7 / 误区 M9 |
| 删 Firstly/Finally 流水，改为 For Question N | 误区 E1 / 模板 T2 |

---

## 案例 3 · 改写模式：事实保真下的表达升级

> 场景：已有初稿，数值都对但写得绕、AI 味重、超页。**改写只动表达，不动任何事实。**

### 原始稿

```
It is worth noting that, based on the comprehensive consideration of various factors
affecting the system, this paper delves into the establishment of an evaluation model
which is of great significance. The model comprehensively utilizes the entropy weight
method and the analytic hierarchy process to determine the weights, and the results
show that the proposed approach is excellent and performs very well in all cases.

Keywords: evaluation, entropy, AHP
```

### 诊断

| 编号 | 问题 |
|---|---|
| **M15** | 语义绕句：首句 30 词读不出主谓宾 |
| **E2 / E4** | `delve into`、`it is worth noting`、`of great significance` 均为 AI 高频词 |
| **M2** | 没说评价对象、指标数、结果数值 |
| **M10** | "excellent / very well" 无证据 |
| **M11** | Keywords 笼统 |

### 改写稿（事实不变，表达重写）

```
We evaluate the maturity of a data-and-analytics system along three components — people,
technology, and process — using 12 quantifiable KPIs. Weights come from two independent
sources, entropy weighting and AHP, and the two scores are combined into a final maturity
level on the Capability Maturity Model scale; the two methods agree on 11 of the 12 KPI
rankings (Spearman $\rho$ = 0.91), which is why we report the combined score.

The assessment places the case company at Level 3.2 of 5. Re-optimising the maturity vector
toward the Level 4 surface requires a 23% increase in the process component and only a 6%
increase in technology, so process reform is the cheaper route. Sensitivity analysis shows
the level is stable to ±15% changes in individual KPI weights (final level varies by at most
0.2); it is most sensitive to the two people-component KPIs, whose combined weight is 0.41.

Keywords: D&A maturity model, entropy-AHP weighting, capability maturity level, KPI
```

### 改动说明

| 改动 | 依据 |
|---|---|
| 拆长句为主动短句 | 误区 M15 / 清单 C3 |
| 删 AI 高频词、换具体动词 | 误区 E2 / E4 |
| 补对象、指标数、结果数值 | 原则 3 / 清单 A5 |
| 把"很好"换成可验证的一致性证据 | 误区 M10 / 原则 8（未新增正文没有的证据） |
| **数值、模型名、结论全部保留原样** | 原则 8 / 清单 G1~G3（事实保真） |

---

## 案例 4 · 反例：一篇会直接降档的 Summary

```
This research is of great theoretical and practical significance. We comprehensively and
deeply studied the problem, which is very important in modern society. Through careful
analysis and repeated experiments, we obtained satisfactory results. The model we built
is robust, accurate, efficient, and has broad application prospects. In conclusion, this
paper makes a valuable contribution to the field.

Keywords: model, analysis, optimization, research
```

**为什么直接降档**：

1. 零数值 —— 评委读完全文不知道你算出了什么（M1，清单 A5 ✗）
2. 零方法名 —— "the model we built" 完全无法判断工作量（M2，清单 C4 ✗）
3. 无 justification、无验证（M7/M8）
4. 通篇 AI 高频词与套话（E2/E4）
5. Keywords 全是通用词，与正文无对应（M11）

**最低合格线**：三问各一句"方法 + 数值"，一句验证，一句具体局限，3–6 个真实 Keywords。
