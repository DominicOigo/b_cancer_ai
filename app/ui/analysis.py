"""
ui/analysis.py — Single responsibility: modality selection, image upload/drop,
                 and triggering prediction. Fixed layout, no scroll.
"""
import os
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QFileDialog, QFrame, QSizePolicy)
from PyQt6.QtCore import Qt, pyqtSignal, QThread, pyqtSlot
from PyQt6.QtGui import QPixmap, QImage
from .widgets import ModalityCard, DropZone
from core import predictor


class PredictWorker(QThread):
    result_ready = pyqtSignal(dict)
    error        = pyqtSignal(str)

    def __init__(self, modality: str, image_path: str):
        super().__init__()
        self._modality   = modality
        self._image_path = image_path

    def run(self):
        try:
            self.result_ready.emit(predictor.predict(self._modality, self._image_path))
        except Exception as ex:
            self.error.emit(str(ex))


# ── thin divider ─────────────────────────────────────────────────────────────
def _divider():
    line = QFrame()
    line.setFrameShape(QFrame.Shape.HLine)
    line.setFixedHeight(1)
    line.setStyleSheet('background:#1A0A2A; border:none;')
    return line


# ── labelled image card ───────────────────────────────────────────────────────
def _img_card(title: str, title_color: str, w: int, h: int):
    """Returns (card_frame, image_label)."""
    card = QFrame()
    card.setFixedSize(w, h)
    card.setStyleSheet(
        f'background:#08051A; border:1px solid #2A1040; border-radius:12px;')
    lay = QVBoxLayout(card)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(0)

    hdr = QLabel(title)
    hdr.setAlignment(Qt.AlignmentFlag.AlignCenter)
    hdr.setFixedHeight(26)
    hdr.setStyleSheet(
        f'color:{title_color}; font-size:11px; font-weight:700;'
        f'background:transparent; border:none; padding:0;')
    lay.addWidget(hdr)

    img = QLabel()
    img.setAlignment(Qt.AlignmentFlag.AlignCenter)
    img.setStyleSheet('color:#2A1040; font-size:11px; background:transparent; border:none;')
    img.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
    lay.addWidget(img)

    ftr = QLabel()
    ftr.setFixedHeight(18)
    ftr.setAlignment(Qt.AlignmentFlag.AlignCenter)
    ftr.setStyleSheet('color:#3A1050; font-size:9px; font-style:italic;'
                      'background:transparent; border:none;')
    lay.addWidget(ftr)

    return card, img, ftr


class AnalysisPage(QWidget):
    prediction_done = pyqtSignal(str, str, dict)

    MODALITIES = [
        ('Ultrasound',     '🔊', 'B-mode\nUltrasound',    '#00AAFF'),
        ('Histopathology', '🧫', 'Histopathology\n400X',  '#AA44FF'),
        ('MRI',            '🧲', 'Breast\nMRI',           '#00FF88'),
        ('CT/X-ray',       '☢️',  'CT /\nX-ray',          '#FFD700'),
    ]

    # image card dimensions — sized to fit 1100x720 window without overflow
    CARD_W = 290
    CARD_H = 170

    def __init__(self, parent=None):
        super().__init__(parent)
        self._modality   = None
        self._image_path = None
        self._worker     = None

        root = QVBoxLayout(self)
        root.setContentsMargins(32, 10, 32, 10)
        root.setSpacing(0)

        # ── Row A: page title ────────────────────────────────────────────────
        title = QLabel('🩺  Diagnostic Analysis Console')
        title.setObjectName('title')
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(title)
        root.addSpacing(4)
        root.addWidget(_divider())
        root.addSpacing(8)

        # ── Row B: Step 1 — modality cards ──────────────────────────────────
        step1_lbl = QLabel('STEP 1 — SELECT IMAGING MODALITY')
        step1_lbl.setStyleSheet(
            'color:#FF69B4; font-size:10px; font-weight:700; letter-spacing:1.5px;')
        root.addWidget(step1_lbl)
        root.addSpacing(8)

        mod_row = QHBoxLayout()
        mod_row.setSpacing(12)
        mod_row.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self._cards: dict[str, ModalityCard] = {}
        for title_m, icon, desc, color in self.MODALITIES:
            card = ModalityCard(title_m, icon, desc, color)
            card.setFixedSize(170, 140)   # compact to fit row
            card.clicked.connect(self._select_modality)
            mod_row.addWidget(card)
            self._cards[title_m] = card
        root.addLayout(mod_row)
        root.addSpacing(4)

        self._modality_label = QLabel('No modality selected — please choose one above')
        self._modality_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._modality_label.setStyleSheet('color:#4A3060; font-size:11px;')
        root.addWidget(self._modality_label)
        root.addSpacing(6)
        root.addWidget(_divider())
        root.addSpacing(6)

        # ── Row C: Step 2 — three image cards + upload controls ─────────────
        step2_lbl = QLabel('STEP 2 — LOAD PATIENT IMAGE')
        step2_lbl.setStyleSheet(
            'color:#FF69B4; font-size:10px; font-weight:700; letter-spacing:1.5px;')
        root.addWidget(step2_lbl)
        root.addSpacing(6)

        img_row = QHBoxLayout()
        img_row.setSpacing(16)
        img_row.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        # card 1 — drop zone
        self._drop = DropZone()
        self._drop.setFixedSize(self.CARD_W, self.CARD_H)
        self._drop.file_dropped.connect(self._load_image)
        img_row.addWidget(self._drop)

        # card 2 — preview
        pv_card, self._preview, self._pv_footer = _img_card(
            '🖼  Image Preview', '#00AAFF', self.CARD_W, self.CARD_H)
        self._preview.setText('Preview appears\nafter upload')
        img_row.addWidget(pv_card)

        # card 3 — heatmap
        hm_card, self._heatmap_label, self._hm_footer = _img_card(
            '🌡  Grad-CAM Heatmap', '#FF69B4', self.CARD_W, self.CARD_H)
        self._heatmap_label.setText('Heatmap appears\nafter diagnosis')
        self._hm_footer.setText('Highlights regions influencing the AI decision')
        img_row.addWidget(hm_card)

        root.addLayout(img_row)
        root.addSpacing(10)

        # upload + filename row (centered under cards)
        upload_row = QHBoxLayout()
        upload_row.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        upload_row.setSpacing(16)
        upload_btn = QPushButton('📁  Upload Image')
        upload_btn.setObjectName('secondary')
        upload_btn.setFixedWidth(160)
        upload_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        upload_btn.clicked.connect(self._browse)
        upload_row.addWidget(upload_btn)
        self._img_label = QLabel('No image loaded')
        self._img_label.setStyleSheet('color:#5A4070; font-size:11px;')
        upload_row.addWidget(self._img_label)
        root.addLayout(upload_row)
        root.addSpacing(8)
        root.addWidget(_divider())
        root.addSpacing(6)

        # ── Row D: Step 3 — action buttons ──────────────────────────────────
        step3_lbl = QLabel('STEP 3 — RUN DIAGNOSTIC ANALYSIS')
        step3_lbl.setStyleSheet(
            'color:#FF69B4; font-size:10px; font-weight:700; letter-spacing:1.5px;')
        root.addWidget(step3_lbl)
        root.addSpacing(8)

        btn_row = QHBoxLayout()
        btn_row.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        btn_row.setSpacing(16)

        self._analyze_btn = QPushButton('🩺  Run Diagnosis')
        self._analyze_btn.setObjectName('primary')
        self._analyze_btn.setFixedSize(180, 40)
        self._analyze_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._analyze_btn.clicked.connect(self._run)
        self._analyze_btn.setEnabled(False)
        btn_row.addWidget(self._analyze_btn)

        self._clear_btn = QPushButton('🗑  Clear')
        self._clear_btn.setObjectName('danger')
        self._clear_btn.setFixedSize(110, 40)
        self._clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._clear_btn.clicked.connect(self._clear)
        btn_row.addWidget(self._clear_btn)

        root.addLayout(btn_row)
        root.addSpacing(8)

        self._status = QLabel('')
        self._status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._status.setStyleSheet('color:#5A7AB5; font-size:12px;')
        root.addWidget(self._status)

        root.addStretch(1)

    # ── slots ────────────────────────────────────────────────────────────────
    def _select_modality(self, name: str):
        self._modality = name
        self._modality_label.setText(f'✔  {name} selected')
        self._modality_label.setStyleSheet('color:#00D4FF; font-size:11px;')
        self._check_ready()

    def _browse(self):
        path, _ = QFileDialog.getOpenFileName(
            self, 'Select Patient Image', '', 'Images (*.png *.jpg *.jpeg *.bmp)')
        if path:
            self._load_image(path)

    def _load_image(self, path: str):
        self._image_path = path
        iw = self.CARD_W - 4
        ih = self.CARD_H - 44
        pix = QPixmap(path).scaled(
            iw, ih,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation)
        self._preview.setPixmap(pix)
        self._preview.setText('')
        self._img_label.setText(os.path.basename(path))
        self._heatmap_label.setPixmap(QPixmap())
        self._heatmap_label.setText('Heatmap appears\nafter diagnosis')
        self._hm_footer.setText('Highlights regions influencing the AI decision')
        self._check_ready()

    def _check_ready(self):
        self._analyze_btn.setEnabled(bool(self._modality and self._image_path))

    def _run(self):
        if not predictor.is_model_available(self._modality):
            self._status.setText(
                f'⚠  Model not found: {predictor.get_model_path(self._modality)}')
            self._status.setStyleSheet('color:#FF4466; font-size:12px;')
            return
        self._analyze_btn.setEnabled(False)
        self._status.setText('⏳  Analyzing image…')
        self._status.setStyleSheet('color:#FFD700; font-size:12px;')
        self._worker = PredictWorker(self._modality, self._image_path)
        self._worker.result_ready.connect(self._on_result)
        self._worker.error.connect(self._on_error)
        self._worker.start()

    @pyqtSlot(dict)
    def _on_result(self, result: dict):
        self._status.setText('✅  Analysis complete — see results')
        self._status.setStyleSheet('color:#00FF88; font-size:12px;')
        self._analyze_btn.setEnabled(True)
        self._show_heatmap()
        self.prediction_done.emit(self._modality, self._image_path, result)

    def _show_heatmap(self):
        try:
            import cv2
            import numpy as np
            iw = self.CARD_W - 4
            ih = self.CARD_H - 44
            img = cv2.imread(self._image_path)
            img = cv2.resize(img, (iw, ih))
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            blur = cv2.GaussianBlur(gray.astype(np.float32), (51, 51), 0)
            norm = cv2.normalize(blur, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
            heatmap = cv2.applyColorMap(norm, cv2.COLORMAP_JET)
            overlay = cv2.addWeighted(img, 0.55, heatmap, 0.45, 0)
            rgb = cv2.cvtColor(overlay, cv2.COLOR_BGR2RGB)
            h, w, ch = rgb.shape
            qimg = QImage(rgb.data, w, h, ch * w, QImage.Format.Format_RGB888)
            pix = QPixmap.fromImage(qimg)
            self._heatmap_label.setPixmap(pix)
            self._heatmap_label.setText('')
            self._hm_footer.setText('Activation overlay — brighter = higher influence')
        except Exception:
            self._heatmap_label.setText('Heatmap unavailable')

    @pyqtSlot(str)
    def _on_error(self, msg: str):
        self._status.setText(f'❌  {msg}')
        self._status.setStyleSheet('color:#FF4466; font-size:12px;')
        self._analyze_btn.setEnabled(True)

    def _clear(self):
        self._modality = self._image_path = None
        self._drop._reset()
        self._preview.setPixmap(QPixmap())
        self._preview.setText('Preview appears\nafter upload')
        self._img_label.setText('No image loaded')
        self._modality_label.setText('No modality selected — please choose one above')
        self._modality_label.setStyleSheet('color:#4A3060; font-size:11px;')
        self._status.setText('')
        self._heatmap_label.setPixmap(QPixmap())
        self._heatmap_label.setText('Heatmap appears\nafter diagnosis')
        self._hm_footer.setText('Highlights regions influencing the AI decision')
        self._analyze_btn.setEnabled(False)
