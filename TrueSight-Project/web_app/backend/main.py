import uvicorn
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api import router
from . import inference

# تعريف التطبيق
app = FastAPI(
    title="TrueSight AI API",
    description="Backend for Deepfake Detection System (CNN + Transformer)",
    version="1.0"
)

# إعدادات CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    """
    الكود اللي بيشتغل أول ما السيرفر يقوم
    """
    print("--- SERVER STARTUP DIAGNOSTICS ---")
    
    # 1. تحديد المسار الرئيسي للمشروع
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(current_dir, '../../'))
    
    # 2. تحديد مسارات الموديلات
    cnn_weights = os.path.join(project_root, "models", "best_attention_model.pth")
    
    # [DEBUG] طباعة المسارات عشان نتأكد إنها صح
    print(f"🐍 Current Working Directory: {os.getcwd()}")
    print(f"📂 Project Root (Calculated): {project_root}")
    print(f"🔎 Looking for Model at: {cnn_weights}")

    # 3. التأكد من وجود الملفات
    model_exists = os.path.exists(cnn_weights)
    print(f"🤔 Model file exists? -> {model_exists}")

    if not model_exists:
        print(f"❌ Error: Model NOT found at the path above.")
        print("⚠️ System will run in 'Demo Mode' (Predictor will not be loaded).")
        # To ensure the server stops and the error is clear, we can raise an exception.
        # However, for now, we'll let it fail so the user sees the "Model not loaded" error,
        # which is consistent with their report.
        cnn_weights = "" 
    else:
        print("✅ Model file found!")

    # 4. تهيئة الـ Predictor
    # This might fail if cnn_weights is empty, leading to predictor being None
    try:
        print("⏳ Initializing TrueSight Predictor...")
        inference.predictor = inference.TrueSightPredictor(
            model_path_cnn=cnn_weights
        )
        print("✅ Predictor initialized successfully!")
    except Exception as e:
        print(f"🔥🔥🔥 CRITICAL ERROR DURING PREDICTOR INITIALIZATION 🔥🔥🔥")
        print(f"Exception Type: {type(e).__name__}")
        print(f"Exception Details: {e}")
        print("Setting predictor to None. API will return 'Model not loaded'.")
        inference.predictor = None
        
    print("--- DIAGNOSTICS END ---")
    print("✅ Server System Ready!")

# ربط الـ Router بالتطبيق
app.include_router(router)

if __name__ == "__main__":
    # تشغيل السيرفر
    print("🚀 Starting TrueSight Server...")
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)