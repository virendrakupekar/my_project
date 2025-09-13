import os

# Path to your dataset folder
dataset_path = "/home/virendradk3536/license_reader_project/dataset"

splits = ["train", "valid", "test"]

for split in splits:
    img_dir = os.path.join(dataset_path, split, "images")
    lbl_dir = os.path.join(dataset_path, split, "labels")

    num_images = len([f for f in os.listdir(img_dir) if f.endswith(('.jpg', '.png', '.jpeg'))])
    num_labels = len([f for f in os.listdir(lbl_dir) if f.endswith('.txt')])

    print(f"{split.capitalize()} - Images: {num_images}, Annotations: {num_labels}")

