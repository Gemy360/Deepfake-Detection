import torch
import torch.nn as nn
import torch.nn.functional as F

class VQAModule(nn.Module):
    def __init__(self, vocab_size=1000, embed_dim=256, visual_dim=512, hidden_dim=512, num_answers=10):

        super(VQAModule, self).__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim)
        self.lstm = nn.LSTM(embed_dim, hidden_dim, batch_first=True)

        self.visual_proj = nn.Linear(visual_dim, hidden_dim)

        self.classifier = nn.Sequential(
            nn.Linear(hidden_dim, 256),
            nn.ReLU(),
            nn.Dropout(0.5),
            nn.Linear(256, num_answers)
        )

    def forward(self, visual_features, question_indices):

        embeds = self.embedding(question_indices)      
        _, (h_n, c_n) = self.lstm(embeds)             
        text_features = h_n.squeeze(0)                
        
        img_features = self.visual_proj(visual_features) 

        combined = img_features * text_features
        
        output = self.classifier(combined)
        return output


ID_TO_EXPLANATION = {
    0: "Inconsistent lighting on the face.",
    1: "Unnatural eye blinking patterns.",
    2: "Artifacts found in the background.",
    3: "Lip movements do not match audio.",
    4: "Skin texture appears too smooth (blurring).",
    5: "No manipulation detected (Real).",
    6: "Face boundaries are inconsistent.",
    7: "Unusual head pose trajectory.",
    8: "Shadows do not align with light source.",
    9: "General deepfake artifacts detected."
}

def get_explanation(class_id):
    return ID_TO_EXPLANATION.get(class_id, "Unknown anomaly detected.")


def load_vqa_model(weights_path, device):
    print(f" Building VQA Module...")
    model = VQAModule(vocab_size=1000, visual_dim=512, hidden_dim=512, num_answers=10)
    
    if weights_path:
        print(f" Loading VQA weights from: {weights_path}")
        try:
            state_dict = torch.load(weights_path, map_location=device)
            model.load_state_dict(state_dict)
            print(" VQA Weights loaded!")
        except Exception as e:
            print(f" Warning: VQA weights not found or mismatch. ({e})")
            print(" Running in separate/demo mode for explanations.")
    
    model.to(device)
    model.eval()
    return model