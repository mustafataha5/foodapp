import os

DIR = r'C:\Users\user\Desktop\hasob_win\Deep-Learning\final_food_app\final_food_app\data'

def rename_specific_files(folder_path, old_filename, new_filename):
    """
    Renames a specific file in the specified folder.

    Args:
        folder_path (str): Path to the folder containing the file.
        old_filename (str): The current name of the file.
        new_filename (str): The desired new name for the file.
    """
    old_file_path = os.path.join(folder_path, old_filename)
    new_file_path = os.path.join(folder_path, new_filename)
    
    try:
        # Check if the new name is different from the old name to avoid unnecessary operations
        if old_file_path == new_file_path:
            print(f"[ ] Skipping: {old_filename} is already named {new_filename}.")
            return

        os.rename(old_file_path, new_file_path)
        print(f"[✓] Renamed: {old_file_path} to {new_file_path}")
    except FileNotFoundError:
        print(f"[X] Error: File not found at {old_file_path}")
    except FileExistsError:
        print(f"[X] Error: A file with the name {new_file_path} already exists. Skipping to avoid overwrite.")
    except Exception as e:
        print(f"[X] An unexpected error occurred while renaming {old_file_path}: {e}")

print(f"Starting file renaming process in directory: {DIR}")

for folder_name in os.listdir(DIR):
    folder_path = os.path.join(DIR, folder_name)
    
    # Ensure it's a directory
    if os.path.isdir(folder_path):
        print(f"\nProcessing folder: {folder_path}")
        j = 1 # Initialize counter for each subfolder
        
        # Get a sorted list of files to ensure consistent renaming order
        # Filter only files that start with "resize_" and are image files
        files_to_rename = []
        for filename in sorted(os.listdir(folder_path)):
            if filename.startswith("resized_") and filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
                files_to_rename.append(filename)

        if not files_to_rename:
            print(f"[i] No files starting with 'resized_' found in {folder_name}. Skipping.")
            continue

        for filename in files_to_rename:
            # Construct the new filename (e.g., resize_1.jpg, resize_2.jpg, etc.)
            # We enforce .jpg extension as per your previous code's output format.
            new_filename = f"resize_{j}.jpg" 
            
            # Call the renaming function
            rename_specific_files(folder_path, filename, new_filename)
            
            j += 1 # Increment counter for the next file
    else:
        print(f"[i] Skipping: {folder_path} is not a directory.")

print("\nFile renaming process completed.")