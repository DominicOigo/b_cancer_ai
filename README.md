[README.md](https://github.com/user-attachments/files/28281711/README.md)
# b_cancer_ai
Multimodal breast cancer diagnostic tool

# Scancer AI — Project Summary
**Date:** 2026-03-18  
**Author:** Kiro AI  

---

## Overview

**Scancer AI** is a desktop application for AI-assisted breast cancer diagnosis. Built with PyQt6 and TensorFlow, it accepts medical images across 4 imaging modalities, runs them through trained deep learning models, and produces clinical-grade diagnostic results with confidence scores, a Grad-CAM heatmap overlay, and an exportable clinical report.

---

## Project Structure

```
breast_cancer_ai/
├── app/
│   ├── main.py              # Entry point — bootstraps app, wires pages
│   ├── history.db           # SQLite database for prediction history
│   ├── assets/styles.qss    # Dark purple/pink medical UI theme
│   ├── core/
│   │   ├── predictor.py     # Model loading, image preprocessing, inference
│   │   └── history_db.py    # SQLite CRUD — save/retrieve/delete predictions
│   └── ui/
│       ├── splash.py        # Animated splash screen on launch
│       ├── navbar.py        # Top navigation bar with page routing
│       ├── home.py          # Landing page (animated ECG heartbeat + particles)
│       ├── analysis.py      # Core page: modality select → image upload → diagnose
│       ├── results.py       # Animated results display + clinical report export
│       ├── history.py       # Past predictions viewer
│       ├── settings.py      # Model paths + confidence threshold configuration
│       ├── help.py          # Help/usage page
│       ├── about.py         # About page
│       └── widgets.py       # Reusable widgets: HeartbeatWidget, ParticleWidget,
│                              RadialRing, ModalityCard, DropZone, FadeWidget
├── models/                  # ← EMPTY — trained .h5 model files go here
├── notebooks/               # ← EMPTY — training notebooks go here
├── datasets/                # 4 .txt files with Kaggle dataset links & API snippets
├── documents/               # Project documentation (this file)
└── images/                  # UI assets: logo, ribbons, awareness images
```

---

## Application Flow

1. **Splash screen** → animated intro on launch
2. **Home page** → animated ECG heartbeat, particle background, "Begin Consultation" button
3. **Analysis page** (3-step workflow):
   - Step 1: Select imaging modality (Ultrasound / Histopathology / MRI / CT/X-ray)
   - Step 2: Upload or drag-and-drop a patient image
   - Step 3: Run diagnosis → spawns a background `QThread` worker
4. **Results page** → animated radial confidence rings, verdict (NORMAL / BENIGN / MALIGNANT), Grad-CAM heatmap overlay, clinical recommendation text, exportable `.txt` report
5. **History page** → SQLite-backed log of all past predictions
6. **Settings page** → configure model file paths + confidence threshold slider

---

## The 4 Modalities

| Modality | Model File | Output Classes |
|---|---|---|
| Ultrasound | `ultrasound_model.h5` | benign, malignant, normal |
| Histopathology | `histopathology_model.h5` | benign, malignant |
| MRI | `mri_model.h5` | benign, malignant, normal |
| CT/X-ray | `ct_xray_model.h5` | benign, malignant, normal |

All models expect **224×224 RGB** input, normalized to `[0, 1]`.

---

## Datasets

### 1. Ultrasound
- **Kaggle:** `vuppalaadithyasairam/ultrasound-breast-images-for-breast-cancer`
- **Source:** BUSI (Breast Ultrasound Images) dataset
- **Size:** ~780 images, ~500×500px, PNG format
- **Classes:** benign (437), malignant (210), normal (133)
- **Notes:** Includes segmentation masks alongside original images

### 2. Histopathology
- **Kaggle:** `forderation/breakhis-400x`
- **Source:** BreaKHis dataset — 400X optical magnification subset
- **Size:** ~1,693 images (1,146 malignant, 547 benign)
- **Classes:** benign, malignant
- **Notes:** Microscopic tissue images, 700×460px, RGB PNG. State-of-the-art models (EfficientNetV2 + CBAM) have achieved 98.96% accuracy on this subset.

### 3. MRI
- **Kaggle:** `abenjelloun/breast-mri-tumor-classification-dataset`
- **Source:** Dynamic Contrast-Enhanced (DCE) MRI scans
- **Classes:** benign, malignant (binary classification)
- **Notes:** Transformer-based models on similar DCE-MRI data have achieved 0.92 AUC baseline

### 4. CT / X-ray
- **Kaggle:** `shuvokumarbasakbd/breast-cancer-medical-imaging-colorized-dataset`
- **Secondary:** `shuvokumarbasakbd/medical-imaging-ct-xray-colorization-dataset`
- **Classes:** benign, malignant, normal
- **Notes:** Colorized medical imaging dataset — color enhancement aids visual discrimination

---

## Inference Pipeline (`core/predictor.py`)

```
image_path
    → cv2.imread → resize(224,224) → cvtColor(BGR→RGB) → normalize(/255) → add batch dim
    → model.predict()
    → softmax probabilities
    → top class + confidence + all class scores
```

- Models are lazy-loaded and cached in memory after first use (`_model_cache` dict)
- `is_model_available()` checks for `.h5` file existence before attempting load
- The UI shows a clear error if a model file is missing

---

## Current Status

| Component | Status |
|---|---|
| Full PyQt6 UI | ✅ Complete |
| Inference pipeline | ✅ Complete (awaiting models) |
| SQLite history | ✅ Complete |
| Clinical report export | ✅ Complete |
| Grad-CAM heatmap (approximate) | ✅ Complete (Gaussian blur overlay) |
| Ultrasound model | ❌ Not trained |
| Histopathology model | ❌ Not trained |
| MRI model | ❌ Not trained |
| CT/X-ray model | ❌ Not trained |
| Training notebooks | ❌ Not written |

---

## Next Steps — Model Training

For each modality, a Jupyter notebook must be written that:

1. Downloads the dataset via `kagglehub`
2. Preprocesses images to 224×224 RGB
3. Applies data augmentation (flip, rotate, zoom, brightness)
4. Trains a **transfer learning** model — recommended backbone: **EfficientNetB3** (already referenced in the UI)
5. Uses class-weight balancing to handle dataset imbalance
6. Targets **≥90% validation accuracy**
7. Saves the final model to `models/<modality>_model.h5`

### Recommended Architecture per Modality

| Modality | Backbone | Strategy |
|---|---|---|
| Ultrasound | EfficientNetB3 | Fine-tune top layers, class weights for imbalance |
| Histopathology | EfficientNetB3 or EfficientNetV2B0 | Strong augmentation, binary CE loss |
| MRI | EfficientNetB3 | Fine-tune with low LR, small dataset handling |
| CT/X-ray | EfficientNetB3 | Leverage colorization, 3-class softmax |

### Target Metrics
- Validation accuracy: **≥90%**
- AUC-ROC: **≥0.95**
- Malignant class recall (sensitivity): **≥90%** — critical for clinical safety

---

## Tech Stack

| Layer | Technology |
|---|---|
| UI Framework | PyQt6 |
| Deep Learning | TensorFlow / Keras |
| Image Processing | OpenCV (cv2) |
| Data Science | NumPy |
| Dataset Download | kagglehub |
| Database | SQLite3 |
| Language | Python 3.13 |


<img width="1112" height="753" alt="analyse_page" src="https://github.com/user-attachments/assets/a689d021-0a6a-41fa-8b7d-d0ebf1b4bb5e" />

<img width="1109" height="753" alt="diagnosstic" src="https://github.com/user-attachments/assets/db9491b3-a9e2-43ed-a864-a2dff68b41da" />


<img width="1110" height="772" alt="Screenshot From 2026-03-24 10-26-32" src="https://github.com/user-attachments/assets/6d8d3311-3716-40dc-887e-64f49df9b9f2" />

