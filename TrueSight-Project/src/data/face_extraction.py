import torch
from facenet_pytorch import MTCNN
from PIL import Image
import numpy as np
import cv2

class FaceExtractor:
    def __init__(self):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        self.mtcnn = MTCNN(
            keep_all=False,       
            select_largest=True,
            device=self.device,
            image_size=224,      
            margin=0
        )
        print(f" FaceExtractor loaded on {self.device}")

    def process_frame(self, image_input):
        try:
            if isinstance(image_input, str):
                img = Image.open(image_input).convert('RGB')
            elif isinstance(image_input, np.ndarray):
                img = Image.fromarray(cv2.cvtColor(image_input, cv2.COLOR_BGR2RGB))
            else:
                img = image_input

            face_tensor = self.mtcnn(img) 
            
            if face_tensor is not None:
                return face_tensor.unsqueeze(0).to(self.device)
            return None
            
        except Exception as e:
            print(f" Error in face extraction: {e}")
            return None