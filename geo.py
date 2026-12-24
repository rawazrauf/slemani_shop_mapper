"""Longitude/latitude <-> metres around Road 39."""
import math

LAT0 = 35.5695
KX, KY = 111320 * math.cos(math.radians(LAT0)), 110574


def xy(lon, lat):
    return (lon - 45.39) * KX, (lat - LAT0) * KY


def lonlat(x, y):
    return x / KX + 45.39, y / KY + LAT0
