import torch
import torch.nn.functional as F
from PIL import Image
import sys
import os
import time

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, '../../../'))
sys.path.append(project_root)

from src.data.face_extraction import FaceExtractor
from src.architecture.architecture_model_1 import load_model as load_cnn_model

class TrueSightPredictor:
    def __init__(self, model_path_cnn, model_path_vqa=None):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        print(f"🚀 Initializing TrueSight Predictor on {self.device}...")

        self.extractor = FaceExtractor()
        self.model = load_cnn_model(model_path_cnn, self.device)

    def predict(self, image_source):
        print(f"DEBUG: Starting prediction for {image_source}...")
        start_time = time.time()

        try:
            # 1. استخراج الوجه
            print("DEBUG: Extracting face...")
            face_tensor = self.extractor.process_frame(image_source)
            
            if face_tensor is None:
                return {"error": "No face detected in the image."}
            
            # =========================================================
            # 🛠️ FIX: Normalization (Corrected)
            # =========================================================
            # The FaceExtractor (MTCNN) already returns tensors in range [-1, 1]
            # so we DO NOT need to divide by 255 or re-normalize.
            
            print(f"DEBUG: Face Tensor Range before inference: Min={face_tensor.min():.4f}, Max={face_tensor.max():.4f}")
            
            # Ensure it is on the correct device
            face_tensor = face_tensor.to(self.device)
            # =========================================================


            
            # 2. تشغيل الموديل
            print("DEBUG: Running Model Inference...")
            with torch.no_grad():
                cls_out, _ = self.model(face_tensor, q_idx=None)
                
                # 🛠️ FIX: التأكد من استخدام Sigmoid
                prob = torch.sigmoid(cls_out).item()

            print(f"DEBUG: ✅ Probability: {prob:.4f}")

            # 3. تجهيز النتيجة
            prediction = "Fake" if prob > 0.5 else "Real"
            
            # حساب الثقة (لو فيك بناخد النسبة زي ما هي، لو حقيقي بنعكسها)
            confidence = prob if prediction == "Fake" else (1.0 - prob)
            
            total_time = round(time.time() - start_time, 2)
            
            return {
                "prediction": prediction,
                "confidence": round(confidence * 100, 2), # كده مستحيل تعدي 100
                "explanation": f"Analysis completed in {total_time}s."
            }

        except Exception as e:
            print(f"DEBUG: ❌ Error: {e}")
            return {"error": str(e)}

predictor = None