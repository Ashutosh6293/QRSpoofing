
import cv2
import numpy as np
from skimage.filters import sobel
from PIL import Image
from io import BytesIO

# --- Helper functions ---
def load_image(image_bytes):
    try:
        img = Image.open(BytesIO(image_bytes)).convert("RGB")
        return np.array(img)
    except:
        return None

def gray(img):
    return cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)

# --- Feature calculations ---
def screen_reflection_score(gray_img):
    edges = sobel(gray_img)
    return np.mean(edges)

def brightness_score(gray_img):
    return np.mean(gray_img)

def moire_score(gray_img):
    f = np.fft.fft2(gray_img)
    fshift = np.fft.fftshift(f)
    magnitude = np.log(np.abs(fshift) + 1)
    return np.std(magnitude)

def flash_score(gray_img):
    # detect flash / bright hotspot
    return np.max(gray_img) - np.median(gray_img)

# --- Main anti-spoofing function ---
def check_qr_spoof(image_bytes):
    img = load_image(image_bytes)
    if img is None:
        return {
            "status": "REJECTED",
            "reason": "INVALID_IMAGE",
            "confidence": 0.0
        }

    gray_img = gray(img)

    # Feature extraction
    brightness = brightness_score(gray_img)
    reflection = screen_reflection_score(gray_img)
    moire = moire_score(gray_img)
    flash = flash_score(gray_img)

    # --- Adaptive reference values from printed QR dataset ---
    REF_BRIGHTNESS = 130
    REF_REFLECTION = 0.07
    REF_MOIRE = 30
    REF_FLASH = 50   # typical flash deviation

    screen_score = 0

    # --- Heuristic rules ---
    if brightness > REF_BRIGHTNESS + 20:
        screen_score += 0.3

    if reflection < REF_REFLECTION - 0.02:
        screen_score += 0.25

    if moire < REF_MOIRE - 5:
        screen_score += 0.25

    if flash > REF_FLASH:
        screen_score += 0.2  # flash or hotspot indicates screen capture

    # --- Multi-angle simulation ---
    # optional: small crop variations to simulate multiple photos
    h, w = gray_img.shape
    crops = [
        gray_img[0:h//2, 0:w//2],
        gray_img[0:h//2, w//2:w],
        gray_img[h//2:h, 0:w//2],
        gray_img[h//2:h, w//2:w]
    ]
    for crop in crops:
        if screen_reflection_score(crop) < REF_REFLECTION - 0.02:
            screen_score += 0.05  # small bonus if crop looks like screen

    screen_score = min(screen_score, 1.0)
    confidence = round(screen_score, 2)

    if screen_score >= 0.7:
        return {
            "status": "REJECTED",
            "reason": "SCREEN_QR_DETECTED",
            "confidence": confidence
        }

    return {
        "status": "ACCEPTED",
        "reason": "PHYSICAL_QR",
        "confidence": round(1 - confidence, 2)
    }
