"""sundisc 核心 API（仅标准库）。

模型
----
角直径 ``angular_deg``（度）被换算成屏幕上的角半径：

    radius = 0.5 * radians(angular_deg)

径向亮度采用线性边缘昏暗（limb darkening）：

    I(r) = 1 - u * (1 - sqrt(1 - r^2)),   0 <= r <= 1
    I(r) = 0,                             r > 1

其中 ``u = darkening`` 是边缘昏暗系数。``I(0) = 1``，``I(1) = 1 - u``，
并且 ``I`` 在 ``[0, 1]`` 上关于 ``r`` 单调递减（``u > 0`` 时严格递减）。
所有输入都会被校验，非法输入抛出带字段名的 ``ValueError``。
"""

import math

__all__ = ["SunDisc"]


def _is_real(value):
    """是否为可接受的实数（排除 bool、NaN、无穷）。"""
    if isinstance(value, bool):
        return False
    if not isinstance(value, (int, float)):
        return False
    return math.isfinite(value)


class SunDisc:
    """日轮：由角直径与线性边缘昏暗系数描述。"""

    __slots__ = ("_angular_deg", "_darkening", "_radius")

    def __init__(self, angular_deg, darkening):
        """构造日轮。

        ``angular_deg`` 必须为有限正数（角直径，单位度）；
        ``darkening`` 必须为 ``[0, 1]`` 内的有限数。
        """
        if not _is_real(angular_deg):
            raise ValueError("angular_deg must be a finite real number")
        if angular_deg <= 0.0:
            raise ValueError("angular_deg must be greater than 0")
        if not _is_real(darkening):
            raise ValueError("darkening must be a finite real number")
        if darkening < 0.0 or darkening > 1.0:
            raise ValueError("darkening must be in [0, 1]")

        self._angular_deg = float(angular_deg)
        self._darkening = float(darkening)
        # 屏幕张角（半径，弧度）
        self._radius = 0.5 * math.radians(self._angular_deg)

    def radius(self):
        """屏幕半径（角半径，单位弧度）。"""
        return self._radius

    def angular_deg(self):
        """构造时使用的角直径（度）。"""
        return self._angular_deg

    def intensity(self, r):
        """归一化径向亮度。

        ``r`` 是从日面中心量起的归一化半径，``r = 1`` 对应日面边缘。
        盘外（``r > 1``）亮度恒为 ``0.0``。
        """
        if not _is_real(r):
            raise ValueError("r must be a finite real number")
        r = float(r)
        if r < 0.0:
            raise ValueError("r must be non-negative")
        if r > 1.0:
            return 0.0
        # 线性边缘昏暗；r == 1 时 sqrt(0) = 0，结果恰为 1 - u。
        return 1.0 - self._darkening * (1.0 - math.sqrt(1.0 - r * r))
