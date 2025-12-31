import os
import torch
from torch.utils.data import Dataset
from PIL import Image
import torchvision.transforms as transforms

class DeepfakeDataset(Dataset):
    def __init__(self, root_dir, transform=None):

        self.root_dir = root_dir
        self.transform = transform
        self.image_paths = []
        self.labels = [] 

        self.classes = {'Real': 0, 'Fake': 1}

        print(f" Loading dataset from: {root_dir}")
        self._load_dataset()

    def _load_dataset(self):
        for class_name, label in self.classes.items():
            class_path = os.path.join(self.root_dir, class_name)
            
            if not os.path.isdir(class_path):
                print(f" Warning: Folder '{class_name}' not found in {self.root_dir}")
                continue
                
            count = 0
            for filename in os.listdir(class_path):
                if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')):
                    file_path = os.path.join(class_path, filename)
                    self.image_paths.append(file_path)
                    self.labels.append(label)
                    count += 1
            print(f"   Found {count} images in class '{class_name}'")

    def __len__(self):
        return len(self.image_paths)

    def __getitem__(self, idx):
        img_path = self.image_paths[idx]
        label = self.labels[idx]

        try:
            image = Image.open(img_path).convert("RGB")
            
            if self.transform:
                image = self.transform(image)
            
            return image, torch.tensor(label, dtype=torch.long)
            
        except Exception as e:
            print(f" Error loading image {img_path}: {e}")
            dummy_image = torch.zeros(3, 224, 224) 
            return dummy_image, torch.tensor(label, dtype=torch.long)


def get_transforms(phase='train'):

    if phase == 'train':
        return transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.RandomHorizontalFlip(), 
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
    else:
        return transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])