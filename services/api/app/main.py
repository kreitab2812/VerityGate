import os
import logging
import numpy as np
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from prometheus_fastapi_instrumentator import Instrumentator

from app.core.config import settings
from app.api import router_kiosk, router_admin

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)



@asynccontextmanager
async def lifespan(app: FastAPI):
    os.makedirs(settings.TEMP_IMAGES_DIR, exist_ok=True)
    logger.info("[*] Dang warm-up model AI ArcFace & RetinaFace. Vui long doi...")
    try:
        # Tao 1 buc anh gia mau den (224x224 pixels)
        from deepface import DeepFace
        dummy_img = np.zeros((224, 224, 3), dtype=np.uint8)
        
        # Ep AI thu nhan dien buc anh gia nay de no bat buoc phai tai ca 2 model vao RAM
        DeepFace.represent(
            img_path=dummy_img, 
            model_name="ArcFace", 
            detector_backend="retinaface", 
            enforce_detection=False
        )
        logger.info("[+] Warm-up model thanh cong!")
    except Exception as e:
        logger.error(f"[-] Loi nghiem trong khi warm-up model: {e}")
    
    yield 
    logger.info("[*] Dang tat he thong, hen gap lai!")

app = FastAPI(title=settings.PROJECT_NAME, lifespan=lifespan)

Instrumentator().instrument(app).expose(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router_kiosk.router, tags=["Kiosk Gate"])
app.include_router(router_admin.router, prefix="/admin", tags=["Admin Portal"])

@app.get("/")
def root():
    return {"status": "success", "message": "Event Check-in Enterprise API is running!"}
