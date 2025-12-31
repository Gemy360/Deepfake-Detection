import torch
import torch.nn as nn
import torch.nn.functional as F

# -----------------------------------------------------------------------
# 1. Convolutional Stem (Feature Extraction)
# -----------------------------------------------------------------------

class ConvStem(nn.Module):
    def __init__(self):
        super(ConvStem, self).__init__()
        # [cite_start]Input: 224x224 -> Output: 28x28 (Feature Maps) [cite: 517-525]
        self.layers = nn.Sequential(
            nn.Conv2d(3, 64, kernel_size=5, stride=2, padding=2), # 112x112
            nn.ReLU(),
            nn.Conv2d(64, 128, kernel_size=5, stride=2, padding=2), # 56x56
            nn.ReLU(),
            nn.Conv2d(128, 256, kernel_size=5, stride=2, padding=2), # 28x28
            nn.ReLU()
        )

    def forward(self, x):
        return self.layers(x)

# -----------------------------------------------------------------------
# 2. Capsule Network Components
# -----------------------------------------------------------------------

class PrimaryCapsules(nn.Module):
    def __init__(self, num_capsules=32, capsule_dim=8):
        super(PrimaryCapsules, self).__init__()
        self.num_capsules = num_capsules
        self.capsule_dim = capsule_dim
        
        # [cite_start]Creating capsules from convolution [cite: 535-538]
        self.conv = nn.Conv2d(in_channels=256, 
                              out_channels=num_capsules * capsule_dim, 
                              kernel_size=9, 
                              stride=2) # Reduces 28x28 -> 10x10

    def forward(self, x):
        # x shape: [B, 256, 28, 28]
        x = self.conv(x) # [B, 256, 10, 10] assuming num_caps*dim = 256 roughly
        
        B, C, H, W = x.size()
        # Reshape to [B, num_capsules, capsule_dim, H, W] then flatten spatial dims
        x = x.view(B, self.num_capsules, self.capsule_dim, H, W)
        x = x.permute(0, 1, 3, 4, 2).contiguous() # [B, num_caps, H, W, dim]
        x = x.view(B, -1, self.capsule_dim) # [B, num_capsules * H * W, dim]
        
        return self.squash(x)

    @staticmethod
    def squash(x, eps=1e-8):
        # [cite_start]Squash activation function [cite: 544]
        norm = torch.norm(x, dim=-1, keepdim=True)
        norm_squared = norm ** 2
        return (norm_squared / (1 + norm_squared)) * (x / (norm + eps))

class DigitCapsules(nn.Module):
    def __init__(self, num_capsules=16, in_dim=8, out_dim=16, routing_iters=3):
        super(DigitCapsules, self).__init__()
        self.num_capsules = num_capsules
        self.routing_iters = routing_iters
        
        # [cite_start]Transformation Matrix W [cite: 555-556]
        # We need to define input capsules count based on PrimaryCaps output
        # Assuming Primary outputs 32 * 10 * 10 = 3200 capsules (approx)
        # Note: In standard dynamic routing, 'in_capsules' usually needs to be known or handled.
        # Based on PDF code logic, it seems to handle broadcasting dynamically.
        self.W = nn.Parameter(torch.randn(1, 1, num_capsules, out_dim, in_dim) * 0.01)

    def forward(self, x):
        # x: [B, N, in_dim] where N is number of primary capsules
        B, N, D = x.size()
        
        # Prepare inputs for matrix multiplication
        x = x.unsqueeze(2).unsqueeze(-1) # [B, N, 1, D, 1]
        
        # W tiling: [1, 1, num_out_caps, out_dim, in_dim] -> [B, N, num_out_caps, out_dim, in_dim]
        W = self.W.repeat(B, N, 1, 1, 1)
        
        # [cite_start]u_hat = W * x [cite: 560]
        u_hat = torch.matmul(W, x).squeeze(-1) # [B, N, num_out_caps, out_dim]
        
        # b_ij logits for coupling coefficients
        b = torch.zeros(B, N, self.num_capsules, device=x.device)
        
        # [cite_start]Dynamic Routing Loop [cite: 561-569]
        v = None
        for i in range(self.routing_iters):
            c = torch.softmax(b, dim=-1) # Coupling coefficients
            
            # Weighted sum: s_j = sum(c_ij * u_hat_j|i)
            # c: [B, N, num_out] -> unsqueeze -> [B, N, num_out, 1]
            s = (c.unsqueeze(-1) * u_hat).sum(dim=1) # [B, num_out, out_dim]
            
            v = self.squash(s) # Squashing to get vectors
            
            if i < self.routing_iters - 1:
                # Update b_ij += u_hat . v
                # v.unsqueeze(1): [B, 1, num_out, out_dim]
                # u_hat: [B, N, num_out, out_dim]
                # dot product across last dim
                agreement = (u_hat * v.unsqueeze(1)).sum(dim=-1)
                b = b + agreement
                
        return v # [B, num_capsules(16), out_dim(16)]

    @staticmethod
    def squash(x, eps=1e-8):
        norm = torch.norm(x, dim=-1, keepdim=True)
        return (norm**2 / (1 + norm**2)) * (x / (norm + eps))

# -----------------------------------------------------------------------
# 3. Transformer & Heads
# -----------------------------------------------------------------------

class CapsuleTransformer(nn.Module):
    def __init__(self, embed_dim=16, depth=2, heads=4):
        super(CapsuleTransformer, self).__init__()
        # [cite_start]Using PyTorch standard TransformerEncoderLayer [cite: 583-586]
        self.layers = nn.ModuleList([
            nn.TransformerEncoderLayer(d_model=embed_dim, nhead=heads, batch_first=True)
            for _ in range(depth)
        ])

    def forward(self, x):
        for layer in self.layers:
            x = layer(x)
        return x

class CapsuleClassifier(nn.Module):
    def __init__(self):
        super(CapsuleClassifier, self).__init__()
        # [cite_start]Input is 16 (capsule dim), Output is 1 (Real/Fake) [cite: 600-603]
        self.fc = nn.Sequential(
            nn.Linear(16, 8),
            nn.ReLU(),
            nn.Linear(8, 1)
        )

    def forward(self, x):
        # Global Average Pooling of capsules
        x = x.mean(dim=1) # [B, 16]
        return self.fc(x)

class CapsuleVQA(nn.Module):
    def __init__(self, num_questions=3, num_answers=3):
        super(CapsuleVQA, self).__init__()
        [cite_start]
        self.q_embed = nn.Embedding(num_questions, 16) # Match capsule dim [cite: 612]
        
        self.fc = nn.Sequential(
            nn.Linear(32, 32), # 16 (visual) + 16 (question) = 32
            nn.ReLU(),
            nn.Linear(32, num_answers)
        )

    def forward(self, tokens, q_idx):
        visual_context = tokens.mean(dim=1) # [B, 16]
        question_embed = self.q_embed(q_idx) # [B, 16]
        
        # Fuse visual and question features
        fused = torch.cat([visual_context, question_embed], dim=1) # [B, 32]
        return self.fc(fused)

# -----------------------------------------------------------------------
# 4. Main Model Wrapper
# -----------------------------------------------------------------------

class CapsNet_Transformer_VQA(nn.Module):
    def __init__(self, num_questions=3, num_answers=3):
        super(CapsNet_Transformer_VQA, self).__init__()
        
        # [cite_start]Pipeline Definition [cite: 624-631]
        self.stem = ConvStem()
        
        # Params inferred from PDF context
        self.primary = PrimaryCapsules(num_capsules=32, capsule_dim=8) 
        self.digit = DigitCapsules(num_capsules=16, in_dim=8, out_dim=16, routing_iters=3)
        
        self.transformer = CapsuleTransformer(embed_dim=16, depth=2, heads=4)
        
        self.classifier = CapsuleClassifier()
        self.vqa = CapsuleVQA(num_questions=num_questions, num_answers=num_answers)

    def forward(self, x, q_idx=None):
        # Feature Extraction
        x = self.stem(x)
        
        # Capsule Routing
        x = self.primary(x)
        x = self.digit(x) # Output: [B, 16, 16]
        
        # Transformer Context
        x = self.transformer(x)
        
        # Classification Head (Real vs Fake)
        cls_out = self.classifier(x)
        
        # VQA Head (Optional)
        vqa_out = None
        if q_idx is not None:
            vqa_out = self.vqa(x, q_idx)
            
        return cls_out, vqa_out