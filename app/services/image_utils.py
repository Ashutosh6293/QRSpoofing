import cv2
import numpy as np

def load_image(image_bytes):
    npimg = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(npimg, cv2.IMREAD_COLOR)
    return img

def gray(img):
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
