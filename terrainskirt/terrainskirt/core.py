"""terrainskirt 核心 API：地形裙边（接缝填充）。

坐标约定
--------
``border`` 是地形表面边界环 ``[(x0, y0), (x1, y1), ...]``（z = 0 平面），
按地形表面的绕序给出（不做重排，输出绕序与输入一致）。

裙边把每个边界点沿 -Z 方向拉出深度 ``depth``，每个边界点得到两个顶点::

    bottom[i] = (x_i, y_i, -depth)   # 裙边下缘
    top[i]    = (x_i, y_i,  0.0)     # 与地形相接的边界

``build`` 返回 ``bottom[0..M-1] + top[0..M-1]``，因此前 M 个顶点是下缘
（索引 0 的 z 恰为 ``-depth``），后 M 个顶点是边界；绕序与输入一致。

三角形
------
每条边界边对应一个四边形（裙边条带），四边形拆成 2 个三角形；裙边按双面
渲染计数（正面 + 背面），所以::

    triangles(border) = 2 (面) * 2 (三角形/四边形) * M = 4 * M

与 ``build`` 的 2M 个顶点一致。实现只用 Python 标准库。
"""

import math
import numbers

__all__ = ["TerrainSkirt"]


def _as_real(value, what):
    """把 value 转成有限 float；否则抛出可区分的 ValueError。"""
    if isinstance(value, bool) or not isinstance(value, numbers.Real):
        raise ValueError(
            "%s must be a real number, got %s" % (what, type(value).__name__)
        )
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("%s must be finite, got %r" % (what, result))
    return result


def _validate_depth(depth):
    """校验深度：必须是有限实数且严格大于 0。"""
    if isinstance(depth, bool) or not isinstance(depth, numbers.Real):
        raise ValueError(
            "depth must be a real number, got %s" % type(depth).__name__
        )
    value = float(depth)
    if not math.isfinite(value):
        raise ValueError("depth must be finite, got %r" % (value,))
    if value <= 0.0:
        raise ValueError("depth must be greater than 0, got %r" % (value,))
    return value


def _validate_border(border):
    """校验并复制边界环，返回 [(float, float), ...]，不修改入参。"""
    if isinstance(border, (str, bytes)):
        raise ValueError("border must be a sequence of (x, y) points")
    try:
        points = list(border)
    except TypeError:
        raise ValueError(
            "border must be a sequence of (x, y) points"
        ) from None
    if not points:
        raise ValueError("border must contain at least one point")

    result = []
    for index, point in enumerate(points):
        if isinstance(point, (str, bytes)):
            raise ValueError(
                "border[%d] must be an (x, y) pair, got a string" % index
            )
        try:
            size = len(point)
            x_raw, y_raw = point[0], point[1]
        except (TypeError, KeyError, IndexError):
            raise ValueError(
                "border[%d] must be an (x, y) pair" % index
            ) from None
        if size != 2:
            raise ValueError(
                "border[%d] must be an (x, y) pair, got %d coordinates"
                % (index, size)
            )
        x = _as_real(x_raw, "border[%d].x" % index)
        y = _as_real(y_raw, "border[%d].y" % index)
        result.append((x, y))
    return result


def _orient(ax, ay, bx, by, cx, cy):
    """二维有向面积（叉积），符号给出 c 相对 a->b 的侧别。"""
    return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)


def _properly_overlap(a, b, c, d):
    """两线段是否在相对内部真正重叠。

    仅共享端点 / 端点搭在另一段上（T 形接触）不算；共线且有正长度重叠、
    或交点为两段内部（X 形穿越）才算。裙边都是竖直条带，其投影相交与
    条带内部相交等价。
    """
    ax, ay = a
    bx, by = b
    cx, cy = c
    dx, dy = d

    o1 = _orient(ax, ay, bx, by, cx, cy)
    o2 = _orient(ax, ay, bx, by, dx, dy)
    o3 = _orient(cx, cy, dx, dy, ax, ay)
    o4 = _orient(cx, cy, dx, dy, bx, by)

    if o1 == 0.0 and o2 == 0.0 and o3 == 0.0 and o4 == 0.0:
        # 共线：检查一维投影是否有正长度重叠。
        if (ax == bx and ay == by) or (cx == dx and cy == dy):
            return False
        if abs(bx - ax) >= abs(by - ay):
            p0, p1 = sorted((ax, bx))
            q0, q1 = sorted((cx, dx))
        else:
            p0, p1 = sorted((ay, by))
            q0, q1 = sorted((cy, dy))
        return min(p1, q1) > max(p0, q0)

    # 严格穿越：每条线段都把另一条的两个端点分到严格两侧。
    return (
        o1 != 0.0
        and o2 != 0.0
        and o3 != 0.0
        and o4 != 0.0
        and (o1 > 0.0) != (o2 > 0.0)
        and (o3 > 0.0) != (o4 > 0.0)
    )


class TerrainSkirt:
    def build(self, border, depth):
        """构建裙边顶点。

        返回 ``[(x, y, z), ...]``，共 ``2 * len(border)`` 个：先全部下缘顶点
        ``(x_i, y_i, -depth)``，再全部边界顶点 ``(x_i, y_i, 0.0)``。z 与解析式
        精确一致（仅一次取负，误差为 0）。
        """
        points = _validate_border(border)
        down = _validate_depth(depth)
        bottom = [(x, y, -down) for x, y in points]
        top = [(x, y, 0.0) for x, y in points]
        return bottom + top

    def triangles(self, border):
        """裙边三角形数量：``4 * len(border)``（双面条带，每边 2 个）。"""
        points = _validate_border(border)
        return 4 * len(points)

    def intersects(self, border, depth):
        """裙边是否自交（不把相邻条带共享的竖直缝当作自交）。

        所有条带都从边界竖直向下延伸，条带内部相交当且仅当两条边界边在
        平面内真正穿越或共线正长度重叠（相邻边只共享端点，不算）。
        """
        points = _validate_border(border)
        _validate_depth(depth)
        count = len(points)
        if count < 3:
            return False

        edges = []
        for index in range(count):
            a = points[index]
            b = points[(index + 1) % count]
            if a == b:  # 零长度边（如闭合环重复首点）没有面积，跳过。
                continue
            edges.append(
                (
                    min(a[0], b[0]),
                    max(a[0], b[0]),
                    min(a[1], b[1]),
                    max(a[1], b[1]),
                    a,
                    b,
                )
            )

        if len(edges) < 2:
            return False

        # 以 x 区间做扫描线粗筛，避免简单边界上的 O(M^2) 全配对。
        edges.sort(key=lambda e: e[0])
        active = []
        for edge in edges:
            min_x, max_x, min_y, max_y = edge[0], edge[1], edge[2], edge[3]
            active = [other for other in active if other[1] >= min_x]
            for other in active:
                # 内部重叠要求在某一轴上区间严格重叠；仅端点相碰的
                # （相邻边、共线但首尾相接）直接排除。
                if not (
                    (min_x < other[1] and other[0] < max_x)
                    or (min_y < other[3] and other[2] < max_y)
                ):
                    continue
                if _properly_overlap(edge[4], edge[5], other[4], other[5]):
                    return True
            active.append(edge)
        return False
