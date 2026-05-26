"""
ui/splash.py — Single responsibility: animated splash screen on startup.
"""
import os, math
from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QRectF
from PyQt6.QtGui import (QPainter, QColor, QFont, QLinearGradient,
                          QBrush, QPen, QPixmap)

IMAGES_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), '..', '..', 'images'))


class SplashScreen(QWidget):
    finished = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(520, 340)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint |
                            Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self._progress = 0.0
        self._alpha    = 0
        self._fade_out = False
        self._pulse    = 0.0

        # load logo
        logo_path = os.path.join(IMAGES_DIR, 'logo.png')
        self._logo = QPixmap(logo_path).scaled(
            72, 72,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        ) if os.path.isfile(logo_path) else None

        # load ribbon
        ribbon_path = os.path.join(IMAGES_DIR, 'art_ribbon.jpeg')
        self._ribbon = QPixmap(ribbon_path).scaled(
            60, 80,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        ) if os.path.isfile(ribbon_path) else None

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._timer.start(16)

    def _tick(self):
        self._pulse = (self._pulse + 0.05) % (2 * math.pi)
        if self._fade_out:
            self._alpha = max(0, self._alpha - 8)
            self.update()
            if self._alpha == 0:
                self._timer.stop()
                self.finished.emit()
            return
        self._progress = min(1.0, self._progress + 0.008)
        self._alpha    = min(255, self._alpha + 6)
        self.update()
        if self._progress >= 1.0:
            QTimer.singleShot(600, self._start_fade_out)
            self._timer.stop()

    def _start_fade_out(self):
        self._fade_out = True
        self._timer.start(16)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        p.setOpacity(self._alpha / 255)

        # background
        p.setBrush(QBrush(QColor(6, 3, 15)))
        p.setPen(QPen(QColor(255, 105, 180, 120), 1))
        p.drawRoundedRect(2, 2, w - 4, h - 4, 20, 20)

        # pulsing pink glow
        glow_r = 65 + math.sin(self._pulse) * 6
        grad = QLinearGradient(w/2 - glow_r, h/2 - glow_r,
                               w/2 + glow_r, h/2 + glow_r)
        grad.setColorAt(0, QColor(255, 20, 147, 50))
        grad.setColorAt(1, QColor(139, 0, 87, 0))
        p.setBrush(QBrush(grad))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(int(w/2 - glow_r), int(h/2 - 100),
                      int(glow_r * 2), int(glow_r * 2))

        # ribbon (top-right corner)
        if self._ribbon:
            p.drawPixmap(w - self._ribbon.width() - 16, 16, self._ribbon)

        # logo or fallback icon
        if self._logo:
            lx = (w - self._logo.width()) // 2
            p.drawPixmap(lx, 28, self._logo)
            icon_bottom = 28 + self._logo.height()
        else:
            p.setFont(QFont('Segoe UI', 42))
            p.setPen(QPen(QColor(255, 105, 180)))
            p.drawText(0, 28, w, 72, Qt.AlignmentFlag.AlignCenter, '🔬')
            icon_bottom = 100

        # title
        p.setFont(QFont('Segoe UI', 22, QFont.Weight.Bold))
        p.setPen(QPen(QColor(255, 255, 255)))
        p.drawText(0, icon_bottom + 8, w, 38, Qt.AlignmentFlag.AlignCenter,
                   'Scancer AI')

        # subtitle
        p.setFont(QFont('Segoe UI', 11))
        p.setPen(QPen(QColor(255, 105, 180, 180)))
        p.drawText(0, icon_bottom + 48, w, 26, Qt.AlignmentFlag.AlignCenter,
                   'Multi-Modal Breast Cancer Classification')

        # progress bar
        bar_x, bar_y, bar_w, bar_h = 60, 262, w - 120, 6
        p.setBrush(QBrush(QColor(74, 16, 64)))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(bar_x, bar_y, bar_w, bar_h, 3, 3)

        fill_grad = QLinearGradient(bar_x, 0, bar_x + bar_w, 0)
        fill_grad.setColorAt(0, QColor(139, 0, 87))
        fill_grad.setColorAt(1, QColor(255, 20, 147))
        p.setBrush(QBrush(fill_grad))
        p.drawRoundedRect(bar_x, bar_y, int(bar_w * self._progress), bar_h, 3, 3)

        p.setFont(QFont('Segoe UI', 10))
        p.setPen(QPen(QColor(255, 105, 180)))
        p.drawText(0, 276, w, 24, Qt.AlignmentFlag.AlignCenter,
                   f'Loading… {int(self._progress * 100)}%')
        p.end()
