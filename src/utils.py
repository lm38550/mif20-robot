import cv2
import numpy as np

def pixel_to_cm(point: tuple[float, float], matrix):
    if point is None: return None
    p = np.array([[[point[0], point[1]]]], dtype='float32')
    transformed = cv2.perspectiveTransform(p, matrix)
    return transformed[0][0][0], transformed[0][0][1]

def cm_to_pixel(point: tuple[float, float], matrix):
    if point is None: return None
    inv_matrix = np.linalg.inv(matrix)
    p = np.array([[[point[0], point[1]]]], dtype='float32')
    transformed = cv2.perspectiveTransform(p, inv_matrix)
    return int(transformed[0][0][0]), int(transformed[0][0][1])

def add_2d_coords(coord1: tuple[float, float] | None, coord2: tuple[float, float] | None):
    if coord1 is None or coord2 is None:
        return None
    return coord1[0] + coord2[0], coord1[1] + coord2[1]

def sub_2d_coords(coord1: tuple[float, float] | None, coord2: tuple[float, float] | None):
    if coord1 is None or coord2 is None:
        return None
    return coord1[0] - coord2[0], coord1[1] - coord2[1]


def clamp(value, min_value, max_value):
    return max(min_value, min(value, max_value))
