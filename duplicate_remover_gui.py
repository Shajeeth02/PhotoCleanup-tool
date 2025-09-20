import os
import shutil
from PIL import Image
import pillow_heif
from imagededup.methods import CNN
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

# Register HEIF plugin
pillow_heif.register_heif_opener()

# --- Functions ---

def select_images_folder():
    folder = filedialog.askdirectory(title="Select images folder")
    if folder:
        images_dir_var.set(folder)

def select_duplicates_folder():
    folder = filedialog.askdirectory(title="Select duplicates folder")
    if folder:
        duplicates_dir_var.set(folder)

def log(message):
    log_box.configure(state='normal')
    log_box.insert(tk.END, message + "\n")
    log_box.see(tk.END)
    log_box.configure(state='disabled')

def run_duplicate_removal():
    images_dir = images_dir_var.get()
    duplicates_dir = duplicates_dir_var.get()
    threshold = threshold_var.get()

    if not images_dir or not duplicates_dir:
        messagebox.showerror("Error", "Please select both folders")
        return

    converted_dir = os.path.join(images_dir, "_converted_jpgs")
    os.makedirs(converted_dir, exist_ok=True)
    os.makedirs(duplicates_dir, exist_ok=True)

    # Step 1: Convert HEIC → JPG and collect valid images
    valid_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.heic')
    all_images = []

    for root, _, files in os.walk(images_dir):
        for file in files:
            if file.lower().endswith(valid_extensions) and not file.lower().endswith('.aae'):
                fpath = os.path.join(root, file)
                try:
                    if file.lower().endswith(".heic"):
                        with Image.open(fpath) as img:
                            out_path = os.path.join(
                                converted_dir,
                                os.path.splitext(file)[0] + ".jpg"
                            )
                            img.convert("RGB").save(out_path, "JPEG")
                            all_images.append(out_path)
                            log(f"Converted HEIC → {out_path}")
                    else:
                        out_path = os.path.join(converted_dir, file)
                        if not os.path.exists(out_path):
                            shutil.copy2(fpath, out_path)
                        all_images.append(out_path)
                except Exception as e:
                    log(f"Skipping unreadable: {fpath} ({e})")

    if not all_images:
        messagebox.showerror("Error", "No valid images to process.")
        return

    log(f"Total images ready: {len(all_images)}")

    # Step 2: Initialize CNN
    cnn_encoder = CNN()

    # Step 3: Find duplicates
    duplicates = cnn_encoder.find_duplicates(
        image_dir=converted_dir,
        min_similarity_threshold=threshold,
        scores=True,
        recursive=True
    )

    log(f"Duplicate sets found: {len(duplicates)}")

    # Step 4: Move duplicates
    moved = set()
    for original, dup_list in duplicates.items():
        for dup_img, score in dup_list:
            if score >= threshold and dup_img not in moved:
                src_path = os.path.join(converted_dir, dup_img)
                if os.path.exists(src_path):
                    dest_path = os.path.join(duplicates_dir, dup_img)
                    shutil.move(src_path, dest_path)
                    moved.add(dup_img)
                    log(f"Moved duplicate: {dup_img} (similar to {original}, score={score:.3f})")

    log("✅ Duplicate removal complete!")

# --- GUI Setup ---
root = tk.Tk()
root.title("Duplicate Image Remover")

images_dir_var = tk.StringVar()
duplicates_dir_var = tk.StringVar()
threshold_var = tk.DoubleVar(value=0.9)

frame = ttk.Frame(root, padding=10)
frame.pack(fill='both', expand=True)

ttk.Label(frame, text="Images Folder:").grid(row=0, column=0, sticky='w')
ttk.Entry(frame, textvariable=images_dir_var, width=50).grid(row=0, column=1, padx=5)
ttk.Button(frame, text="Browse", command=select_images_folder).grid(row=0, column=2)

ttk.Label(frame, text="Duplicates Folder:").grid(row=1, column=0, sticky='w')
ttk.Entry(frame, textvariable=duplicates_dir_var, width=50).grid(row=1, column=1, padx=5)
ttk.Button(frame, text="Browse", command=select_duplicates_folder).grid(row=1, column=2)

ttk.Label(frame, text="Similarity Threshold:").grid(row=2, column=0, sticky='w')
ttk.Entry(frame, textvariable=threshold_var, width=10).grid(row=2, column=1, sticky='w', padx=5)

ttk.Button(frame, text="Run Duplicate Removal", command=run_duplicate_removal).grid(row=3, column=0, columnspan=3, pady=10)

log_box = tk.Text(frame, width=80, height=20, state='disabled')
log_box.grid(row=4, column=0, columnspan=3, pady=5)

root.mainloop()
