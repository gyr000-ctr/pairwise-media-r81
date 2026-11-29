"""grassblade 核心 API（初始未实现，仅标准库）。"""


class GrassBlade:
    def build(self, segments, width, bend):
        """构建"""
        raise NotImplementedError

    def count(self, segments):
        """顶点数"""
        raise NotImplementedError

    def bend_offset(self, h, t):
        """风弯偏移"""
        raise NotImplementedError
