# terrainskirt

## 题面（可直接粘贴）

地形裙边（接缝填充）。约束：裙边顶点从地形边界向下延伸深度可配且与解析式 ≤1e-12；裙边三角形数 = 边界边数 × 2（≤1e-12）；裙边不与地形内部相交（可测）；边界绕序与地形一致；1 万边不超过 400 ms；非法深度可区分报错。 工作目录为仓库内的 terrainskirt/。 验收：cd terrainskirt && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd terrainskirt && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：图形渲染
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
