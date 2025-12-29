import os
import shutil

# CHANGE THIS
SOURCE_DIR = "D:\\TAHA\\CODES\\PROJECTS\\Medical_Image_Analyzer\\sample_data"
OUTPUT_DIR = "D:\\TAHA\\CODES\\PROJECTS\\Medical_Image_Analyzer\\separated_images"

STEP = 1000
EXT = ".dcm"

# get sorted list of dcm files
images = sorted([
    f for f in os.listdir(SOURCE_DIR)
    if f.lower().endswith(EXT)
])

total = len(images)

for limit in range(STEP, total + 1, STEP):
    folder_name = str(limit)
    folder_path = os.path.join(OUTPUT_DIR, folder_name)
    os.makedirs(folder_path, exist_ok=True)

    # copy first `limit` images
    for img in images[:limit]:
        src = os.path.join(SOURCE_DIR, img)
        dst = os.path.join(folder_path, img)

        # avoid re-copying if already exists
        if not os.path.exists(dst):
            shutil.copy2(src, dst)

print("Done creating cumulative folders.")
