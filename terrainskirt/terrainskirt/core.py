"""terrainskirt 核心 API（初始未实现，仅标准库）。"""


class TerrainSkirt:
    def build(self, border, depth):
        """构建"""
        raise NotImplementedError

    def triangles(self, border):
        """三角形数"""
        raise NotImplementedError

    def intersects(self, border, depth):
        """是否自交"""
        raise NotImplementedError
