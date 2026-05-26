"""
ui/navbar.py — Single responsibility: top navigation bar with animated indicator.
"""
import os
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QLabel
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QFont, QPixmap

IMAGES_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), '..', '..', 'images'))


PAGES = ['Home', 'Analyze', 'History', 'Help', 'About', 'Settings']


class NavBar(QWidget):
    page_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName('navbar')
        self.setFixedHeight(54)

        self._current     = 'Home'
        self._indicator_x = 0.0
        self._target_x    = 0.0
        self._btn_width   = 110
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._slide)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(0)

        logo_path = os.path.join(IMAGES_DIR, 'logo.png')
        if os.path.isfile(logo_path):
            logo_pix = QPixmap(logo_path).scaled(
                28, 28,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation)
            logo_img = QLabel()
            logo_img.setPixmap(logo_pix)
            layout.addWidget(logo_img)
            layout.addSpacing(6)

        logo = QLabel('Scancer AI')
        logo.setFont(QFont('Segoe UI', 13, QFont.Weight.Bold))
        logo.setStyleSheet('color: #FF69B4; padding-right: 24px;')
        layout.addWidget(logo)
        layout.addStretch()

        self._buttons: dict[str, QPushButton] = {}
        for page in PAGES:
            btn = QPushButton(page)
            btn.setObjectName('navbtn')
            btn.setFixedWidth(self._btn_width)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _, p=page: self._on_click(p))
            layout.addWidget(btn)
            self._buttons[page] = btn

        layout.addStretch()
        self._set_active('Home')

    def _on_click(self, page: str):
        self._set_active(page)
        self.page_changed.emit(page)

    def _set_active(self, page: str):
        self._current = page
        for name, btn in self._buttons.items():
            btn.setProperty('active', name == page)
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        self._target_x = float(self._buttons[page].x())
        self._timer.start(16)

    def navigate(self, page: str):
        self._set_active(page)

    def _slide(self):
        self._indicator_x += (self._target_x - self._indicator_x) * 0.2
        if abs(self._indicator_x - self._target_x) < 0.5:
            self._indicator_x = self._target_x
            self._timer.stop()
        self.update()

    def paintEvent(self, e):
        super().paintEvent(e)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(255, 105, 180))
        p.drawRoundedRect(int(self._indicator_x), self.height() - 3,
                          self._btn_width, 3, 2, 2)
        p.end()
