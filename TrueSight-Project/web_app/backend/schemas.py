from pydantic import BaseModel
from typing import Optional, List

# 1. شكل الرد اللي هيرجع للفرونت إند (Response Model)
class PredictionResponse(BaseModel):
    filename: str
    prediction: str          # "Real" or "Fake"
    confidence_score: float  # e.g., 0.98
    explanation: str         # VQA Output: "Inconsistent lighting on the left cheek..." [cite: 5, 26]
    heatmap_base64: Optional[str] = None  # الصورة وهي عليها الـ Heatmap (Encoded)
    
    class Config:
        json_schema_extra = {
            "example": {
                "filename": "video_test.mp4",
                "prediction": "Fake",
                "confidence_score": 0.98,
                "explanation": "Unnatural facial movements detected around the mouth.",
                "heatmap_base64": "data:image/jpeg;base64,/9j/4AAQSkZJRg..."
            }
        }

# 2. لو هنحتاج نبعت أسئلة معينة للـ VQA (اختياري للمستقبل)
class VQAQuery(BaseModel):
    question: str