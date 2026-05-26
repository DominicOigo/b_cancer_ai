"""
ui/results.py — Single responsibility: display animated diagnostic results.
"""
import os
from datetime import datetime
import numpy as np
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QFileDialog, QFrame, QSizePolicy)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QThread, pyqtSlot
from PyQt6.QtGui import QPixmap, QFont, QImage
from .widgets import RadialRing
from core import history_db
from core.predictor import generate_gradcam


CLASS_COLORS = {
    'normal':    '#00FF88',
    'benign':    '#FFD700',
    'malignant': '#FF4466',
}
CLASS_ICONS = {
    'normal':    '✅',
    'benign':    '⚠️',
    'malignant': '🚨',
}
CLINICAL_NOTES = {
    'normal': (
        'No malignant features detected. Routine follow-up recommended '
        'as per standard screening protocol.'),
    'benign': (
        'Findings suggest a benign lesion. Clinical correlation and '
        'follow-up imaging in 6 months is advised. Biopsy at clinician discretion.'),
    'malignant': (
        'Findings are consistent with malignancy. Urgent clinical correlation, '
        'biopsy, and multidisciplinary team review are strongly recommended.'),
}


def _ndarray_to_pixmap(arr: np.ndarray, size: int) -> QPixmap:
    """Convert RGB uint8 ndarray to a scaled QPixmap."""
    h, w, ch = arr.shape
    buf = arr.tobytes()  # keep reference alive until QPixmap copies it
    img = QImage(buf, w, h, ch * w, QImage.Format.Format_RGB888)
    pix = QPixmap.fromImage(img)  # deep copy — buf can be freed after this
    return pix.scaled(
        size, size,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation)


class _GradCamWorker(QThread):
    """Runs Grad-CAM in a QThread (TF-safe) and emits the result."""
    done = pyqtSignal(object)

    def __init__(self, modality, image_path, class_idx):
        super().__init__()
        self._modality   = modality
        self._image_path = image_path
        self._class_idx  = class_idx

    def run(self):
        try:
            heatmap = generate_gradcam(self._modality, self._image_path, self._class_idx)
            self.done.emit(heatmap)
        except Exception as e:
            print(f'[GradCAM error] {e}')
            self.done.emit(None)


class ResultsPage(QWidget):
    go_back = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._modality   = ''
        self._image_path = ''
        self._result     = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(40, 30, 40, 30)
        root.setSpacing(20)

        # ── header row ────────────────────────────────────────────────────────
        hdr = QHBoxLayout()
        back_btn = QPushButton('← Back')
        back_btn.setObjectName('secondary')
        back_btn.setFixedWidth(100)
        back_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        back_btn.clicked.connect(self.go_back)
        hdr.addWidget(back_btn)
        hdr.addStretch()
        self._save_btn = QPushButton('💾  Save Clinical Report')
        self._save_btn.setObjectName('secondary')
        self._save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._save_btn.clicked.connect(self._save_report)
        hdr.addWidget(self._save_btn)
        root.addLayout(hdr)

        # ── page title ────────────────────────────────────────────────────────
        self._title = QLabel('Diagnostic Consultation Report')
        self._title.setObjectName('title')
        root.addWidget(self._title)

        # ── main content row ──────────────────────────────────────────────────
        content = QHBoxLayout()
        content.setSpacing(30)

        # ── LEFT COLUMN: original image + grad-cam + meta ─────────────────────
        left = QVBoxLayout()
        left.setSpacing(10)

        # image pair row (original | heatmap)
        img_row = QHBoxLayout()
        img_row.setSpacing(12)

        # original image
        orig_col = QVBoxLayout()
        orig_col.setSpacing(4)
        orig_lbl = QLabel('Original')
        orig_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        orig_lbl.setStyleSheet('color:#8A9ABB; font-size:11px;')
        orig_col.addWidget(orig_lbl)
        self._img_label = QLabel()
        self._img_label.setFixedSize(220, 220)
        self._img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._img_label.setStyleSheet(
            'background:#080F22; border:1px solid #1E3A6E; border-radius:10px;')
        orig_col.addWidget(self._img_label)
        img_row.addLayout(orig_col)

        # grad-cam heatmap
        cam_col = QVBoxLayout()
        cam_col.setSpacing(4)
        cam_lbl = QLabel('Grad-CAM Heatmap')
        cam_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cam_lbl.setStyleSheet('color:#FF69B4; font-size:11px;')
        cam_col.addWidget(cam_lbl)
        self._cam_label = QLabel()
        self._cam_label.setFixedSize(220, 220)
        self._cam_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._cam_label.setStyleSheet(
            'background:#080F22; border:1px solid #4A1040; border-radius:10px;')
        cam_col.addWidget(self._cam_label)
        img_row.addLayout(cam_col)

        left.addLayout(img_row)

        # grad-cam legend
        legend = QLabel('🔴 High activation  🟡 Medium  🔵 Low — regions influencing the prediction')
        legend.setAlignment(Qt.AlignmentFlag.AlignCenter)
        legend.setStyleSheet('color:#664466; font-size:10px; font-style:italic;')
        legend.setWordWrap(True)
        left.addWidget(legend)

        # meta info
        self._meta = QLabel()
        self._meta.setStyleSheet('color:#8A7A9A; font-size:12px;')
        self._meta.setWordWrap(True)
        left.addWidget(self._meta)

        left.addStretch()
        content.addLayout(left)

        # ── RIGHT COLUMN: verdict + rings + recommendation ────────────────────
        right = QVBoxLayout()
        right.setSpacing(14)

        self._verdict_icon = QLabel()
        self._verdict_icon.setFont(QFont('Segoe UI', 48))
        self._verdict_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right.addWidget(self._verdict_icon)

        self._verdict_label = QLabel()
        self._verdict_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._verdict_label.setFont(QFont('Segoe UI', 20, QFont.Weight.Bold))
        right.addWidget(self._verdict_label)

        self._confidence_label = QLabel()
        self._confidence_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._confidence_label.setStyleSheet('color:#AA88AA; font-size:13px;')
        right.addWidget(self._confidence_label)

        right.addSpacing(8)

        self._rings_row = QHBoxLayout()
        self._rings_row.setSpacing(20)
        self._rings_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._rings: list[RadialRing] = []
        right.addLayout(self._rings_row)

        right.addSpacing(16)

        # clinical recommendation box
        self._rec_box = QFrame()
        self._rec_box.setStyleSheet(
            'background:#12071E; border:1px solid #FF69B4; border-radius:10px;')
        self._rec_box.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
        rec_layout = QVBoxLayout(self._rec_box)
        rec_layout.setContentsMargins(14, 12, 14, 12)
        rec_layout.setSpacing(8)
        rec_hdr = QLabel('🩺  Clinical Recommendation')
        rec_hdr.setStyleSheet('color:#FF69B4; font-weight:700; font-size:13px;')
        rec_layout.addWidget(rec_hdr)
        self._rec_text = QLabel()
        self._rec_text.setWordWrap(True)
        self._rec_text.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
        self._rec_text.setStyleSheet('color:#E0C8E0; font-size:12px; line-height:1.5;')
        rec_layout.addWidget(self._rec_text)
        right.addWidget(self._rec_box)

        right.addStretch()
        content.addLayout(right)
        root.addLayout(content)

        # ── disclaimer strip ──────────────────────────────────────────────────
        disc = QLabel(
            '⚕  This AI output is intended to assist — not replace — clinical judgment. '
            'Final diagnosis must be made by a qualified physician.')
        disc.setWordWrap(True)
        disc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        disc.setStyleSheet(
            'color:#664466; font-size:11px; font-style:italic; padding:8px;')
        root.addWidget(disc)

    # ── public API ────────────────────────────────────────────────────────────

    def show_result(self, modality: str, image_path: str, result: dict):
        self._modality   = modality
        self._image_path = image_path
        self._result     = result

        # original image
        pix = QPixmap(image_path).scaled(
            220, 220,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation)
        self._img_label.setPixmap(pix)

        # reset heatmap to loading state
        self._cam_label.setPixmap(QPixmap())
        self._cam_label.setText('⏳ Computing…')
        self._cam_label.setStyleSheet(
            'background:#080F22; border:1px solid #4A1040; border-radius:10px;'
            'color:#664466; font-size:11px;')

        self._meta.setText(
            f'Modality: {modality}\nFile: {os.path.basename(image_path)}\n'
            f'Analysed: {datetime.now().strftime("%Y-%m-%d %H:%M")}')

        top      = result['top_class']
        conf     = result['top_confidence']
        top_idx  = result['classes'].index(top)
        color    = CLASS_COLORS.get(top, '#00D4FF')
        icon     = CLASS_ICONS.get(top, '🔵')

        self._verdict_icon.setText(icon)
        self._verdict_label.setText(top.upper())
        self._verdict_label.setStyleSheet(
            f'color:{color}; font-size:22px; font-weight:800;')
        self._rec_text.setText(
            CLINICAL_NOTES.get(top, 'Please correlate with clinical findings.'))

        # animated confidence ticker
        self._tick_target = conf
        self._tick_val    = 0.0
        self._tick_timer  = QTimer(self)
        self._tick_timer.timeout.connect(self._tick_confidence)
        self._tick_timer.start(16)

        # rebuild rings
        for ring in self._rings:
            ring.setParent(None)
        self._rings.clear()
        for cls, val in zip(result['classes'], result['confidences']):
            ring = RadialRing(cls, CLASS_COLORS.get(cls, '#00D4FF'))
            self._rings_row.addWidget(ring)
            self._rings.append(ring)
            QTimer.singleShot(200, lambda r=ring, v=val: r.set_value(v))

        history_db.save_prediction(modality, image_path, result)

        # launch grad-cam in background QThread
        self._worker = _GradCamWorker(modality, image_path, top_idx)
        self._worker.done.connect(self._on_gradcam_ready)
        self._worker.start()

    # ── slots ─────────────────────────────────────────────────────────────────

    @pyqtSlot(object)
    def _on_gradcam_ready(self, heatmap):
        if heatmap is None:
            self._cam_label.setText('⚠️ Failed')
            return
        self._cam_label.setText('')
        self._cam_label.setStyleSheet(
            'background:#080F22; border:1px solid #4A1040; border-radius:10px;')
        self._cam_label.setPixmap(_ndarray_to_pixmap(heatmap, 220))

    def _tick_confidence(self):
        self._tick_val += (self._tick_target - self._tick_val) * 0.07
        if abs(self._tick_val - self._tick_target) < 0.001:
            self._tick_val = self._tick_target
            self._tick_timer.stop()
        self._confidence_label.setText(f'Confidence: {self._tick_val * 100:.1f}%')

    def _save_report(self):
        if not self._result:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, 'Save Clinical Report', 'clinical_report.txt', 'Text Files (*.txt)')
        if not path:
            return
        top = self._result['top_class']
        lines = [
            '=' * 52,
            '      SCANCER AI — CLINICAL CONSULTATION REPORT',
            '=' * 52,
            f'Date/Time     : {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}',
            f'Modality      : {self._modality}',
            f'Image File    : {self._image_path}',
            '',
            'DIAGNOSTIC FINDING',
            '-' * 32,
            f'Classification : {top.upper()}',
            f'Confidence     : {self._result["top_confidence"]*100:.2f}%',
            '',
            'CLASS PROBABILITY BREAKDOWN',
            '-' * 32,
        ]
        for cls, val in zip(self._result['classes'], self._result['confidences']):
            bar = '█' * int(val * 20)
            lines.append(f'  {cls:<14} {val*100:5.2f}%  {bar}')
        lines += [
            '',
            'CLINICAL RECOMMENDATION',
            '-' * 32,
            CLINICAL_NOTES.get(top, 'Please correlate with clinical findings.'),
            '',
            '=' * 52,
            'DISCLAIMER: This report is AI-generated and intended to assist',
            'clinical decision-making — not replace it. Final diagnosis must',
            'be confirmed by a qualified and licensed physician.',
            '=' * 52,
        ]
        with open(path, 'w') as f:
            f.write('\n'.join(lines))
