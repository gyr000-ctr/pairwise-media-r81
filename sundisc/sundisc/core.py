"""sundisc 核心 API（初始未实现，仅标准库）。"""


class SunDisc:
    def __init__(self, angular_deg, darkening):
        """构造"""
        raise NotImplementedError

    def radius(self):
        """屏幕半径"""
        raise NotImplementedError

    def intensity(self, r):
        """径向亮度"""
        raise NotImplementedError
