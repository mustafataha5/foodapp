import os
from PIL import Image, ImageOps

DIR = r'C:\Users\user\Desktop\hasob_win\Deep-Learning\final_food_app\final_food_app\data'

def resize_image(image_path, output_path, size=(224, 224)):
    """
    Resize an image to the specified size and save it to the output path.
    
    Args:
        image_path (str): Path to the input image.
        output_path (str): Path where the resized image will be saved.
        size (tuple): Desired size for the resized image (width, height).
    """
    try:
        with Image.open(image_path) as img:
            img = ImageOps.exif_transpose(img)  # Handle EXIF rotation
            # Use Image.Resampling.LANCZOS for high-quality downsampling
            img = img.resize(size, Image.Resampling.LANCZOS)
            img.save(output_path)
            print(f"[✓] Resized and saved: {output_path}")
    except Exception as e:
        print(f"[X] Error resizing image {image_path}: {e}")

for folder in os.listdir(DIR):        
    folder_path = os.path.join(DIR, folder)
    if os.path.isdir(folder_path):
        for filename in os.listdir(folder_path):
            if filename.startswith("resized_"):
                continue  # Skip already processed images
            if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
                image_path = os.path.join(folder_path, filename)
                output_path = os.path.join(folder_path, f"resized_{filename}")
                resize_image(image_path, output_path)