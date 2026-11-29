# sundisc

## 题面（可直接粘贴）

日轮（角直径 + 边缘昏暗）。约束：角直径按参数换算为屏幕张角且与解析式 ≤1e-9；边缘昏暗遵循 limbdarkening 公式且中心亮度为 1（≤1e-6）；亮度在盘外为 0（≤1e-12）；盘内亮度单调递减；10 万次求值不超过 300 ms；非法角直径可区分报错。 工作目录为仓库内的 sundisc/。 验收：cd sundisc && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd sundisc && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：图形渲染
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
