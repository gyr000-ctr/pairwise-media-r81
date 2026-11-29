"""foliagealpha 核心 API（仅使用 Python 标准库）。

覆盖率解析式（alpha-to-coverage）：

    base(alpha) = clamp((alpha - threshold) / (1 - threshold), 0, 1)
    cov(alpha, mip) =
        0.0                                  若 alpha <= threshold（含 alpha = 0）
        max(base * decay**mip, floor)        否则

其中 ``floor = min(min_cov, base)``：mip 级再高也不会整体消失（下限
``min_cov`` 可配），同时下限不会超过 mip 0 的解析覆盖率，保证 mip 0
严格等于 ``clamp((alpha - threshold) / (1 - threshold), 0, 1)``。

``decay`` 取值区间为 (0, 1]，因此 ``decay**mip`` 关于 mip 单调不增，
``max(...)`` 与常数下限组合后仍单调不增。
"""

import math

__all__ = [
    "FoliageAlpha",
    "FoliageAlphaError",
    "InvalidMipError",
    "InvalidAlphaError",
]


class FoliageAlphaError(ValueError):
    """foliagealpha 参数错误基类（仍是 ValueError）。"""


class InvalidMipError(FoliageAlphaError):
    """非法 mip 级：必须为非负整数。"""


class InvalidAlphaError(FoliageAlphaError):
    """非法 alpha 值（如 NaN）。"""


def _is_real_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


class FoliageAlpha:
    def __init__(self, threshold, min_cov, mip_decay=0.5):
        """配置 alpha 测试与 mip 衰减。

        threshold: alpha 测试阈值，取值 [0, 1)；mip 0 覆盖率为
            clamp((alpha - threshold) / (1 - threshold), 0, 1)。
        min_cov: 高 mip 级下的覆盖率下限，取值 [0, 1]；alpha <= threshold
            的像素不受下限保护（alpha = 0 时覆盖率恒为 0）。
        mip_decay: 每级 mip 的衰减系数，取值 (0, 1]，默认 0.5。
        """
        if not _is_real_number(threshold) or math.isnan(threshold):
            raise FoliageAlphaError(f"threshold 必须为数值，收到: {threshold!r}")
        if not 0.0 <= threshold < 1.0:
            raise FoliageAlphaError(
                f"threshold 必须位于 [0, 1)，收到: {threshold!r}"
            )
        if not _is_real_number(min_cov) or math.isnan(min_cov):
            raise FoliageAlphaError(f"min_cov 必须为数值，收到: {min_cov!r}")
        if not 0.0 <= min_cov <= 1.0:
            raise FoliageAlphaError(
                f"min_cov 必须位于 [0, 1]，收到: {min_cov!r}"
            )
        if not _is_real_number(mip_decay) or math.isnan(mip_decay):
            raise FoliageAlphaError(
                f"mip_decay 必须为数值，收到: {mip_decay!r}"
            )
        if not 0.0 < mip_decay <= 1.0:
            raise FoliageAlphaError(
                f"mip_decay 必须位于 (0, 1]，收到: {mip_decay!r}"
            )

        self.threshold = float(threshold)
        self.min_cov = float(min_cov)
        self.mip_decay = float(mip_decay)
        self._inv_span = 1.0 / (1.0 - self.threshold)

    @staticmethod
    def _check_mip(mip):
        # bool 是 int 的子类，mip 级不接受布尔值。
        if not isinstance(mip, int) or isinstance(mip, bool) or mip < 0:
            raise InvalidMipError(
                f"mip 级必须为非负整数，收到: {mip!r}"
            )

    def _base_coverage(self, alpha):
        """mip 0 的解析覆盖率 clamp((alpha - t)/(1 - t), 0, 1)。"""
        if alpha <= self.threshold:
            return 0.0
        if alpha >= 1.0:
            return 1.0
        return (alpha - self.threshold) * self._inv_span

    def coverage(self, alpha, mip):
        """单个像素在指定 mip 级下的覆盖率，返回 [0, 1] 内的 float。"""
        self._check_mip(mip)
        if not _is_real_number(alpha):
            raise InvalidAlphaError(f"alpha 必须为数值，收到: {alpha!r}")
        alpha = float(alpha)
        if math.isnan(alpha):
            raise InvalidAlphaError("alpha 不能为 NaN")

        base = self._base_coverage(alpha)
        # alpha <= threshold（含 alpha = 0）：覆盖率恒为 0，不受下限保护。
        if base == 0.0:
            return 0.0

        factor = self.mip_decay ** mip
        cov = base * factor
        # 下限不超过 base，保证 mip 0 与解析式逐位一致且整体单调不增。
        floor = self.min_cov if self.min_cov < base else base
        if cov < floor:
            cov = floor
        return float(cov)

    def apply(self, image, mip):
        """对整张图（行序列的序列）应用覆盖率计算。

        返回同样结构的新 list，元素为 float，不修改输入。
        """
        self._check_mip(mip)

        threshold = self.threshold
        inv_span = self._inv_span
        factor = self.mip_decay ** mip
        min_cov = self.min_cov

        out = []
        for row in image:
            new_row = []
            append = new_row.append
            for alpha in row:
                if not _is_real_number(alpha):
                    raise InvalidAlphaError(
                        f"alpha 必须为数值，收到: {alpha!r}"
                    )
                a = float(alpha)
                if math.isnan(a):
                    raise InvalidAlphaError("alpha 不能为 NaN")

                if a <= threshold:
                    # 含 alpha = 0：严格为 0，下限不生效。
                    append(0.0)
                    continue
                if a >= 1.0:
                    base = 1.0
                else:
                    base = (a - threshold) * inv_span

                cov = base * factor
                floor = min_cov if min_cov < base else base
                if cov < floor:
                    cov = floor
                append(cov)
            out.append(new_row)
        return out
