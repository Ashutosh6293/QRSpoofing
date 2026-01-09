# from fastapi import APIRouter, File, UploadFile
# from app.services.anti_spoof import check_qr_spoof

# router = APIRouter()

# @router.post("/verify-qr")
# async def verify_qr(frame: UploadFile = File(...)):
#     image_bytes = await frame.read()

#     result = check_qr_spoof(image_bytes)

#     return result



from fastapi import APIRouter, File, UploadFile
from app.services.anti_spoof import check_qr_spoof
import gc

router = APIRouter()

@router.post("/verify-qr")
async def verify_qr(frame: UploadFile = File(...)):
    # 1️⃣ Read image into RAM
    image_bytes = await frame.read()

    # 2️⃣ Anti-spoofing check
    result = check_qr_spoof(image_bytes)

    # 3️⃣ 🔥 Immediately delete image from memory
    del image_bytes
    del frame
    gc.collect()

    return result
