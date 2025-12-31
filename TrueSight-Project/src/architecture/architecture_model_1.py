import torch
import torch.nn as nn
import torch.nn.functional as F

# ---------------------------------------------------------------------------
# 1. Custom CNN Backbone (زي ما كان في كود التدريب بتاعك)
# ---------------------------------------------------------------------------
class CNNBackbone(nn.Module):
    def __init__(self):
        super(CNNBackbone, self).__init__()
        # Block 1
        self.block1 = nn.Sequential(
            nn.Conv2d(3, 32, 3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(),
            nn.MaxPool2d(2) # 224 -> 112
        )
        # Block 2
        self.block2 = nn.Sequential(
            nn.Conv2d(32, 64, 3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(),
            nn.MaxPool2d(2) # 112 -> 56
        )
        # Block 3
        self.block3 = nn.Sequential(
            nn.Conv2d(64, 128, 3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(),
            nn.MaxPool2d(2) # 56 -> 28
        )
        # Block 4
        self.block4 = nn.Sequential(
            nn.Conv2d(128, 256, 3, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU()
            # No MaxPool here -> Output remains 28x28
        )

    def forward(self, x):
        x = self.block1(x)
        x = self.block2(x)
        x = self.block3(x)
        x = self.block4(x)
        return x

# ---------------------------------------------------------------------------
# 2. Attention Mechanism
# ---------------------------------------------------------------------------
class SpatialAttention(nn.Module):
    def __init__(self):
        super(SpatialAttention, self).__init__()
        self.conv = nn.Conv2d(2, 1, kernel_size=7, padding=3)

    def forward(self, x):
        avg_out = torch.mean(x, dim=1, keepdim=True)
        max_out, _ = torch.max(x, dim=1, keepdim=True)
        
        attn = torch.cat([avg_out, max_out], dim=1)
        attn = self.conv(attn)
        attn = torch.sigmoid(attn)
        
        return x * attn

class AttentionCNN(nn.Module):
    def __init__(self):
        super(AttentionCNN, self).__init__()
        self.backbone = CNNBackbone()
        self.attention = SpatialAttention()

    def forward(self, x):
        x = self.backbone(x)
        x = self.attention(x)
        return x

# ---------------------------------------------------------------------------
# 3. Vision Transformer (ViT) Components
# ---------------------------------------------------------------------------
class PatchEmbedding(nn.Module):
    def __init__(self, in_channels=256, embed_dim=256, patch_size=4):
        super(PatchEmbedding, self).__init__()
        self.proj = nn.Conv2d(in_channels, embed_dim, kernel_size=patch_size, stride=patch_size)

    def forward(self, x):
        x = self.proj(x)  
        x = x.flatten(2)  
        x = x.transpose(1, 2)  
        return x

class PositionalEncoding(nn.Module):
    def __init__(self, num_tokens, embed_dim):
        super(PositionalEncoding, self).__init__()
        # هنا التغيير المهم: num_tokens لازم يطابق الملف المحفوظ
        self.pos_embed = nn.Parameter(torch.randn(1, num_tokens, embed_dim))

    def forward(self, x):
        # تأكد إن الـ shape متطابق، لو مش متطابق اعمل slice (قص) أو interpolate
        if x.shape[1] != self.pos_embed.shape[1]:
             return x + self.pos_embed[:, :x.shape[1], :]
        return x + self.pos_embed

class TransformerEncoderBlock(nn.Module):
    def __init__(self, embed_dim, num_heads, mlp_ratio=4.0):
        super(TransformerEncoderBlock, self).__init__()
        self.norm1 = nn.LayerNorm(embed_dim)
        self.attn = nn.MultiheadAttention(embed_dim, num_heads, batch_first=True)
        self.norm2 = nn.LayerNorm(embed_dim)
        
        self.mlp = nn.Sequential(
            nn.Linear(embed_dim, int(embed_dim * mlp_ratio)),
            nn.GELU(),
            nn.Linear(int(embed_dim * mlp_ratio), embed_dim)
        )

    def forward(self, x):
        attn_out, _ = self.attn(self.norm1(x), self.norm1(x), self.norm1(x))
        x = x + attn_out
        x = x + self.mlp(self.norm2(x))
        return x

class VisionTransformer(nn.Module):
    def __init__(self, embed_dim=256, depth=4, num_heads=8):
        super(VisionTransformer, self).__init__()
        self.layers = nn.ModuleList([
            TransformerEncoderBlock(embed_dim, num_heads) for _ in range(depth)
        ])
        self.norm = nn.LayerNorm(embed_dim)

    def forward(self, x):
        for layer in self.layers:
            x = layer(x)
        return self.norm(x)

# ---------------------------------------------------------------------------
# 4. Heads (Classification + VQA)
# ---------------------------------------------------------------------------
class ClassificationHead(nn.Module):
    def __init__(self, embed_dim=256):
        super(ClassificationHead, self).__init__()
        self.fc = nn.Sequential (
            nn.Linear(embed_dim, 128),
            nn.ReLU(),
            nn.Dropout(0.5),
            nn.Linear(128, 1) # Binary Classification
        )

    def forward(self, x):
        z = x.mean(dim=1)
        return self.fc(z)

class QuestionEmbedding(nn.Module):
    def __init__(self, num_questions, embed_dim):
        super(QuestionEmbedding, self).__init__()
        self.embed = nn.Embedding(num_questions, embed_dim)

    def forward(self, q_idx):
        return self.embed(q_idx)

class VQAHead(nn.Module):
    def __init__(self, embed_dim=256, num_answers=3):
        super(VQAHead, self).__init__()
        self.fc = nn.Sequential(
            nn.Linear(embed_dim * 2, 256),
            nn.ReLU(),
            nn.Linear(256, num_answers)
        )

    def forward(self, visual_tokens, question_embed):
        visual_context = visual_tokens.mean(dim=1)
        fused = torch.cat([visual_context, question_embed], dim=1)
        return self.fc(fused)

# ---------------------------------------------------------------------------
# 5. Main Model Wrapper
# ---------------------------------------------------------------------------
class AttentionCNN_ViT_VQA(nn.Module):
    def __init__(self, num_questions=3, num_answers=3):
        super(AttentionCNN_ViT_VQA, self).__init__()
        
        self.cnn = AttentionCNN() # Output: 256 channels, 28x28 size

        # Patch size 4 on 28x28 image -> 7x7 tokens = 49 tokens
        self.patch_embed = PatchEmbedding(in_channels=256, embed_dim=256, patch_size=4)
        
        # ⚠️ تصحيح: ضبط عدد التوكينز لـ 49 ليطابق ملف الأوزان
        self.pos_embed = PositionalEncoding(num_tokens=49, embed_dim=256) 
        
        self.vit = VisionTransformer(embed_dim=256, depth=4, num_heads=8)
        
        self.classifier = ClassificationHead(embed_dim=256)
        self.q_embed = QuestionEmbedding(num_questions, 256)
        self.vqa = VQAHead(embed_dim=256, num_answers=num_answers)

    def forward(self, x, q_idx=None):
        feats = self.cnn(x) 
        
        tokens = self.patch_embed(feats) 
        tokens = self.pos_embed(tokens)
        tokens = self.vit(tokens) 
        
        cls_out = self.classifier(tokens)
        
        vqa_out = None
        if q_idx is not None:
            q_emb = self.q_embed(q_idx)
            vqa_out = self.vqa(tokens, q_emb) 
            
        return cls_out, vqa_out

# ---------------------------------------------------------------------------
# Server Helper Function (Load Model)
# ---------------------------------------------------------------------------
def load_model(weights_path, device):
    print(f"🏗️ Building AttentionCNN + ViT + VQA Architecture (Target: 49 Tokens)...")
    model = AttentionCNN_ViT_VQA() 
    
    if weights_path:
        print(f"🔄 Loading weights from: {weights_path}")
        try:
            state_dict = torch.load(weights_path, map_location=device)
            # تنظيف أسماء المفاتيح
            new_state_dict = {k.replace('module.', ''): v for k, v in state_dict.items()}
            
            # محاولة التحميل Strict=True عشان نتأكد إن كل حاجة مظبوطة
            model.load_state_dict(new_state_dict, strict=True)
            print("✅ Weights loaded successfully (Perfect Match)!")
            
        except Exception as e:
            print(f"❌ Error loading weights: {e}")
            print("⚠️ Initializing random weights.")

    model.to(device)
    model.eval()
    return model