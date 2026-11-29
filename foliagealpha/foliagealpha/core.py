"""foliagealpha 核心 API（初始未实现，仅标准库）。"""


class FoliageAlpha:
    def __init__(self, threshold, min_cov):
        """构造"""
        raise NotImplementedError

    def coverage(self, alpha, mip):
        """覆盖率"""
        raise NotImplementedError

    def apply(self, image, mip):
        """整图"""
        raise NotImplementedError
