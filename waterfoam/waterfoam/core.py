"""waterfoam 核心 API（初始未实现，仅标准库）。"""


class WaterFoam:
    def __init__(self, depth_scale, decay):
        """构造"""
        raise NotImplementedError

    def foam(self, depth, wave, t):
        """泡沫强度"""
        raise NotImplementedError

    def apply(self, depth_map, wave, t):
        """整图"""
        raise NotImplementedError
