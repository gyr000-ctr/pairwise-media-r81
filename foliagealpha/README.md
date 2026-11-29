# foliagealpha

## 题面（可直接粘贴）

植被 alpha 测试与 Mip 衰减（alpha-to-coverage）。约束：alpha 覆盖率随 mip 级单调下降且与解析式 ≤1e-6；阈值可配且覆盖率 = clamp((alpha-threshold)/(1-threshold))；mip 级下不得整体消失（下限可配）；alpha=0 时覆盖率为 0（≤1e-12）；100 万像素不超过 500 ms；非法 mip 级可区分报错。 工作目录为仓库内的 foliagealpha/。 验收：cd foliagealpha && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd foliagealpha && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：图形渲染
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
