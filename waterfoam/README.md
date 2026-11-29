# waterfoam

## 题面（可直接粘贴）

水面泡沫（深度差 + 时间衰减）。约束：泡沫强度由水深差与波峰高度共同决定且与解析式 ≤1e-9；泡沫随离开岸线距离指数衰减且积分与解析 ≤1%；时间上按衰减常数回落（≤1e-9）；强度钳制到 [0,1]；10 万像素不超过 500 ms；非法衰减常数可区分报错。 工作目录为仓库内的 waterfoam/。 验收：cd waterfoam && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd waterfoam && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：图形渲染
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
