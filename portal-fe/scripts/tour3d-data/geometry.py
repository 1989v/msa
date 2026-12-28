"""Repair rounding artifacts without inventing or replacing valid polygons."""
from shapely import make_valid
from shapely.geometry import Polygon


def pairs(ring):
    return list(zip(ring[::2], ring[1::2]))


def polygon(feature):
    return Polygon(pairs(feature['ring']), [pairs(h) for h in feature.get('holes', [])])


def polygon_parts(geometry):
    if geometry.geom_type == 'Polygon':
        if geometry.area > 0:
            yield geometry
    elif hasattr(geometry, 'geoms'):
        for part in geometry.geoms:
            yield from polygon_parts(part)


def clean_feature(feature):
    original = polygon(feature)
    if original.is_valid and original.area > 0:
        return [feature]
    result = []
    for part in polygon_parts(make_valid(original)):
        item = {k: v for k, v in feature.items() if k not in ('ring', 'holes')}
        item['ring'] = [n for xy in part.exterior.coords for n in xy]
        if part.interiors:
            item['holes'] = [[n for xy in hole.coords for n in xy] for hole in part.interiors]
        result.append(item)
    return result


def clean_dataset(data):
    for key in ('buildings', 'areas'):
        data[key] = [part for feature in data[key] for part in clean_feature(feature)]
    return data
