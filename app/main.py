from fastapi import FastAPI
from app.api.qr_verify import router

app = FastAPI(
    title="QR Anti Spoofing API",
    description="Detects Screen vs Printed QR Code",
    version="1.0"
)

app.include_router(router)
