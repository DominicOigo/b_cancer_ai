"""
ui/home.py — Single responsibility: home page with heartbeat and particle background.
"""
import os
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QPixmap, QPainter, QColor
from .widgets import HeartbeatWidget, ParticleWidget

IMAGES_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), '..', '..', 'images'))


class HomePage(QWidget):
    go_analyze = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)

        # background awareness image (very faint)
        self._bg_pixmap = None
        bg_path = os.path.join(IMAGES_DIR, 'fight_breast_cancer.jpeg')
        if os.path.isfile(bg_path):
            self._bg_pixmap = QPixmap(bg_path)

        # particle layer
        self._particles = ParticleWidget(self)
        self._particles.lower()

        root = QVBoxLayout(self)
        root.setContentsMargins(60, 50, 60, 40)
        root.setSpacing(0)

        root.addStretch(2)

        # logo
        logo_path = os.path.join(IMAGES_DIR, 'logo.png')
        if os.path.isfile(logo_path):
            logo_lbl = QLabel()
            pix = QPixmap(logo_path).scaled(
                90, 90,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation)
            logo_lbl.setPixmap(pix)
            logo_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            root.addWidget(logo_lbl)
            root.addSpacing(10)
        else:
            icon = QLabel('🔬')
            icon.setFont(QFont('Segoe UI', 52))
            icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
            root.addWidget(icon)
            root.addSpacing(10)

        # title
        title = QLabel('Scancer AI')
        title.setObjectName('title')
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(title)
        root.addSpacing(8)

        # subtitle
        sub = QLabel('AI-Assisted Breast Cancer Diagnostic Consultant\nUltrasound · Histopathology · MRI · CT/X-ray')
        sub.setObjectName('subtitle')
        sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sub.setWordWrap(True)
        root.addWidget(sub)
        root.addSpacing(24)

        # pink heartbeat
        hb = HeartbeatWidget(self)
        hb.setFixedHeight(65)
        root.addWidget(hb)
        root.addSpacing(28)

        # ribbon + awareness row
        ribbon_row = QHBoxLayout()
        ribbon_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ribbon_row.setSpacing(12)

        ribbon_path = os.path.join(IMAGES_DIR, 'art_ribbon.jpeg')
        if os.path.isfile(ribbon_path):
            ribbon_lbl = QLabel()
            rpix = QPixmap(ribbon_path).scaled(
                36, 48,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation)
            ribbon_lbl.setPixmap(rpix)
            ribbon_row.addWidget(ribbon_lbl)

        awareness = QLabel('Supporting clinicians with AI-powered early detection.')
        awareness.setStyleSheet(
            'color: #FF69B4; font-size: 13px; font-style: italic;')
        ribbon_row.addWidget(awareness)
        root.addLayout(ribbon_row)
        root.addSpacing(28)

        # buttons
        btn_row = QHBoxLayout()
        btn_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        btn_row.setSpacing(16)

        start_btn = QPushButton('  🩺  Begin Consultation')
        start_btn.setObjectName('primary')
        start_btn.setFixedWidth(230)
        start_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        start_btn.clicked.connect(self.go_analyze)
        btn_row.addWidget(start_btn)

        root.addLayout(btn_row)
        root.addStretch(3)

        ver = QLabel('v1.0.0  ·  EfficientNetB3  ·  TensorFlow 2.x')
        ver.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ver.setStyleSheet('color: #3A1030; font-size: 11px;')
        root.addWidget(ver)

    def paintEvent(self, e):
        """Draw faint background awareness image."""
        if self._bg_pixmap:
            p = QPainter(self)
            p.setOpacity(0.04)
            scaled = self._bg_pixmap.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation)
            x = (scaled.width()  - self.width())  // 2
            y = (scaled.height() - self.height()) // 2
            p.drawPixmap(-x, -y, scaled)
            p.end()
        super().paintEvent(e)

    def resizeEvent(self, e):
        self._particles.resize(self.size())
        super().resizeEvent(e)
