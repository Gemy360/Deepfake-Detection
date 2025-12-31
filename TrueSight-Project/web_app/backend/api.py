from fastapi import APIRouter, UploadFile, File, HTTPException
from .schemas import PredictionResponse
# ⚠️ التغيير هنا: شيلنا استدعاء predictor مباشرة
from . import inference 
import shutil
import os
import uuid

router = APIRouter()

@router.post("/predict", response_model=PredictionResponse)
async def predict_media(file: UploadFile = File(...)):
    """
    API Endpoint: Upload Image -> Return JSON Result
    """
    if not file.content_type.startswith("image/") and not file.content_type.startswith("video/"):
        raise HTTPException(status_code=400, detail="File must be an image or video.")

    file_extension = file.filename.split(".")[-1]
    temp_filename = f"temp_{uuid.uuid4()}.{file_extension}"
    
    try:
        with open(temp_filename, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # ⚠️ التغيير هنا: بننادي عليه من جوه الموديول عشان نضمن إنه شايف الموديل المتحمل
        if inference.predictor is None:
             raise HTTPException(status_code=500, detail="Model is not loaded on server.")

        # استدعاء التوقع
        result = inference.predictor.predict(temp_filename)

        if "error" in result:
             raise HTTPException(status_code=400, detail=result["error"])

        return {
            "filename": file.filename,
            "prediction": result["prediction"],
            "confidence_score": result["confidence"],
            "explanation": result["explanation"],
            "heatmap_base64": None 
        }

    except Exception as e:
        # طباعة الخطأ في التيرمينال عشان نعرف السبب لو حصل حاجة تانية
        print(f"❌ API Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
        
    finally:
        if os.path.exists(temp_filename):
            os.remove(temp_filename)