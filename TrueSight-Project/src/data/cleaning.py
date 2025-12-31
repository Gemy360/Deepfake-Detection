import os
import hashlib
from PIL import Image
from tqdm import tqdm 

def calculate_md5(file_path):

    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()

def is_image_corrupted(file_path):

    try:
        with Image.open(file_path) as img:
            img.verify() 
        return False 
    except (IOError, SyntaxError):
        return True 

def clean_dataset(directory):

    print(f" Starting cleanup in: {directory}")
    
    unique_hashes = set()
    corrupted_count = 0
    duplicates_count = 0
    
    all_files = [os.path.join(directory, f) for f in os.listdir(directory) if os.path.isfile(os.path.join(directory, f))]

    for file_path in tqdm(all_files, desc="Cleaning"):
        
        if is_image_corrupted(file_path):
            os.remove(file_path)
            corrupted_count += 1
            continue 

        file_hash = calculate_md5(file_path)
        if file_hash in unique_hashes:
            os.remove(file_path)
            duplicates_count += 1
        else:
            unique_hashes.add(file_hash)

    print(f" Cleanup Complete!")
    print(f" Removed {corrupted_count} corrupted images.")
    print(f" Removed {duplicates_count} duplicate images.")

if __name__ == "__main__":

    pass