#  TrueSight – Deepfake Detection System

##  Project Overview
**TrueSight** is an advanced AI-based system designed to combat digital misinformation by detecting **deepfake images** and providing **explainable results**.  
The project goes beyond simple classification by using a **Hybrid Architecture (CNN + Transformer)** combined with a **Visual Question Answering (VQA)** module that explains *why* an image is classified as fake.

The system provides:
- Deepfake probability score
- Localization heatmaps highlighting manipulated regions
- Natural language explanations for model decisions

---

##  Key Features
- Hybrid Deep Learning Architecture (Attention-CNN + Transformer)
- Alternative architecture using CapsNet
- Face extraction using MTCNN (GPU accelerated)
- Explainability through attention maps and VQA
- Full-stack web application (FastAPI + HTML/CSS/JavaScript)

---------------------------------------------------------------------------------------------------

## 🗂️ Project Structure

TrueSight-Project/
│
├── README.md               
├── requirements.txt        
├── .gitignore           
│
├── data/                  
│   └── processed/          
│
├── docs/                   
│   └── project_proposal.pdf
│
├── models/                 
│   ├── attention_cnn_best.pth
│   └── capsnet_best.pth
│
├── notebooks/              
│   ├── 01_data_exploration.ipynb   
│   ├── 02_model1_experiments.ipynb 
│   └── 03_model2_experiments.ipynb 
│
├── src/                  
│   ├── __init__.py
│   │
│   ├── data/               
│   │   ├── __init__.py
│   │   ├── face_extraction.py  
│   │   ├── cleaning.py          
│   │   └── dataset_loader.py   
│   ├── architecture/       
│       ├── __init__.py
│       ├── architecture_model_1.py     
│       ├── architecture_model_2.py  
│       └── vqa_module.py  
└── web_app/                
    ├── backend/            
    │   ├── main.py         
    │   ├── api.py          
    │   ├── schemas.py
    |   └── inference.py    
     # شكل الـ JSON Response
    │
    └── frontend/           
        ├── index.html      
        ├── css/
        │   └── style.css
        └── js/
            └── main.js     


--------------------------------------------------------------------------------------------------


##  Models Description

### Model 1: Attention-CNN + Transformer
- CNN Backbone with spatial attention mechanism
- Transformer Encoder for detecting spatial inconsistencies
- Binary classification (Real / Fake)

### Model 2: CapsNet + Transformer
- Capsule Network for hierarchical feature representation
- Transformer for global context modeling
- Binary classification (Real / Fake)

----------------------------------------------------------------------------------------------------

##  Data Processing Pipeline
1. Face detection and extraction using **MTCNN**
2. Removal of corrupted images
3. Duplicate removal using **MD5 hashing**
4. Image resizing and normalization to **224×224**
5. Balanced Train / Validation / Test splits

----------------------------------------------------------------------------------------------------

##  How to Run the Project

###  Install Dependencies
```bash
pip install -r requirements.txt

##  Run Backend Server
cd web_app/backend
uvicorn main:app --reload

##Open Frontend
frontend/index.html
-------------------------------------------------------------------------------------------------
### Documentation
Project Proposal: docs/project_proposal.pdf

Training notebooks are available in the notebooks/ directory
-------------------------------------------------------------------------------------------------

###Notes

Model weights are excluded from version control using .gitignore

GPU is recommended for training and inference

This project is intended for academic and research purposes