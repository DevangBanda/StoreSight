from app.utils.geometry import point_in_polygon


def test_point_in_polygon():
    polygon = [(0, 0), (1, 0), (1, 1), (0, 1)]
    assert point_in_polygon((0.5, 0.5), polygon) is True
    assert point_in_polygon((1.5, 0.5), polygon) is False
