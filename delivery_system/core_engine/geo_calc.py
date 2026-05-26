from config.sys_constants import SystemConstants


class GeoCalculator:
    @staticmethod
    def compute_manhattan_distance(p1: tuple, p2: tuple) -> float:
        if not isinstance(p1, tuple) or not isinstance(p2, tuple):
            raise ValueError("坐标必须为二维元组结构")
        base_dist = abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])
        return round(base_dist * SystemConstants.MANHATTAN_FRICTION_FACTOR,
                     SystemConstants.DEFAULT_GEOGRAPHIC_PRECISION)

    @staticmethod
    def is_point_inside_polygon(point: tuple, polygon: list) -> bool:
        x, y = point
        inside = False
        n = len(polygon)
        if n < 3:
            return False

        p1x, p1y = polygon[0]
        for i in range(n + 1):
            p2x, p2y = polygon[i % n]
            if y > min(p1y, p2y) and y <= max(p1y, p2y):
                if x <= max(p1x, p2x):
                    if p1y != p2y:
                        x_intersection = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                    if p1x == p2x or x <= x_intersection:
                        inside = not inside
            p1x, p1y = p2x, p2y
        return inside