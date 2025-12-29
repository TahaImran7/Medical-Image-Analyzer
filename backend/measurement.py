import math

def measure_distance(p1, p2, pixel_spacing=(1.0, 1.0)):
    dx = (p1[0] - p2[0]) * pixel_spacing[0]
    dy = (p1[1] - p2[1]) * pixel_spacing[1]
    return math.sqrt(dx*dx + dy*dy)
