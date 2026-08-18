# prompts/robustness/ — 稳健性检验 Prompt 目录

> 按作业 Part A 要求：**每一项检验** = 一张独立的 Markdown，包含"检验目的 / Prompt（四要素）/ 结果摘要 / 我的观察"。

## 命名与清单

| 文件 | 检验 | 一句话目的 |
|:---|:---|:---|
| `R1.md` | 平行趋势正式检验 | 处理前系数联合检验（F 与 p 值） |
| `R2.md` | 安慰剂检验 | 随机处理时间/伪处理组，看伪估计分布 |
| `R3.md` | 替换结果变量 | `labor_productivity` 替代 `log_tfp` |
| `R4.md` | 改变控制变量集合 | 无/满/加 `firm_size` 三组对比 |
| `R5.md` | 改变聚类层级 | industry / province / 二维聚类 |
| `R6.md` | 极端值处理 | `log_tfp` 1%/99% winsorize 或双侧截尾 |
| `R7.md` | 样本调整 | 剔除电子行业 / 极值企业 / 缩短窗口 |
| `T1.md` | 处理变量测量 | 数字化强度替代 0/1 `digital` |
| `T2.md` | 异质性检验 | 行业 / 所有制 / 规模分组回归 |
| `T3.md` | 机制：能力互补性 | `digital × managerial_capability` 交互项 |
| `T4.md` | 排除竞争性解释 | `industry×year`（+`province×year`）固定效应 |

## 每张 MD 模板

```markdown
# 稳健性检验：R1 平行趋势正式检验

## 检验目的
[一句话：这条检验想排除什么威胁]

## Prompt（四要素）
[你实际发给 AI 的 prompt 全文，包含 目标/边界/验证/汇报]

## 结果摘要
- [关键数字：系数、F、p 值等]
- [图表：处理前是否平坦？]

## 我的观察
- 符合预期 / 异常之处
- 如果异常，可能原因是什么？下一步怎么改？
```

## 四要素 Prompt 模板（每张都要带）

```text
【目标】用 data/raw/digital_transformation_firm_panel.csv 估计/检验……
【边界】合成数据演示，结果不能解释为真实因果证据；不要虚构文献；只读 data/，不修改。
【验证】输出应包含……；系数符号与量级应……；若输出异常请说明。
【汇报】汇报：系数、标准误、显著性、样本量，以及你的观察。
```

> 汇总产物：`output/robustness_summary.md`（横轴 R1–R7/T1–T4，纵轴"结论是否稳健 / 观察 / 判断"）。
