# Summary Sheet 英文句式模板库

> 用法：按"句子级模板"选句，按"段落级技巧 T1~T8"改段。所有模板都是**骨架**，填入的必须是自己题目的真实数值（来自 `results/`，不得臆造）。
> 与 [摘要写作方法论.md](摘要写作方法论.md) 的原则编号、[checklist.md](checklist.md) 的清单编号互引。

---

## 一、句子级模板（按位置索引）

### 1. Opening（问题界定 + 整体路线）

| 范式 | 模板 | 说明 |
|---|---|---|
| **A 界定型（推荐）** | `We interpret this problem as [scoped statement] and develop a [framework] that [overall mechanism].` | 说明你们如何限定题目的模糊处 |
| **B 目标型** | `The goal of this paper is to [objective] under [main constraint], which we address in three stages.` | 直接说目标与约束 |
| **C 边界型** | `We restrict attention to [scope / time span / region] because [reason], and build [framework] accordingly.` | 明确研究边界 |

```
✅ We interpret the problem as a capacity-constrained dispatch task over a 24 h horizon,
and build a three-stage framework: demand estimation, fleet allocation, and policy stress
testing.

❌ This paper studies the problem given in the contest statement.
```

### 2. Task（每问要什么）

- `For Question 1, we must determine [deliverable] given [constraint].`
- `Question 2 asks for [deliverable], which requires [key difficulty].`
- `For Question 3, the task shifts to [deliverable] under [changed condition].`

### 3. Method + Justification（方法 + 为什么）

> 美赛核心：**每问都要有一句 justification**。

| 场景 | 模板 |
|---|---|
| 对比选型 | `Three candidates were considered. [A] is fast but cannot represent [limitation]; [B] handles [feature] at the cost of [drawback]; we adopt [C] because [reason].` |
| 数据驱动 | `With only [N] observations, [complex model] overfits, so we use [simpler model].` |
| 规模驱动 | `Because the instance has [N] integer variables, an exact MILP is infeasible within the time budget, so we use [heuristic] and bound it against the LP relaxation.` |
| 递进关系 | `Building on the Question 1 model, we extend it by [extension] to handle [new requirement].` |

### 4. Result（数值结果）

- `This yields [value] [unit], [X]% [above/below] the [baseline].`
- `The optimal [quantity] is [value] [unit], achieved at [condition].`
- `Across the [N] scenarios, [metric] ranges from [min] to [max] [unit], with a median of [value].`
- `The ranking places [option A] first in [n] of the [m] scenarios.`

### 5. Finding（说明了什么）

- `The result shows that [substantive finding], which implies [implication for the stakeholder].`
- `Two features drive most of the variation: [feature 1] and [feature 2].`
- `Contrary to the linear benchmark, [nonlinear finding].`

### 6. Validation（误差 / 灵敏度 / 稳定性）

- `Against [benchmark / truth], the model attains RMSE = [value] and MAPE = [value]%.`
- `Perturbing [parameter] by ±10% changes [output] by at most [X]%, so [conclusion].`
- `Across [N] random seeds the objective varies within a [X]% band, and the scenario ranking is unchanged in all but [n] cases.`
- `The framework degrades when [condition]: under [shock], the error grows to [value].`

### 7. Strength / Limitation（反防御：写适用边界，不写自我否定）

- `The main strength is [strength], because [evidence].`
- `The model applies within [scope]; outside it, [quantified consequence], and [recalibration / mitigation action].`
- 不要写 `unfortunately / merely / we could not / due to time constraints / our model is weak`（见 `references/论文叙事/反防御写作.md` §2、§4.1）。

### 8. Keywords

- `Keywords: [term1], [term2], [term3], [term4]`（3–6 个，与 `术语表格.md` 逐字一致）

---

## 二、段落级改写技巧（T1~T8）

### T1 · 公式清零（模型公式一律文字点名）

```
❌ We minimize $$Z = \sum_i c_i x_i$$ subject to ...

✅ We minimize total allocation cost subject to capacity and integrality constraints.
```

参数与数值可保留为行内记号：`the weight α is set to 0.35`。

### T2 · 去重复衔接（删掉每问都一样的套话）

```
❌ Firstly, we analyze the data. Secondly, we build a model. Thirdly, we solve it.

✅ We estimate demand from the 2019–2023 records, then allocate the fleet by a
   capacity-constrained assignment solved with CP-SAT.
```

### T3 · 补对比基准（让数值有意义）

```
❌ The model achieves an accuracy of 95%.

✅ The model reaches 95.6% accuracy, 8.2 points above the nearest-neighbour baseline.
```

### T4 · 把定性改定量（删模糊词，留证据）

```
❌ The result is very accurate and the model performs well.

✅ The relative error is 2.1% on the held-out set and 3.4% under a ±10% demand shock.
```

### T5 · 补 Justification（美赛最常缺的一句）

```
❌ We use a genetic algorithm.

✅ We use a genetic algorithm: the instance has 200 integer variables, where exact
   branch-and-bound exceeds the time budget; the GA reaches 98.7% of the LP bound in 40 s.
```

### T6 · 统一术语与单位

同一概念在 Summary 与正文里只能有一个名字；数值必须带单位；不要一会儿 `weight` 一会儿 `coefficient`。

### T7 · 压到一页（删减优先级）

删减顺序：**背景铺陈 → 重复衔接 → 过程细节 → 次要问的方法细节 → 附录式说明**。
**绝不删**：每问的关键数值、验证句、Keywords。

### T8 · 长枚举的取舍

题目若要求列出 N 个对象的结果，Summary 里给**区间 / 中位数 / 最优者**即可，完整清单下放正文。

---

## 三、AI 味句式黑名单（Summary 场景）

| ❌ 不要写 | ✅ 改写成 |
|---|---|
| `This paper delves into ...` | `We formulate ...` |
| `It is worth noting that the results are good.` | （删掉，直接给数值） |
| `The model has broad application prospects.` | `The framework transfers directly to [concrete setting].` |
| `In conclusion, this research is of great significance.` | （删掉，用一句具体结论收尾） |
| `Firstly ... Secondly ... Thirdly ...` | `For Question 1, ... / Building on this, ...` |
| `We carefully analyzed and comprehensively studied ...` | `We estimate ... and find ...` |

---

## 四、一段完整示例（骨架，勿照抄）

```
We interpret this problem as a capacity-constrained dispatch task over a 24 h horizon and
build a three-stage framework: demand estimation, fleet allocation, and policy stress
testing.

For Question 1, we estimate demand with a seasonal ARIMA model because the series shows a
clear weekly cycle (ACF peak at lag 7); the fitted model gives RMSE = 0.032 on the held-out
weeks, 45% below the seasonal-naive baseline. For Question 2, we allocate the fleet by a
capacity-constrained assignment: an exact MILP is infeasible for the 200-node instance, so we
use a genetic algorithm that reaches 98.7% of the LP bound in 40 s, giving a total cost of
12.563 million USD. For Question 3, we stress-test the policy by perturbing demand by ±20%;
the ranking of the five candidate policies is unchanged in four of the five cases, and the
preferred policy remains optimal up to a 14% demand shock.

The main strength of the framework is that the sensitivity bound avoids re-simulation for
each scenario. The model applies within a stationary-demand horizon; under a policy shock the
forecast error rises to 18%, so the framework should be recalibrated on post-shock data.

Keywords: capacity-constrained dispatch, seasonal ARIMA, genetic algorithm, sensitivity
analysis
```
