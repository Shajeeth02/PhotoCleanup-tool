# PhotoCleanup-tool
Remove duplicate images using visual similarity with a simple Python GUI.
# Duplicate Image Remover GUI

A Python GUI tool to **find and remove duplicate images** from your folders using **image similarity**, not just file names. Supports **HEIC** images and ignores `.AAE` files.

## Features

- Detect duplicates based on **CNN image similarity**  
- Convert **HEIC → JPEG** automatically  
- Move duplicates to a **separate folder**  
- Simple **Tkinter GUI** for folder selection  
- Adjustable **similarity threshold** (default 0.9)
  
```bash
git clone https://github.com/your-username/duplicate-image-remover-gui.git
cd duplicate-image-remover-gui

pip install -r requirements.txt

python duplicate_remover_gui.py
