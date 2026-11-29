"""waterfoam 核心 API（仅使用 Python 标准库）。

解析模型
--------
对水深为 ``d``、波峰高度为 ``w``、时刻为 ``t`` 的水面点，泡沫强度为

    f(d, w, t) = clamp(w * exp(-d / s) * exp(-t / tau), 0, 1)

其中 ``s = depth_scale`` 为岸线距离衰减尺度（均匀坡岸下水深等价于离岸
距离），``tau = decay`` 为泡沫时间衰减常数。各因子均可独立对照解析式：

* 水深差 / 离岸距离项：``exp(-d / s)``，岸线（d = 0）处取 1，随离开岸线
  的距离指数衰减；
* 波峰高度项：``w``，泡沫强度由波峰高度线性驱动；
* 时间回落项：``exp(-t / tau)``，按衰减常数 ``tau`` 指数回落；
* 最终强度钳制到 ``[0, 1]``。

岸线衰减核 ``exp(-d / s)`` 在 ``[0, +inf)`` 上的解析积分为 ``s``；
:meth:`WaterFoam.integral` 以梯形求积（等比级数闭式求和 + 解析尾部补全）
数值复现该积分，与解析值的相对误差约为 ``h/(2s)``。
"""

import math

__all__ = [
    "WaterFoam",
    "FoamParameterError",
    "DepthScaleError",
    "DecayError",
]


class FoamParameterError(ValueError):
    """泡沫模型参数非法（ValueError 子类，仍可按 ValueError 捕获）。"""


class DepthScaleError(FoamParameterError):
    """depth_scale 非法（要求为正的有限值），与衰减常数报错可区分。"""


class DecayError(FoamParameterError):
    """时间衰减常数 decay 非法（要求为正的有限值）。"""


class WaterFoam:
    def __init__(self, depth_scale, decay):
        """泡沫模型。

        参数:
            depth_scale: 岸线距离（水深）衰减尺度，必须为正的有限数。
            decay: 泡沫时间衰减常数，必须为正的有限数；与 depth_scale
                的非法取值分别抛出可区分的异常类型。
        """
        if not math.isfinite(depth_scale) or depth_scale <= 0.0:
            raise DepthScaleError(
                "depth_scale 必须为正的有限值，got %r" % (depth_scale,)
            )
        if not math.isfinite(decay) or decay <= 0.0:
            raise DecayError(
                "decay 衰减常数必须为正的有限值，got %r" % (decay,)
            )
        self.depth_scale = float(depth_scale)
        self.decay = float(decay)

    def foam(self, depth, wave, t):
        """单点泡沫强度，返回 ``[0, 1]`` 内的 float。

        解析式：``clamp(wave * exp(-depth/depth_scale) * exp(-t/decay), 0, 1)``。
        """
        if not math.isfinite(depth) or depth < 0.0:
            raise ValueError("depth 必须为非负有限值，got %r" % (depth,))
        if not math.isfinite(wave):
            raise ValueError("wave 必须为有限值，got %r" % (wave,))
        if not math.isfinite(t):
            raise ValueError("t 必须为有限值，got %r" % (t,))

        f = (
            float(wave)
            * math.exp(-depth / self.depth_scale)
            * math.exp(-t / self.decay)
        )
        return _clamp01(f)

    def apply(self, depth_map, wave, t):
        """对整张水深图计算泡沫强度。

        不修改输入，返回与输入同形状的 list[list[float]]，元素均钳制在
        ``[0, 1]``。时间因子对全图恒定，只计算一次；热循环内联求积公式，
        10 万像素可在 500 ms 内完成。
        """
        if not math.isfinite(wave):
            raise ValueError("wave 必须为有限值，got %r" % (wave,))
        if not math.isfinite(t):
            raise ValueError("t 必须为有限值，got %r" % (t,))

        scale = self.depth_scale
        w = float(wave)
        time_factor = math.exp(-t / self.decay)
        exp = math.exp

        result = []
        for row in depth_map:
            out_row = []
            append = out_row.append
            for depth in row:
                f = w * exp(-depth / scale) * time_factor
                append(_clamp01(f))
            result.append(out_row)
        return result

    def integral(self):
        """岸线衰减核 ``exp(-d/s)`` 在 ``[0, +inf)`` 上的数值积分。

        解析积分等于 ``depth_scale``。这里采用梯形求积：步长
        ``h = s / 100000``、截断于 ``30s``（尾部 ``exp(-30)`` 量级可忽略），
        等比级数闭式求和避免逐点循环，截断尾部按解析式 ``s * q**n`` 补回。
        与解析值的相对误差约为 ``h/(2s) = 5e-6``，优于 1% 的验收要求。
        """
        s = self.depth_scale
        h = s / 100000.0
        n = 3_000_000  # 截断位置 n*h = 30s
        q = math.exp(-h / s)
        qn = q ** n
        # 梯形和：h * (0.5*q^0 + sum_{k=1..n-1} q^k + 0.5*q^n)
        trap = h * (
            0.5
            + q * (1.0 - q ** (n - 1)) / (1.0 - q)
            + 0.5 * qn
        )
        # 解析尾部积分：∫_{n*h}^∞ exp(-d/s) dd = s * q^n
        return trap + s * qn


def _clamp01(f):
    """钳制到 [0, 1]；NaN 等非有限结果归为 0.0。"""
    if f >= 1.0:
        return 1.0
    if f < 0.0 or f != f:
        return 0.0
    return f
