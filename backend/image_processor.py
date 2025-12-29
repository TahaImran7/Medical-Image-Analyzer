import numpy as np
import cv2

def window_level(image, window, level):
    min_val = level - window / 2
    max_val = level + window / 2
    image = np.clip(image, min_val, max_val)
    image = ((image - min_val) / window) * 255.0
    return image.astype(np.uint8)

def zoom_image(image, zoom_factor):
    return cv2.resize(image, None, fx=zoom_factor, fy=zoom_factor)
