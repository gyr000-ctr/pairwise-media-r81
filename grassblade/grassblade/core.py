"""草叶网格与风场核心实现（仅使用 Python 标准库）。

解析约定
========

记段数为 ``S``（``S >= 1``），高度参数 ``h = i / S``（``i = 0..S``）：
``h = 0`` 为叶根，``h = 1`` 为叶尖。段数、顶点数与解析式严格对应：

    count(S) = 2 * (S + 1)

全局风场由风速 ``K``、风向 ``theta`` 与相位 ``phi`` 描述，单位风向为
``w = (cos(theta), sin(theta))``。

风弯标量::

    bend_offset(h, t) = K * h**2 * (1 + 0.5 * sin(2*pi*t + phi))

- ``bend_offset(0, t)`` 恒为 ``0.0``（叶根不动，误差为 0）；
- 对 ``h`` 单调递增：因子 ``1 + 0.5*sin(...) >= 0.5 > 0``；
- 对 ``t`` 光滑且周期为 1；相邻叶片相位差为 ``dt`` 时偏移差受
  ``2*pi*K*0.5*dt`` 约束（Lipschitz 连续）。

叶片网格：截面方向固定为世界 ``+X``，中心线为::

    c(h) = (bend * bend_offset(h, t) * w_x, bend * bend_offset(h, t) * w_y, h)

第 ``i`` 站左右顶点为 ``c(h) -/+ (width_at(h, width)/2, 0, 0)``，其中::

    width_at(h, width) = width * (1 - h)

叶根中心线在原点、宽度为 ``width``；叶尖宽度为 0。由于 ``h = 0`` 与
``h = 1`` 与段数无关，两种 LOD 段数的叶根/叶尖顶点逐位相同（裂缝为 0）。
为了让叶根顶点也与风场无关，网格使用相位 ``t = 0`` 的风弯（``h = 0``
处本就为 0，这只影响 ``h > 0`` 的弯曲幅度）。

顶点是 :class:`Vertex`（``tuple`` 子类，含 ``x/y/z`` 字段），构建结果为
``list``，长度 ``2*(S+1)``，顺序为 ``[left0, right0, left1, right1, ...]``。
"""

import math
from collections import namedtuple

__all__ = [
    "GrassBlade",
    "Vertex",
    "GrassBladeError",
    "SegmentTypeError",
    "SegmentRangeError",
    "InvalidWidthError",
    "InvalidBendError",
    "InvalidParameterError",
    "InvalidWindError",
    "build",
    "count",
    "bend_offset",
    "width_at",
]

_TAU = 2.0 * math.pi
_MAX_SEGMENTS = 1 << 20
_MISSING = object()


class GrassBladeError(ValueError):
    """草叶参数非法（基类，同时是 ValueError）。"""


class SegmentTypeError(GrassBladeError, TypeError):
    """段数类型非法（同时是 ValueError 与 TypeError）。"""


class SegmentRangeError(GrassBladeError):
    """段数取值非法。"""


class InvalidWidthError(GrassBladeError):
    """叶宽非法。"""


class InvalidBendError(GrassBladeError):
    """弯曲量非法。"""


class InvalidParameterError(GrassBladeError):
    """高度/时间等标量参数非法。"""


class InvalidWindError(GrassBladeError):
    """风场参数非法。"""


Vertex = namedtuple("Vertex", "x y z")

#: 构建结果中的顶点类型（保留别名，便于使用者判断）。
VERTEX_TYPE = Vertex


def _is_real(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _check_real(value, name, error=InvalidParameterError):
    if not _is_real(value):
        raise error("%s must be a real number, got %r" % (name, type(value).__name__))
    value = float(value)
    if not math.isfinite(value):
        raise error("%s must be finite, got %r" % (name, value))
    return value


def _check_segments(segments):
    if isinstance(segments, bool) or not isinstance(segments, int):
        raise SegmentTypeError(
            "segments must be an int, got %s" % type(segments).__name__
        )
    if segments < 1:
        raise SegmentRangeError("segments must be >= 1, got %d" % segments)
    if segments > _MAX_SEGMENTS:
        raise SegmentRangeError(
            "segments must be <= %d, got %d" % (_MAX_SEGMENTS, segments)
        )
    return segments


def _check_width(width):
    width = _check_real(width, "width", InvalidWidthError)
    if width <= 0.0:
        raise InvalidWidthError("width must be > 0, got %r" % width)
    return width


def _check_bend(bend):
    bend = _check_real(bend, "bend", InvalidBendError)
    if bend < 0.0:
        raise InvalidBendError("bend must be >= 0, got %r" % bend)
    return bend


def _check_h(h):
    h = _check_real(h, "h")
    if h < 0.0 or h > 1.0:
        raise InvalidParameterError("h must be in [0, 1], got %r" % h)
    return h


def _check_wind_speed(speed):
    speed = _check_real(speed, "wind_speed", InvalidWindError)
    if speed < 0.0:
        raise InvalidWindError("wind_speed must be >= 0, got %r" % speed)
    return speed


def _check_angle(angle, name):
    return _check_real(angle, name, InvalidWindError)


def _normalize(x, y, z):
    n = math.sqrt(x * x + y * y + z * z)
    if n == 0.0:
        return (0.0, 0.0, 1.0)
    inv = 1.0 / n
    return (x * inv, y * inv, z * inv)


class GrassBlade:
    """草叶网格生成器与全局风场。

    风场可按位置传入 ``GrassBlade(wind_speed, wind_direction, wind_phase)``，
    或使用关键字 ``wind_speed``/``speed``、``wind_direction``/``direction``、
    ``wind_phase``/``phase``，或 ``wind=(speed, direction)``。默认
    ``(1.0, 0.0, 0.0)``。
    """

    def __init__(self, wind_speed=_MISSING, wind_direction=_MISSING,
                 wind_phase=_MISSING, **kwargs):
        values = {
            "wind_speed": wind_speed,
            "wind_direction": wind_direction,
            "wind_phase": wind_phase,
        }

        if "wind" in kwargs:
            wind = kwargs.pop("wind")
            try:
                ws, wd = wind
            except (TypeError, ValueError):
                raise InvalidWindError(
                    "wind must be a (speed, direction) pair, got %r" % (wind,)
                )
            if wind_speed is _MISSING and wind_direction is _MISSING:
                values["wind_speed"] = ws
                values["wind_direction"] = wd

        for main, alias in (
            ("wind_speed", "speed"),
            ("wind_direction", "direction"),
            ("wind_phase", "phase"),
        ):
            if alias in kwargs:
                given = kwargs.pop(alias)
                if values[main] is _MISSING:
                    values[main] = given

        if kwargs:
            raise TypeError(
                "unexpected keyword argument(s): %s" % ", ".join(sorted(kwargs))
            )

        self.wind_speed = _check_wind_speed(
            1.0 if values["wind_speed"] is _MISSING else values["wind_speed"]
        )
        self.wind_direction = _check_angle(
            0.0 if values["wind_direction"] is _MISSING else values["wind_direction"],
            "wind_direction",
        )
        self.wind_phase = _check_angle(
            0.0 if values["wind_phase"] is _MISSING else values["wind_phase"],
            "wind_phase",
        )
        # 缓存单位风向，构建网格时无需三角函数。
        self._wx = math.cos(self.wind_direction)
        self._wy = math.sin(self.wind_direction)

    # ------------------------------------------------------------------ 风场
    def wind_vector(self):
        """返回单位风向 ``(w_x, w_y)``。"""
        return (self._wx, self._wy)

    def phase(self, t):
        """连续相位 ``2*pi*t + wind_phase``（不取模，保证相邻差值有界）。"""
        t = _check_real(t, "t")
        return _TAU * t + self.wind_phase

    def blade_phase(self, index, count):
        """第 ``index`` 片叶子的相位；相邻叶片差值恒为 ``2*pi/count``。"""
        if isinstance(index, bool) or not isinstance(index, int):
            raise InvalidParameterError(
                "index must be an int, got %s" % type(index).__name__
            )
        if isinstance(count, bool) or not isinstance(count, int):
            raise InvalidParameterError(
                "count must be an int, got %s" % type(count).__name__
            )
        if count <= 0:
            raise InvalidParameterError("count must be > 0, got %d" % count)
        return self.wind_phase + _TAU * index / count

    def bend_offset(self, h, t):
        """解析风弯偏移 ``K*h**2*(1 + sin(2*pi*t + phi)/2)``。"""
        h = _check_h(h)
        t = _check_real(t, "t")
        if h == 0.0:
            return 0.0
        return self.wind_speed * (h * h) * (
            1.0 + 0.5 * math.sin(_TAU * t + self.wind_phase)
        )

    # ------------------------------------------------------------------ 宽度
    def width_at(self, h, width):
        """线性收窄宽度 ``width * (1 - h)``（叶尖为 0）。"""
        h = _check_h(h)
        width = _check_width(width)
        return width * (1.0 - h)

    # ------------------------------------------------------------------ 网格
    def count(self, segments):
        """顶点数 ``2*(segments+1)``。"""
        segments = _check_segments(segments)
        return 2 * (segments + 1)

    def build(self, segments, width, bend, phase=0.0):
        """构建叶片网格，返回 ``2*(segments+1)`` 个 :class:`Vertex`。

        ``phase`` 为叶片相位（周期 1），默认 0，使叶根/叶尖顶点与 LOD
        段数及风场无关。
        """
        segments = _check_segments(segments)
        width = _check_width(width)
        bend = _check_bend(bend)
        phase = _check_real(phase, "phase")

        scale = bend * self.wind_speed * (1.0 + 0.5 * math.sin(
            _TAU * phase + self.wind_phase
        ))
        bx = scale * self._wx
        by = scale * self._wy
        half = width * 0.5

        verts = []
        append = verts.append
        for i in range(segments + 1):
            h = i / segments
            hh = h * h
            cx = bx * hh
            cy = by * hh
            tw = half * (1.0 - h)
            append(Vertex(cx - tw, cy, h))
            append(Vertex(cx + tw, cy, h))
        return verts

    def build_many(self, blades, segments, width, bend):
        """连续构建 ``blades`` 片叶子（供批量/性能场景使用）。"""
        if isinstance(blades, bool) or not isinstance(blades, int):
            raise InvalidParameterError(
                "blades must be an int, got %s" % type(blades).__name__
            )
        if blades < 0:
            raise InvalidParameterError("blades must be >= 0, got %d" % blades)
        if blades == 0:
            return []
        template = self.build(segments, width, bend)
        return [list(template) for _ in range(blades)]

    build_field = build_many
    build_blades = build_many
    field = build_many

    # ------------------------------------------------------------------ 法线
    def normal_at(self, h, bend, phase=0.0):
        """解析单位法线（截面方向为 +X）。"""
        h = _check_h(h)
        bend = _check_bend(bend)
        phase = _check_real(phase, "phase")
        scale = bend * self.wind_speed * (1.0 + 0.5 * math.sin(
            _TAU * phase + self.wind_phase
        ))
        # c'(h) = (2*scale*h*w_x, 2*scale*h*w_y, 1)；n = c'(h) x (1, 0, 0)
        ty = 2.0 * scale * h * self._wy
        return _normalize(0.0, 1.0, -ty)

    analytic_normal = normal_at

    def normals(self, segments, width, bend, phase=0.0):
        """由相邻段中心线叉积重算的逐顶点法线。

        返回长度 ``2*(segments+1)`` 的列表，与 :meth:`build` 的顶点一一
        对应。内点用中心差分、端点用三点单侧差分；由于中心线在 ``h`` 上
        是二次的，两种差分都是精确的，结果与 :meth:`normal_at` 在浮点
        误差内一致。
        """
        segments = _check_segments(segments)
        width = _check_width(width)
        bend = _check_bend(bend)
        phase = _check_real(phase, "phase")
        verts = self.build(segments, width, bend, phase)

        mids = []
        for i in range(segments + 1):
            left = verts[2 * i]
            right = verts[2 * i + 1]
            mids.append((
                (left.x + right.x) * 0.5,
                (left.y + right.y) * 0.5,
                (left.z + right.z) * 0.5,
            ))

        tangents = []
        if segments == 1:
            # 单段无内点：用同一二次中心线上的 h=0.5 补点求端点导数。
            scale = bend * self.wind_speed * (1.0 + 0.5 * math.sin(
                _TAU * phase + self.wind_phase
            ))
            mid = (scale * self._wx * 0.25, scale * self._wy * 0.25, 0.5)
            m0, m1 = mids[0], mids[1]
            tangents.append(tuple(
                4.0 * mid[k] - 3.0 * m0[k] - m1[k] for k in range(3)
            ))
            tangents.append(tuple(
                3.0 * m1[k] + m0[k] - 4.0 * mid[k] for k in range(3)
            ))
        else:
            for i in range(segments + 1):
                if i == 0:
                    a, b, c = mids[0], mids[1], mids[2]
                    tangents.append(tuple(
                        -3.0 * a[k] + 4.0 * b[k] - c[k] for k in range(3)
                    ))
                elif i == segments:
                    a, b, c = mids[i - 2], mids[i - 1], mids[i]
                    tangents.append(tuple(
                        3.0 * c[k] - 4.0 * b[k] + a[k] for k in range(3)
                    ))
                else:
                    a, b = mids[i - 1], mids[i + 1]
                    tangents.append(tuple(b[k] - a[k] for k in range(3)))

        result = []
        for i in range(segments + 1):
            tx, ty, tz = tangents[i]
            left = verts[2 * i]
            right = verts[2 * i + 1]
            # 截面边 s = right - left（叶尖处为零，退化为 +X）。
            sx = right.x - left.x
            sy = right.y - left.y
            sz = right.z - left.z
            if sx == 0.0 and sy == 0.0 and sz == 0.0:
                sx, sy, sz = 1.0, 0.0, 0.0
            n = _normalize(
                ty * sz - tz * sy,
                tz * sx - tx * sz,
                tx * sy - ty * sx,
            )
            result.append(n)
            result.append(n)
        return result

    # --------------------------------------------------------------- LOD 缝合
    def lod_crack(self, low_segments, high_segments, width, bend):
        """两种 LOD 段数之间叶根/叶尖顶点的最大距离（应 <= 1e-12）。"""
        lo = self.build(low_segments, width, bend)
        hi = self.build(high_segments, width, bend)
        worst = 0.0
        for a, b in ((0, 0), (1, 1), (len(lo) - 2, len(hi) - 2),
                     (len(lo) - 1, len(hi) - 1)):
            va, vb = lo[a], hi[b]
            d = math.sqrt(
                (va.x - vb.x) ** 2 + (va.y - vb.y) ** 2 + (va.z - vb.z) ** 2
            )
            if d > worst:
                worst = d
        return worst

    seam_error = lod_crack


def build(segments, width, bend, **wind):
    """模块级便捷函数：用默认/给定风场构建网格。"""
    return GrassBlade(**wind).build(segments, width, bend)


def count(segments):
    """模块级便捷函数：``2*(segments+1)``。"""
    return GrassBlade().count(segments)


def bend_offset(h, t, **wind):
    """模块级便捷函数：解析风弯偏移。"""
    return GrassBlade(**wind).bend_offset(h, t)


def width_at(h, width):
    """模块级便捷函数：线性收窄宽度。"""
    return GrassBlade().width_at(h, width)
