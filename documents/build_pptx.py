"""
Build Scancer AI presentation for final year project panel.
Run: python3 build_pptx.py
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import copy

OUT = 'breast_cancer.pptx'

# ── colours ──────────────────────────────────────────────────────────────────
PINK   = RGBColor(0xFF, 0x69, 0xB4)
CYAN   = RGBColor(0x00, 0xD4, 0xFF)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
LGREY  = RGBColor(0xCC, 0xCC, 0xCC)
GOLD   = RGBColor(0xFF, 0xD7, 0x00)
GREEN  = RGBColor(0x00, 0xFF, 0x88)
RED    = RGBColor(0xFF, 0x44, 0x66)
DARK   = RGBColor(0x08, 0x05, 0x1A)
MUTED  = RGBColor(0xAA, 0x88, 0xAA)

prs = Presentation(OUT)

# slide dimensions (widescreen 16:9 — already set in template)
W = prs.slide_width   # 10080625 EMU  ≈ 10 in
H = prs.slide_height  # 5670550  EMU  ≈ 5.63 in

LAYOUT_TITLE    = prs.slide_layouts[0]   # Blueprint Plans (title slide)
LAYOUT_CONTENT  = prs.slide_layouts[2]   # Standard (content)

# ── helpers ───────────────────────────────────────────────────────────────────

def add_slide(layout=None):
    if layout is None:
        layout = LAYOUT_CONTENT
    return prs.slides.add_slide(layout)


def txb(slide, text, l, t, w, h,
        size=18, bold=False, color=WHITE, align=PP_ALIGN.LEFT,
        italic=False, wrap=True):
    """Add a text box and return the shape."""
    tf = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf.text_frame.word_wrap = wrap
    p = tf.text_frame.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return tf


def heading(slide, text, t_offset=0.18):
    """Pink bold heading bar."""
    txb(slide, text, 0.3, t_offset, 9.4, 0.45,
        size=22, bold=True, color=PINK, align=PP_ALIGN.LEFT)


def bullet_box(slide, items, l, t, w, h, size=14, color=WHITE, bullet='•'):
    """Multi-line bullet text box."""
    tf = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf.text_frame.word_wrap = True
    first = True
    for item in items:
        if first:
            p = tf.text_frame.paragraphs[0]
            first = False
        else:
            p = tf.text_frame.add_paragraph()
        p.space_before = Pt(3)
        run = p.add_run()
        run.text = f'{bullet}  {item}'
        run.font.size = Pt(size)
        run.font.color.rgb = color
    return tf


def divider(slide, t):
    """Thin horizontal rule."""
    line = slide.shapes.add_shape(
        1,  # MSO_SHAPE_TYPE.LINE → use freeform
        Inches(0.3), Inches(t), Inches(9.4), Pt(1))
    line.line.color.rgb = PINK
    line.line.width = Pt(0.5)


def metric_box(slide, label, value, color, l, t, w=1.8, h=0.9):
    """Coloured metric card."""
    from pptx.util import Pt
    box = slide.shapes.add_shape(
        1, Inches(l), Inches(t), Inches(w), Inches(h))
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor(0x12, 0x07, 0x1E)
    box.line.color.rgb = color
    box.line.width = Pt(1.2)
    # value
    txb(slide, value, l+0.05, t+0.02, w-0.1, 0.45,
        size=20, bold=True, color=color, align=PP_ALIGN.CENTER)
    # label
    txb(slide, label, l+0.05, t+0.48, w-0.1, 0.35,
        size=10, bold=False, color=LGREY, align=PP_ALIGN.CENTER)


# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 1 — already exists (title slide), fill it
# ─────────────────────────────────────────────────────────────────────────────
s1 = prs.slides[0]
for ph in s1.placeholders:
    if ph.placeholder_format.idx == 0:
        ph.text = 'Scancer AI'
        ph.text_frame.paragraphs[0].runs[0].font.size = Pt(44)
        ph.text_frame.paragraphs[0].runs[0].font.bold = True
        ph.text_frame.paragraphs[0].runs[0].font.color.rgb = PINK
    else:
        ph.text = (
            'AI-Assisted Breast Cancer Diagnosis System\n'
            'Final Year Project Presentation\n'
            'Department of Computer Science'
        )
        for para in ph.text_frame.paragraphs:
            for run in para.runs:
                run.font.color.rgb = LGREY
                run.font.size = Pt(18)

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 2 — already exists, use as "Problem Statement"
# ─────────────────────────────────────────────────────────────────────────────
s2 = prs.slides[1]
for ph in s2.placeholders:
    if ph.placeholder_format.idx == 0:
        ph.text = 'Problem Statement'
        ph.text_frame.paragraphs[0].runs[0].font.size = Pt(28)
        ph.text_frame.paragraphs[0].runs[0].font.bold = True
        ph.text_frame.paragraphs[0].runs[0].font.color.rgb = PINK
    else:
        ph.text = ''

bullet_box(s2, [
    'Breast cancer is the most common cancer in women worldwide — 2.3 million new cases annually (WHO, 2022).',
    'Early detection is the single most critical factor in improving survival rates.',
    'Radiologists face high workloads, leading to diagnostic fatigue and missed findings.',
    'Access to specialist radiologists is severely limited in low-resource settings.',
    'Existing AI tools are often single-modality, expensive, or not accessible as standalone desktop tools.',
], 0.4, 1.1, 9.2, 3.8, size=15, color=WHITE)

txb(s2, 'Objective: Build an accessible, multi-modal AI desktop tool that assists clinicians in classifying breast cancer from medical images.',
    0.4, 4.6, 9.2, 0.7, size=13, bold=True, color=CYAN, italic=True)

prs.save(OUT)
print('Part 1 saved.')

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 3 — Literature Review / Related Work
# ─────────────────────────────────────────────────────────────────────────────
s3 = add_slide()
heading(s3, 'Literature Review')
divider(s3, 0.65)

txb(s3, 'Existing AI approaches to breast cancer detection:', 0.4, 0.75, 9.2, 0.35, size=13, color=CYAN, bold=True)

rows = [
    ('Approach', 'Modality', 'Key Finding', 'Limitation'),
    ('CNN (VGG16)', 'Histopathology', '~96% accuracy on BreaKHis', 'Single modality, no clinical UI'),
    ('EfficientNetV2 + CBAM', 'Histopathology 400X', '98.96% accuracy', 'Research only, not deployable'),
    ('Transformer (ViT)', 'DCE-MRI', '0.92 AUC baseline', 'High compute, no desktop app'),
    ('ResNet-50', 'Ultrasound', '~88% accuracy', 'Limited dataset generalisation'),
    ('CAD Systems (commercial)', 'Mammography', 'FDA-cleared tools exist', 'Expensive, single modality'),
]

col_w = [1.8, 1.6, 3.0, 2.6]
col_x = [0.35, 2.2, 3.85, 6.9]
row_h = 0.38
row_y = 1.15

for r, row in enumerate(rows):
    for c, (cell, cx, cw) in enumerate(zip(row, col_x, col_w)):
        is_header = (r == 0)
        bg_color = RGBColor(0x1A, 0x07, 0x30) if is_header else (
            RGBColor(0x0C, 0x04, 0x1A) if r % 2 == 0 else RGBColor(0x10, 0x06, 0x22))
        box = s3.shapes.add_shape(1, Inches(cx), Inches(row_y + r * row_h),
                                   Inches(cw), Inches(row_h))
        box.fill.solid()
        box.fill.fore_color.rgb = bg_color
        box.line.color.rgb = RGBColor(0x2A, 0x10, 0x40)
        box.line.width = Pt(0.5)
        txb(s3, cell, cx + 0.05, row_y + r * row_h + 0.04, cw - 0.1, row_h - 0.05,
            size=10 if not is_header else 11,
            bold=is_header,
            color=PINK if is_header else WHITE)

txb(s3, 'Gap: No open-source, multi-modal, desktop-deployable AI tool exists for breast cancer diagnosis.',
    0.4, 3.55, 9.2, 0.5, size=13, bold=True, color=GOLD, italic=True)

bullet_box(s3, [
    'Scancer AI addresses this gap by combining 4 modalities in a single PyQt6 desktop application.',
    'Uses EfficientNetB3 transfer learning — proven state-of-the-art backbone for medical imaging.',
    'Adds Grad-CAM explainability and exportable clinical reports — features absent in most research prototypes.',
], 0.4, 4.1, 9.2, 1.3, size=13, color=LGREY)

prs.save(OUT)
print('Part 2 saved.')

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 4 — System Overview / Architecture
# ─────────────────────────────────────────────────────────────────────────────
s4 = add_slide()
heading(s4, 'System Architecture')
divider(s4, 0.65)

# Left column — architecture description
txb(s4, 'Application Stack', 0.35, 0.75, 3.0, 0.35, size=13, bold=True, color=CYAN)
bullet_box(s4, [
    'Frontend: PyQt6 desktop UI (Python 3.13)',
    'Inference: TensorFlow / Keras',
    'Image Processing: OpenCV (cv2)',
    'Database: SQLite3 (prediction history)',
    'Explainability: Grad-CAM heatmaps',
    'Reports: Exportable .txt clinical reports',
], 0.35, 1.12, 3.5, 2.8, size=12, color=WHITE)

# Middle column — flow diagram (text-based)
txb(s4, 'Inference Pipeline', 3.95, 0.75, 3.0, 0.35, size=13, bold=True, color=CYAN)
flow_steps = [
    ('1. Upload Image', PINK),
    ('↓', MUTED),
    ('2. Select Modality', PINK),
    ('↓', MUTED),
    ('3. Preprocess (224×224 RGB)', LGREY),
    ('↓', MUTED),
    ('4. EfficientNetB3 Inference', GOLD),
    ('↓', MUTED),
    ('5. Softmax → Class + Confidence', LGREY),
    ('↓', MUTED),
    ('6. Grad-CAM Heatmap', GREEN),
    ('↓', MUTED),
    ('7. Results + Clinical Report', CYAN),
]
y = 1.12
for step, col in flow_steps:
    txb(s4, step, 3.95, y, 3.2, 0.28, size=11, color=col, align=PP_ALIGN.CENTER)
    y += 0.28

# Right column — UI pages
txb(s4, 'Application Pages', 7.3, 0.75, 2.4, 0.35, size=13, bold=True, color=CYAN)
bullet_box(s4, [
    'Splash Screen',
    'Home (ECG animation)',
    'Analysis Console',
    'Results & Heatmap',
    'Prediction History',
    'Settings',
    'Help & About',
], 7.3, 1.12, 2.4, 2.8, size=12, color=WHITE)

# Bottom — tech stack pills
txb(s4, 'Tech Stack:', 0.35, 4.55, 1.2, 0.35, size=12, bold=True, color=MUTED)
pills = [('PyQt6', PINK), ('TensorFlow', GOLD), ('OpenCV', CYAN), ('EfficientNetB3', GREEN), ('SQLite3', LGREY), ('Python 3.13', MUTED)]
px = 1.6
for label, col in pills:
    box = s4.shapes.add_shape(1, Inches(px), Inches(4.52), Inches(1.35), Inches(0.38))
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor(0x1A, 0x07, 0x30)
    box.line.color.rgb = col
    box.line.width = Pt(1)
    txb(s4, label, px + 0.05, 4.54, 1.25, 0.34, size=11, bold=True, color=col, align=PP_ALIGN.CENTER)
    px += 1.42

prs.save(OUT)
print('Part 3 saved.')

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 5 — Datasets
# ─────────────────────────────────────────────────────────────────────────────
s5 = add_slide()
heading(s5, 'Datasets Used')
divider(s5, 0.65)

datasets = [
    ('🔊 Ultrasound', 'BUSI Dataset (Kaggle)', '~8,000 images (train+val)', 'benign / malignant', '#00AAFF'),
    ('🧫 Histopathology', 'BreaKHis 400X (Kaggle)', '1,693 images (1,148 mal / 547 ben)', 'benign / malignant', '#AA44FF'),
    ('🧲 MRI', 'DCE-MRI Dataset (Kaggle)', '20,226 images (balanced)', 'benign / malignant', '#00FF88'),
    ('☢  CT/X-ray', 'Colorized Medical Imaging (Kaggle)', '1,400 images (balanced)', 'benign / malignant', '#FFD700'),
]

y = 0.78
for icon_title, source, size, classes, col in datasets:
    box = s5.shapes.add_shape(1, Inches(0.3), Inches(y), Inches(9.4), Inches(0.95))
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor(0x0C, 0x04, 0x1A)
    box.line.color.rgb = RGBColor(col[1:3], col[3:5], col[5:7]) if False else RGBColor(
        int(col[1:3],16), int(col[3:5],16), int(col[5:7],16))
    box.line.width = Pt(1)
    txb(s5, icon_title, 0.4, y+0.08, 2.2, 0.4, size=13, bold=True,
        color=RGBColor(int(col[1:3],16), int(col[3:5],16), int(col[5:7],16)))
    txb(s5, f'Source: {source}', 2.65, y+0.05, 3.5, 0.35, size=11, color=LGREY)
    txb(s5, f'Size: {size}', 2.65, y+0.42, 3.5, 0.35, size=11, color=MUTED)
    txb(s5, f'Classes: {classes}', 6.2, y+0.05, 3.3, 0.35, size=11, color=WHITE)
    txb(s5, 'Input: 224×224 RGB  |  Normalised [0,1]', 6.2, y+0.42, 3.3, 0.35, size=10, color=MUTED)
    y += 1.05

txb(s5, 'All datasets sourced from Kaggle via kagglehub API. Class imbalance handled with sklearn compute_class_weight.',
    0.3, 4.88, 9.4, 0.45, size=11, italic=True, color=MUTED)

prs.save(OUT)
print('Part 4 saved.')

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 6 — Model Architecture & Training Methodology
# ─────────────────────────────────────────────────────────────────────────────
s6 = add_slide()
heading(s6, 'Model Architecture & Training Methodology')
divider(s6, 0.65)

txb(s6, 'Backbone: EfficientNetB3 (ImageNet pre-trained)', 0.35, 0.75, 9.2, 0.38, size=14, bold=True, color=GOLD)

# Architecture diagram (text)
arch_steps = [
    'Input (224×224×3)',
    '→  Lambda: EfficientNet preprocess_input',
    '→  EfficientNetB3 (frozen in Phase 1)',
    '→  GlobalAveragePooling2D',
    '→  Dropout (0.3)',
    '→  Dense (128, ReLU)',
    '→  Dropout (0.2)',
    '→  Dense (2, Softmax)  →  [benign, malignant]',
]
y = 1.18
for step in arch_steps:
    txb(s6, step, 0.5, y, 4.5, 0.3, size=11, color=WHITE if '→' not in step[:2] else CYAN)
    y += 0.3

# Right — training strategy
txb(s6, 'Two-Phase Transfer Learning', 5.1, 0.75, 4.5, 0.38, size=13, bold=True, color=CYAN)
bullet_box(s6, [
    'Phase 1 — Head Training (base frozen):',
    '  • Adam lr=1e-3  |  15–20 epochs',
    '  • Sparse categorical cross-entropy',
    '  • Class weights for imbalance',
    '',
    'Phase 2 — Fine-tuning (top 40 layers unfrozen):',
    '  • Adam lr=1e-5  |  up to 30 epochs',
    '  • EarlyStopping (patience=8)',
    '  • ReduceLROnPlateau',
    '  • ModelCheckpoint (best val_accuracy)',
], 5.1, 1.18, 4.5, 2.8, size=11, color=WHITE, bullet='')

# Augmentation
txb(s6, 'Data Augmentation Applied:', 0.35, 4.15, 4.5, 0.35, size=12, bold=True, color=PINK)
bullet_box(s6, [
    'Random horizontal & vertical flip',
    'Random rotation (90° steps)',
    'Random brightness ±15%',
    'Random contrast ±15%',
    'Random saturation ±15% (CT/X-ray)',
], 0.35, 4.5, 4.5, 1.1, size=11, color=LGREY)

txb(s6, 'Evaluation Metrics:', 5.1, 4.15, 4.5, 0.35, size=12, bold=True, color=PINK)
bullet_box(s6, [
    'Validation Accuracy  (target ≥ 90%)',
    'AUC-ROC  (target ≥ 0.95)',
    'Malignant Recall / Sensitivity  (target ≥ 90%)',
    'Precision, F1-score per class',
    'Confusion Matrix',
], 5.1, 4.5, 4.5, 1.1, size=11, color=LGREY)

prs.save(OUT)
print('Part 5 saved.')

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 7 — Experimental Results
# ─────────────────────────────────────────────────────────────────────────────
s7 = add_slide()
heading(s7, 'Experimental Results')
divider(s7, 0.65)

# Results table
results = [
    ('Modality',       'Val Acc',  'Test Acc', 'AUC-ROC', 'Mal. Recall', 'Status'),
    ('Ultrasound',     '92.67%',   '92.67%',   '0.9666',  '93.00%',      '✅ All targets met'),
    ('Histopathology', '87.89%',   '75.05%',   '0.8312',  '74.53%',      '⚠ Partial (small dataset)'),
    ('MRI',            '93.13%',   '84.24%',   '0.9343',  '79.02%',      '⚠ Val target met'),
    ('CT/X-ray',       '67.00%',   '64.75%',   '0.6736',  '65.50%',      '❌ Dataset limitation'),
]

col_w = [1.7, 1.1, 1.1, 1.1, 1.2, 3.0]
col_x = [0.3, 2.05, 3.2, 4.35, 5.5, 6.75]
row_h = 0.42
row_y = 0.78

status_colors = {
    '✅ All targets met':       GREEN,
    '⚠ Partial (small dataset)': GOLD,
    '⚠ Val target met':          GOLD,
    '❌ Dataset limitation':      RED,
}

for r, row in enumerate(results):
    for c, (cell, cx, cw) in enumerate(zip(row, col_x, col_w)):
        is_header = (r == 0)
        bg = RGBColor(0x1A, 0x07, 0x30) if is_header else (
             RGBColor(0x0C, 0x04, 0x1A) if r % 2 == 0 else RGBColor(0x10, 0x06, 0x22))
        box = s7.shapes.add_shape(1, Inches(cx), Inches(row_y + r * row_h),
                                   Inches(cw), Inches(row_h))
        box.fill.solid()
        box.fill.fore_color.rgb = bg
        box.line.color.rgb = RGBColor(0x2A, 0x10, 0x40)
        box.line.width = Pt(0.5)
        cell_color = PINK if is_header else (
            status_colors.get(cell, WHITE) if c == 5 else WHITE)
        txb(s7, cell, cx+0.04, row_y + r*row_h + 0.06, cw-0.08, row_h-0.1,
            size=10 if not is_header else 11, bold=is_header, color=cell_color,
            align=PP_ALIGN.CENTER)

# Metric cards
metrics = [
    ('Best Model', 'Ultrasound', CYAN),
    ('Best AUC', '0.9666', GREEN),
    ('Best Recall', '93.00%', PINK),
    ('Models Trained', '4 / 4', GOLD),
]
mx = 0.3
for label, val, col in metrics:
    metric_box(s7, label, val, col, mx, 3.0, w=2.2, h=0.85)
    mx += 2.35

# Analysis notes
txb(s7, 'Key Observations:', 0.3, 3.98, 9.4, 0.32, size=12, bold=True, color=CYAN)
bullet_box(s7, [
    'Ultrasound model exceeded all targets: 92.67% accuracy, AUC 0.97, 93% malignant recall.',
    'MRI model achieved strong validation accuracy (93.13%) but test accuracy (84.24%) indicates some overfitting.',
    'Histopathology model limited by small dataset (1,693 images); TTA improved accuracy from 75% to 77.8%.',
    'CT/X-ray model underperformed — colorized dataset proved insufficient for EfficientNetB3 transfer learning.',
], 0.3, 4.32, 9.4, 1.2, size=12, color=LGREY)

prs.save(OUT)
print('Part 6 saved.')

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 8 — Application Demo / Features
# ─────────────────────────────────────────────────────────────────────────────
s8 = add_slide()
heading(s8, 'Application Features & Demo')
divider(s8, 0.65)

features = [
    ('🩺 3-Step Diagnosis Workflow',
     'Select modality → Upload image → Run diagnosis. Background QThread prevents UI freeze during inference.',
     PINK),
    ('🌡 Grad-CAM Explainability',
     'Gradient-weighted Class Activation Maps highlight regions that influenced the AI decision, displayed as a colour heatmap overlay.',
     CYAN),
    ('📊 Animated Results Dashboard',
     'Radial confidence rings animate to show per-class probabilities. Verdict displayed with colour-coded severity (green/amber/red).',
     GOLD),
    ('💾 Clinical Report Export',
     'One-click export of a structured .txt report: classification, confidence breakdown, clinical recommendation, and disclaimer.',
     GREEN),
    ('🗂 Prediction History',
     'All predictions persisted in SQLite3. Clinicians can review past diagnoses with full metadata.',
     MUTED),
    ('⚙ Configurable Settings',
     'Model file paths and confidence threshold configurable at runtime — no code changes needed.',
     LGREY),
]

y = 0.78
for i, (title, desc, col) in enumerate(features):
    lx = 0.3 if i % 2 == 0 else 5.05
    ly = y + (i // 2) * 1.45
    box = s8.shapes.add_shape(1, Inches(lx), Inches(ly), Inches(4.55), Inches(1.3))
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor(0x0C, 0x04, 0x1A)
    box.line.color.rgb = col
    box.line.width = Pt(1)
    txb(s8, title, lx+0.1, ly+0.08, 4.35, 0.38, size=12, bold=True, color=col)
    txb(s8, desc, lx+0.1, ly+0.48, 4.35, 0.75, size=10, color=LGREY, wrap=True)

txb(s8, '⚕  Disclaimer shown on every result: "This AI output is intended to assist — not replace — clinical judgment."',
    0.3, 5.1, 9.4, 0.4, size=11, italic=True, color=MUTED)

prs.save(OUT)
print('Part 7 saved.')

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 9 — Discussion: Challenges & Limitations
# ─────────────────────────────────────────────────────────────────────────────
s9 = add_slide()
heading(s9, 'Discussion: Challenges & Limitations')
divider(s9, 0.65)

txb(s9, 'Challenges Encountered', 0.35, 0.75, 4.5, 0.38, size=13, bold=True, color=PINK)
bullet_box(s9, [
    'CT/X-ray dataset (colorized) proved insufficient — EfficientNetB3 could not learn meaningful features from artificially colourised grayscale images.',
    'Histopathology dataset (1,693 images) is small for deep learning; class imbalance (2:1 malignant:benign) required class weighting.',
    'MRI model shows a val/test accuracy gap (93% vs 84%) suggesting some overfitting despite augmentation.',
    'Grad-CAM requires re-loading the model without compilation — handled via a dedicated background QThread to avoid UI blocking.',
    'PyQt6 + TensorFlow integration required careful thread management (QThread workers) to prevent crashes.',
], 0.35, 1.15, 4.5, 2.8, size=12, color=WHITE)

txb(s9, 'Limitations', 5.1, 0.75, 4.5, 0.38, size=13, bold=True, color=GOLD)
bullet_box(s9, [
    'Models trained on public Kaggle datasets — not validated on real clinical data from hospitals.',
    'CT/X-ray model (64.75% accuracy) is not clinically reliable in its current state.',
    'Grad-CAM implementation uses approximate Gaussian blur overlay on the analysis page (full Grad-CAM runs on results page only).',
    'No DICOM support — application accepts standard image formats (PNG, JPG) only.',
    'No multi-instance or network deployment — desktop-only application.',
    'Models not externally validated or peer-reviewed.',
], 5.1, 1.15, 4.5, 2.8, size=12, color=WHITE)

txb(s9, 'Ethical Considerations', 0.35, 4.1, 9.2, 0.38, size=13, bold=True, color=CYAN)
bullet_box(s9, [
    'The system is explicitly designed as a decision-support tool, not a replacement for clinical diagnosis.',
    'Every result screen and exported report includes a mandatory disclaimer.',
    'Patient images are processed locally — no data is transmitted to external servers.',
], 0.35, 4.5, 9.2, 1.0, size=12, color=LGREY)

prs.save(OUT)
print('Part 8 saved.')

# ─────────────────────────────────────────────────────────────────────────────
# SLIDE 10 — Conclusion & Future Work
# ─────────────────────────────────────────────────────────────────────────────
s10 = add_slide()
heading(s10, 'Conclusion & Future Work')
divider(s10, 0.65)

txb(s10, 'Conclusion', 0.35, 0.75, 4.5, 0.38, size=13, bold=True, color=PINK)
bullet_box(s10, [
    'Scancer AI is a fully functional, multi-modal AI-assisted breast cancer diagnosis desktop application.',
    'Successfully trained 4 deep learning models using EfficientNetB3 transfer learning across 4 imaging modalities.',
    'Ultrasound model achieved all clinical targets: 92.67% accuracy, AUC 0.97, 93% malignant recall.',
    'The application provides a complete clinical workflow: image upload → AI diagnosis → Grad-CAM → report export.',
    'Demonstrates that open-source, accessible AI diagnostic tools can be built with Python, PyQt6, and TensorFlow.',
], 0.35, 1.15, 4.5, 2.6, size=12, color=WHITE)

txb(s10, 'Future Work', 5.1, 0.75, 4.5, 0.38, size=13, bold=True, color=CYAN)
bullet_box(s10, [
    'Retrain CT/X-ray model on a higher-quality, non-colorized dataset (e.g., CBIS-DDSM mammography).',
    'Expand histopathology training data via data synthesis (GANs) or additional BreaKHis magnifications.',
    'Add DICOM file support for direct integration with hospital PACS systems.',
    'Implement multi-label classification to support simultaneous multi-modality analysis.',
    'Conduct clinical validation study with radiologists to measure real-world diagnostic accuracy.',
    'Deploy as a web application (FastAPI + React) for broader accessibility.',
    'Integrate patient management system with secure login and audit trail.',
], 5.1, 1.15, 4.5, 2.6, size=12, color=WHITE)

# Summary metrics row
txb(s10, 'Project Deliverables Summary', 0.35, 3.9, 9.3, 0.38, size=13, bold=True, color=GOLD)
deliverables = [
    ('PyQt6 UI', '✅ Complete', GREEN),
    ('4 AI Models', '✅ Trained', GREEN),
    ('Grad-CAM', '✅ Working', GREEN),
    ('History DB', '✅ SQLite3', GREEN),
    ('Report Export', '✅ .txt', GREEN),
    ('Clinical Validation', '🔜 Future', GOLD),
]
dx = 0.35
for label, status, col in deliverables:
    box = s10.shapes.add_shape(1, Inches(dx), Inches(4.32), Inches(1.5), Inches(0.75))
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor(0x0C, 0x04, 0x1A)
    box.line.color.rgb = col
    box.line.width = Pt(1)
    txb(s10, status, dx+0.05, 4.34, 1.4, 0.32, size=12, bold=True, color=col, align=PP_ALIGN.CENTER)
    txb(s10, label, dx+0.05, 4.68, 1.4, 0.32, size=10, color=LGREY, align=PP_ALIGN.CENTER)
    dx += 1.58

txb(s10, 'Thank you — Questions Welcome',
    0.35, 5.12, 9.3, 0.38, size=16, bold=True, color=PINK, align=PP_ALIGN.CENTER)

prs.save(OUT)
print('Part 9 saved.')
print(f'\nDone! Presentation saved to: documents/{OUT}')
print(f'Total slides: {len(prs.slides)}')
