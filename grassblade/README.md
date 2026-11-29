# grassblade

## 题面（可直接粘贴）

草叶网格与风场（全局风 + LOD 缝合）。约束：顶点数 = 2(段数+1) 且与解析式 ≤1e-12；风弯由全局风场（风速、风向）驱动，相邻叶片相位连续（差值有上界）且叶根不动（≤1e-12）；LOD 段数切换时两端顶点必须重合（裂缝 ≤1e-9）；叶片法线由相邻段叉积重算并与解析 ≤1e-6；1 万叶不超过 600 ms；非法段数可区分报错。 工作目录为仓库内的 grassblade/。 验收：cd grassblade && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd grassblade && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：图形渲染
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
